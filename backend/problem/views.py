from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Problem,ProblemTag
# from .serializers import ProblemDetailSerializer
import requests
import json
import logging
from .serializers import ProblemTagSerializer,ProblemListSerializer
from rest_framework.permissions import IsAuthenticated
from django.core.paginator import Paginator
from django.conf import settings
from django.core.cache import cache
import glob
import json
import os
import zlib

logger = logging.getLogger(__name__)

RECOMMEND_CACHE_TTL = 600


def _load_problem_id_map():
    """读取重训练导出的 problem_id 映射文件：internal(训练) -> db(OJ 数据库)"""
    model_dir = getattr(settings, 'RECOMMEND_MODEL_DIR', None)
    if not model_dir:
        return None, None
    map_path = os.path.join(str(model_dir), 'problem_id_map.json')
    if not os.path.exists(map_path):
        return None, None
    try:
        with open(map_path, 'r', encoding='utf-8') as f:
            payload = json.load(f)
        internal_to_db = [int(x) for x in payload.get('internal_to_db') or []]
        if not internal_to_db:
            return None, None
        db_to_internal = {db_id: idx for idx, db_id in enumerate(internal_to_db)}
        return internal_to_db, db_to_internal
    except Exception as exc:
        logger.warning('读取 problem_id_map.json 失败: %s', exc)
        return None, None


def _get_recommended_problem_ids(user, limit):
    """调用 Flask 推荐服务，收集最多 limit 条推荐题目对应的数据库 problem.id"""
    model_dir = str(getattr(settings, 'RECOMMEND_MODEL_DIR', '') or '')
    version = 0
    vector_path = os.path.join(model_dir, 'problem_vec.npy')
    if model_dir and os.path.exists(vector_path):
        try:
            version = int(os.path.getmtime(vector_path))
        except OSError:
            version = 0
    cache_key = f'problem:recommend:ids:{user.id}:{limit}:v{version}'
    cached = cache.get(cache_key)
    if cached is not None:
        return cached

    service_url = getattr(settings, 'RECOMMEND_SERVICE_URL', 'http://127.0.0.1:8001').rstrip('/')
    offset = int(getattr(settings, 'RECOMMEND_PROBLEM_ID_OFFSET', 21))
    internal_to_db, db_to_internal = _load_problem_id_map()

    n_users = max(1, int(getattr(settings, 'RECOMMEND_TRAINING_USER_COUNT', 260)))
    meta_path = os.path.join(model_dir, 'model_meta.json') if model_dir else ''
    if meta_path and os.path.exists(meta_path):
        try:
            with open(meta_path, 'r', encoding='utf-8') as f:
                n_users = max(1, int(json.load(f).get('n_users') or n_users))
        except Exception:
            pass
    # 训练用户与 OJ 用户尚未打通，先按用户名稳定映射到训练用户，保证个性化且结果稳定
    rec_user_id = abs(zlib.crc32(str(user.username).encode('utf-8'))) % n_users

    # 把当前用户已提交过、且属于训练题库的数据库题号转回推荐服务内部 problem_id
    done_ids = set()
    from competition.models import Submit

    submitted_ids = Submit.objects.filter(
        user=user
    ).values_list('problem_id', flat=True).distinct()
    for db_pid in submitted_ids:
        db_pid = int(db_pid)
        if internal_to_db is not None:
            train_pid = db_to_internal.get(db_pid)
            if train_pid is not None:
                done_ids.add(train_pid)
        elif db_pid >= offset:
            train_pid = db_pid - offset
            if 0 <= train_pid < 100000:
                done_ids.add(train_pid)

    collected = []
    collected_set = set()
    cursor = None
    while len(collected) < limit:
        params = {
            'user_id': rec_user_id,
            'size': min(50, limit - len(collected)),
        }
        if cursor:
            params['cursor'] = cursor
        if done_ids:
            params['done_ids'] = ','.join(str(x) for x in sorted(done_ids))
        response = requests.get(f'{service_url}/recommend', params=params, timeout=8)
        response.raise_for_status()
        payload = response.json()
        items = payload.get('items') or []
        if not items:
            break
        for item in items:
            train_pid = item.get('problem_id')
            if train_pid is None:
                continue
            train_pid = int(train_pid)
            if internal_to_db is not None:
                if not (0 <= train_pid < len(internal_to_db)):
                    continue
                db_pid = internal_to_db[train_pid]
            else:
                db_pid = offset + train_pid
            if db_pid not in collected_set:
                collected_set.add(db_pid)
                collected.append(db_pid)
            if len(collected) >= limit:
                break
        cursor = payload.get('next_cursor')
        if not cursor:
            break

    cache.set(cache_key, collected, RECOMMEND_CACHE_TTL)
    return collected

class ProblemSubminAPI(APIView):
    JUDGE_SERVER_URL = 'http://116.205.124.191:5000/'
    JUDGE_TOKEN = '123456'

    def get_test_cases(self):
        return [

        ]

    def post(self, request):
        try:
            # 获取提交的代码
            code = request.data.get("code")
            if not code:
                return Response({
                    "code": 400,
                    "msg": "代码不能为空",
                    "data": None
                }, status=400)

            # 准备判题数据
            judge_data = {
                "src": code,
                "language": "cpp",
                "max_cpu_time": 1000,  # 1秒
                "max_memory": 128 * 1024 * 1024,  # 128MB
                "test": self.get_test_cases(),
                "test_display": 1
            }

            # 发送到判题服务器
            headers = {
                'judgertoken': self.JUDGE_TOKEN,
                'Content-Type': 'application/json'
            }

            response = requests.post(
                self.JUDGE_SERVER_URL,
                json=judge_data,
                headers=headers,
                timeout=50000  # 30秒超时
            )
            # 检查响应状态
            if response.status_code == 200:
                judge_result = response.json()
                if judge_result['accepted_count'] == judge_result["total_count"]:
                    return Response({
                        "code": 200,
                        "msg": "答案正确",
                        "data": None,
                    })
                else:
                    return Response({
                        "code":200,
                        "msg" :"答案不对",
                        "data": None,
                    })
            else:
                # 尝试解析错误信息
                try:
                    error_data = response.json()
                except json.JSONDecodeError:
                    error_data = {"message": response.text}

                return Response({
                    "code": response.status_code,
                    "msg": "判题失败",
                    "data": {
                        **error_data,
                        "error": error_data.get("message", "未知错误")
                    }
                }, status=502)

        except requests.Timeout:
            return Response({
                "code": 408,
                "msg": "判题服务器响应超时",
                "data": None
            }, status=502)

        except requests.RequestException as e:
            return Response({
                "code": 500,
                "msg": "网络请求错误",
                "data": {"error": str(e)}
            }, status=502)

        except Exception as e:
            return Response({
                "code": 500,
                "msg": "服务器内部错误",
                "data": {"error": str(e)}
            }, status=500)



class ProblemDetails(APIView):
    def get(self, request):
        problem_id = request.query_params.get('problem_id')
        #print(f"获取的题目ID: {problem_id}, 类型: {type(problem_id)}")

        if not problem_id:
            return Response({
                "code": 400,
                "msg": "缺少题目ID参数",
                "data": None
            }, status=400)

        try:
            # 尝试转换ID格式（如果需要的话）
            # 如果 _id 字段是整数类型但从URL获取的是字符串
            try:
                # 根据您的模型字段类型调整转换方式
                problem_id_converted = int(problem_id)
            except (ValueError, TypeError):
                problem_id_converted = problem_id

            #print(f"查询参数: _id={problem_id_converted}, 类型: {type(problem_id_converted)}")

            # 尝试获取题目
            problem = Problem.objects.get(_id=problem_id_converted)
            #print(f"找到题目: {problem.title}")

            # 返回题目详情
            data = {
                "code": 200,
                "msg": "success",
                "data": {
                    "title": problem.title,
                    "description": problem.description,
                    "hint":problem.hint,
                    "samples": problem.samples,
                    "source":problem.source,
                    "languages": problem.languages,
                    # 其他字段...
                }
            }
            #print(f"返回数据: {data}")
            return Response(data)

        except Problem.DoesNotExist:
            print(f"题目不存在: _id={problem_id}")
            return Response({
                "code": 404,
                "msg": "题目不存在",
                "data": None
            }, status=404)
        except Exception as e:
            import traceback
            traceback_str = traceback.format_exc()
            print(f"获取题目详情失败: {str(e)}\n{traceback_str}")
            return Response({
                "code": 500,
                "msg": "获取题目详情失败",
                "data": {"error": str(e)}
            }, status=500)



class Problem_Tag(APIView):
    """
    获取所有题目标签API
    """
    def get(self, request):
        tags = ProblemTag.objects.all()
        tag_data = ProblemTagSerializer(tags, many=True)
        return Response({
            "code": 200,
            "msg": "success",
            "data": tag_data.data
        })


class ProblemList(APIView):
    """
    获取所有题目列表API，支持分页、难度筛选和搜索
    """
    permission_classes = [IsAuthenticated]
    def get(self, request):
        # 获取分页参数
        page = int(request.query_params.get('page', 1))
        page_size = int(request.query_params.get('page_size', 10))
        difficulty = request.query_params.get('difficulty', '')
        keyword = request.query_params.get('keyword', '').strip()
        mode = request.query_params.get('mode', 'traditional')

        # 推荐模式：调用深度学习推荐服务，只取总题目的 20%
        if mode == 'recommend':
            total_pool = Problem.objects.filter(is_public=True).count()
            ratio = float(getattr(settings, 'RECOMMEND_PROBLEM_RATIO', 0.2))
            limit = max(1, int(total_pool * ratio))
            try:
                recommended_ids = _get_recommended_problem_ids(request.user, limit)
            except Exception as exc:
                logger.warning('推荐服务调用失败: %s', exc)
                return Response({
                    "code": 503,
                    "msg": "推荐服务暂不可用，请确认深度学习推荐服务已启动（端口 8001）",
                    "data": None
                }, status=503)

            problem_map = {
                p.id: p
                for p in Problem.objects.filter(id__in=recommended_ids, is_public=True)
            }
            ordered = [problem_map[pid] for pid in recommended_ids if pid in problem_map]
            if difficulty:
                difficulty_map = {'easy': '1', 'medium': '2', 'hard': '3'}
                if difficulty.lower() in difficulty_map:
                    target_level = difficulty_map[difficulty.lower()]
                    ordered = [p for p in ordered if p.difficulty == target_level]
            if keyword:
                lowered = keyword.lower()
                ordered = [p for p in ordered if lowered in (p.title or '').lower()]

            paginator = Paginator(ordered, page_size)
            total = paginator.count
            try:
                current_page = paginator.page(page)
            except Exception:
                return Response({
                    "code": 400,
                    "msg": "页码参数错误",
                    "data": None
                }, status=400)

            problem_data = ProblemListSerializer(current_page.object_list, many=True)
            problems_list = problem_data.data
            for problem in problems_list:
                problem['AC Rate'] = round(
                    problem['accepted_number'] / problem['submission_number'] * 100, 2
                ) if problem['submission_number'] != 0 else 0
                del problem['accepted_number']
            return Response({
                "code": 200,
                "msg": "success",
                "data": {
                    "total": total,
                    "problems": problems_list,
                    "current_page": page,
                    "page_size": page_size,
                    "mode": "recommend",
                    "recommend_pool": limit,
                }
            })

        # 获取所有公开题目
        query = Problem.objects.filter(is_public=True)
        
        # 按难度筛选
        if difficulty:
            difficulty_map = {
                'easy': '1',
                'medium': '2',
                'hard': '3'
            }
            if difficulty.lower() in difficulty_map:
                query = query.filter(difficulty=difficulty_map[difficulty.lower()])
        
        # 按关键词搜索标题
        if keyword:
            query = query.filter(title__icontains=keyword)
        
        # 创建分页器
        paginator = Paginator(query, page_size)
        total = paginator.count
        
        try:
            # 获取当前页的数据
            current_page = paginator.page(page)
        except:
            return Response({
                "code": 400,
                "msg": "页码参数错误",
                "data": None
            }, status=400)
            
        # 序列化数据
        problem_data = ProblemListSerializer(current_page.object_list, many=True)
        
        # 处理数据
        problems_list = problem_data.data
        for problem in problems_list:
            problem['AC Rate'] = round(problem['accepted_number'] / problem['submission_number'] * 100, 2) if problem['submission_number'] != 0 else 0
            del problem['accepted_number']
        
        # 返回带分页信息的响应
        return Response({
            "code": 200,
            "msg": "success",
            "data": {
                "total": total,
                "problems": problems_list,
                "current_page": page,
                "page_size": page_size
            }
        })