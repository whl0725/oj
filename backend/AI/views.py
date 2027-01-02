from django.http import StreamingHttpResponse
from .models import AIChatSession, KnowledgeBase
from rest_framework.views import APIView
from rest_framework.response import Response
import requests
import json
import logging
import uuid
from django.utils import timezone
from rest_framework.permissions import IsAuthenticated
from rest_framework.renderers import JSONRenderer
from rest_framework.decorators import api_view, renderer_classes
from user.models import User
from .serializers import AIChatSessionSerializer

logger = logging.getLogger(__name__)


class SSERenderer:
    media_type = 'text/event-stream'
    format = 'sse'
    charset = 'utf-8'

    def render(self, data, accepted_media_type=None, renderer_context=None):
        return data


def _normalize_fastgpt_url(url):
    """兼容后台只填站点前缀、/api、/api/v2 或完整对话接口地址的情况"""
    text = (url or '').strip().rstrip('/')
    if not text:
        return text
    if text.endswith('/chat/completions'):
        return text
    if text.endswith('/api/v2') or text.endswith('/api/v1'):
        return text + '/chat/completions'
    if text.endswith('/api'):
        return text + '/v2/chat/completions'
    return text + '/api/v2/chat/completions'


def _extract_fastgpt_error(payload):
    """从 FastGPT 的 JSON 响应中提取错误信息"""
    if not isinstance(payload, dict):
        return ''
    err = payload.get('error') or payload.get('message') or payload.get('msg')
    if isinstance(err, dict):
        err = err.get('message') or json.dumps(err, ensure_ascii=False)
    return str(err) if err else ''


def _sse_error(message):
    return f"data: {json.dumps({'error': message}, ensure_ascii=False)}\n\n"


def _public_messages(messages):
    """发给 FastGPT 的消息只保留 role/content，去掉自定义 timestamp 等字段"""
    result = []
    for item in messages:
        role = item.get('role')
        if role in ('user', 'assistant', 'system'):
            result.append({'role': role, 'content': item.get('content') or ''})
    return result


@api_view(['POST'])
@renderer_classes([SSERenderer, JSONRenderer])
def ai_chat(request):
    try:
        data = json.loads(request.body or b'{}')
        user_id = data.get('user_id')
        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response({
                'code': 404,
                'msg': '用户不存在',
                'data': None,
            }, status=404)
        message = data.get('message') or ''
        chat_id = data.get('chat_id')
        kb_id = data.get('kb_id')

        try:
            fastgpt = KnowledgeBase.objects.get(id=kb_id)
        except KnowledgeBase.DoesNotExist:
            return Response({
                'code': 404,
                'msg': '知识库配置不存在',
                'data': None,
            }, status=404)

        # 获取或创建会话
        if chat_id:
            chat_session = AIChatSession.objects.filter(chat_id=chat_id).first()
        else:
            chat_session = None
        if chat_session is None:
            chat_id = chat_id or str(uuid.uuid4())
            chat_session = AIChatSession.objects.create(
                user=user,
                chat_id=chat_id,
                kb_id=fastgpt.id,
                created_at=timezone.now(),
                content={'messages': []},
                title=message[0:10] or '新对话'
            )
            messages = []
        else:
            existing_content = chat_session.content or {}
            messages = existing_content.get('messages', []) or []

        # 添加用户消息到历史记录
        messages.append({
            'role': 'user',
            'content': message,
            'timestamp': timezone.now().isoformat()
        })

        # 新版 FastGPT（/api/v2/chat/completions）请求体：
        # 必须传 appId（应用 Key 可省略），model 由 FastGPT 应用自行配置，不再传旧版 model
        # 只带最近 12 条上下文，避免长对话导致模型输入过长、响应变慢
        fastgpt_data = {
            'chatId': chat_id,
            'messages': _public_messages(messages)[-12:],
            'stream': True,
            'detail': False,
        }
        app_id = (fastgpt.app_id or '').strip()
        if app_id:
            fastgpt_data['appId'] = app_id

        fastgpt_key = (fastgpt.api_key or '').strip()
        fastgpt_url = _normalize_fastgpt_url(fastgpt.ip)
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {fastgpt_key}'
        }

        def save_assistant_message(content, reasoning=''):
            if not content and not reasoning:
                return
            assistant_message = {
                'role': 'assistant',
                'content': content,
                'timestamp': timezone.now().isoformat()
            }
            if reasoning:
                assistant_message['reasoning'] = reasoning
            messages.append(assistant_message)
            chat_session.content = {'messages': messages}
            chat_session.save(update_fields=['content', 'last_active'])

        def event_stream():
            ai_response_content = []
            ai_response_reasoning = []
            try:
                response = requests.post(
                    fastgpt_url,
                    headers=headers,
                    json=fastgpt_data,
                    stream=True,
                    timeout=(10, 120)
                )
                content_type = (response.headers.get('Content-Type') or '').lower()

                if response.status_code != 200:
                    raw = response.text[:2000]
                    error_message = ''
                    try:
                        error_message = _extract_fastgpt_error(json.loads(raw))
                    except Exception:
                        error_message = ''
                    error_message = error_message or raw or f'HTTP {response.status_code}'
                    logger.error(
                        "FastGPT请求失败 status=%s url=%s body=%s",
                        response.status_code, fastgpt_url, raw
                    )
                    yield _sse_error(f'FastGPT 调用失败（{response.status_code}）：{error_message}')
                    return

                # 新版 FastGPT 出错时可能仍返回 200 + application/json
                if 'text/event-stream' not in content_type:
                    raw = response.text
                    try:
                        payload = json.loads(raw)
                    except Exception:
                        logger.error("FastGPT返回非SSE响应: %s", raw[:1000])
                        yield _sse_error('FastGPT 返回了无法解析的响应')
                        return
                    err = _extract_fastgpt_error(payload)
                    if err:
                        logger.error("FastGPT业务错误: %s", raw[:1000])
                        yield _sse_error(f'FastGPT 返回错误：{err}')
                        return
                    content = ''
                    reasoning = ''
                    choices = payload.get('choices') or []
                    if choices:
                        choice = choices[0] or {}
                        message_obj = choice.get('message') or choice.get('delta') or {}
                        content = message_obj.get('content') or ''
                        reasoning = message_obj.get('reasoning_content') or message_obj.get('reasoning') or ''
                    if reasoning:
                        ai_response_reasoning.append(reasoning)
                        yield f"data: {json.dumps({'choices': [{'delta': {'reasoning_content': reasoning}}]}, ensure_ascii=False)}\n\n"
                    if content:
                        ai_response_content.append(content)
                        yield f"data: {json.dumps({'choices': [{'delta': {'content': content}}]}, ensure_ascii=False)}\n\n"
                    yield 'data: [DONE]\n\n'
                    save_assistant_message(
                        ''.join(ai_response_content),
                        ''.join(ai_response_reasoning)
                    )
                    return

                # chunk_size=None 表示收到多少就立即产出，避免默认 512 字节缓冲导致流式响应卡顿
                for line in response.iter_lines(chunk_size=None, decode_unicode=True):
                    if not line:
                        continue
                    yield f"{line}\n\n"
                    if line.startswith('data:'):
                        raw_data = line[5:].strip()
                        if not raw_data or raw_data == '[DONE]':
                            continue
                        try:
                            payload = json.loads(raw_data)
                        except json.JSONDecodeError:
                            continue
                        if payload.get('choices'):
                            choice = payload['choices'][0] or {}
                            choice_obj = choice.get('delta') or choice.get('message') or {}
                            content = choice_obj.get('content') or ''
                            reasoning = (
                                choice_obj.get('reasoning_content')
                                or choice_obj.get('reasoning')
                                or ''
                            )
                            if content:
                                ai_response_content.append(content)
                            if reasoning:
                                ai_response_reasoning.append(reasoning)
                save_assistant_message(
                    ''.join(ai_response_content),
                    ''.join(ai_response_reasoning)
                )
            except requests.exceptions.RequestException as e:
                logger.error("FastGPT请求失败 url=%s error=%s", fastgpt_url, str(e))
                yield _sse_error(f'FastGPT 请求失败：{str(e)}')
            except Exception as e:
                logger.exception("处理流式响应时发生错误: %s", str(e))
                yield _sse_error(f'处理 FastGPT 响应时发生错误：{str(e)}')

        response = StreamingHttpResponse(
            event_stream(),
            content_type='text/event-stream; charset=utf-8'
        )
        response['Cache-Control'] = 'no-cache'
        response['X-Accel-Buffering'] = 'no'
        response['Access-Control-Allow-Origin'] = 'http://localhost:5173'
        response['Access-Control-Allow-Credentials'] = 'true'
        response['Access-Control-Expose-Headers'] = 'X-Chat-ID'
        response['X-Chat-ID'] = chat_id
        return response
    except Exception as e:
        logger.exception("处理AI聊天请求时发生错误: %s", str(e))
        return Response({
            'code': 500,
            'msg': f'处理请求时发生错误: {str(e)}',
            'data': {'success': False},
        }, status=500)


class ChatHistoryAPI(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        kb_id = request.GET.get('kb_id')
        filters = {'user': user.id}
        if kb_id:
            filters['kb_id'] = kb_id
        else:
            filters['kb_id'] = 1
        # 获取用户最近的10条聊天记录，按创建时间降序排序
        chat_sessions = AIChatSession.objects.filter(**filters).order_by('-created_at')[:10]
        # 构建响应数据
        history = []
        for session in chat_sessions:
            history.append({
                'chat_id': session.chat_id,
                'title': session.title,
            })

        return Response({
            'code': 200,
            'msg': 'success',
            'data': {
                'history': history,
                'success': True,
            },
        }, status=200)


class ChatDetailsAPI(APIView):

    def post(self, request):
        chat_id = request.data.get('chat_id')
        chat_session = AIChatSession.objects.filter(chat_id=chat_id).first()
        if chat_session is None:
            return Response({'code': 404, 'msg': '对话不存在', 'data': None}, status=404)
        messages = AIChatSessionSerializer(chat_session)
        return Response({
            'code': 200,
            'msg': 'success',
            'data': {
                'chat_id': chat_id,
                'messages': messages.data['content']['messages'],
            },
        })


class ChatDetailsProcessAPI(APIView):

    def post(self, request):
        chat_id = request.data.get('chat_id')
        chat_session = AIChatSession.objects.filter(chat_id=chat_id).first()
        if chat_session is None:
            return Response({'code': 404, 'msg': '对话不存在', 'data': None}, status=404)
        messages = AIChatSessionSerializer(chat_session)
        return Response({
            'code': 200,
            'msg': 'success',
            'data': {
                'chat_id': chat_id,
                'messages': messages.data['content']['messages'],
            },
        })
