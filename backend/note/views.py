from django.core.paginator import Paginator
from django.db.models import Q
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Note
from .serializers import NoteAdminSerializer, NoteSerializer

NOTE_CONTENT_MAX_LENGTH = 200


class NoteListCreateAPI(APIView):
    """前台留言墙接口：查询所有留言，登录用户可发布留言"""

    def get_permissions(self):
        if self.request.method == "POST":
            return [IsAuthenticated()]
        return [AllowAny()]

    def get(self, request):
        page = int(request.GET.get("page", 1) or 1)
        page_size = int(
            request.GET.get("page_size") or request.GET.get("size") or 15
        )
        if page < 1:
            page = 1
        if page_size < 1:
            page_size = 15
        notes = Note.objects.select_related("author").all().order_by(
            "-is_pinned", "created_at", "id"
        )
        paginator = Paginator(notes, page_size)
        current_page = paginator.get_page(page)
        data = NoteSerializer(current_page.object_list, many=True).data
        return Response({
            "code": 0,
            "msg": "success",
            "data": {
                "notes": data,
                "total": paginator.count,
                "total_pages": paginator.num_pages,
                "current_page": current_page.number if paginator.count else page,
                "page_size": page_size,
            }
        })

    def post(self, request):
        content = str(request.data.get("content") or "").strip()
        if not content:
            return Response({
                "code": 1,
                "msg": "留言内容不能为空",
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)
        if len(content) > NOTE_CONTENT_MAX_LENGTH:
            return Response({
                "code": 1,
                "msg": f"留言内容不能超过 {NOTE_CONTENT_MAX_LENGTH} 个字符",
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)
        note = Note.objects.create(content=content, author=request.user)
        note = Note.objects.select_related("author").get(pk=note.pk)
        return Response({
            "code": 0,
            "msg": "留言已发布",
            "data": {"note": NoteSerializer(note).data}
        })


class NoteAdminAPIView(APIView):
    """后台留言管理接口：列表、详情、编辑、置顶、删除"""

    def _get_note(self, note_id):
        return Note.objects.select_related("author").filter(pk=note_id).first()

    def _parse_payload(self, data):
        content = str(data.get("content") or "").strip()
        if not content:
            return None, "留言内容不能为空"
        if len(content) > NOTE_CONTENT_MAX_LENGTH:
            return None, f"留言内容不能超过 {NOTE_CONTENT_MAX_LENGTH} 个字符"
        values = {"content": content}
        if "is_pinned" in data:
            values["is_pinned"] = bool(data.get("is_pinned"))
        return values, None

    def get(self, request, note_id=None):
        if note_id is not None:
            note = self._get_note(note_id)
            if note is None:
                return Response({
                    "code": 1,
                    "msg": "留言不存在",
                    "data": None
                }, status=status.HTTP_404_NOT_FOUND)
            return Response({
                "code": 0,
                "msg": "success",
                "data": {"note": NoteAdminSerializer(note).data}
            })

        page = int(request.GET.get("page", 1) or 1)
        page_size = int(request.GET.get("size", 10) or 10)
        keyword = (
            request.GET.get("keyword")
            or request.GET.get("keywords")
            or ""
        ).strip()
        pinned_filter = (request.GET.get("is_pinned") or "").strip()
        queryset = Note.objects.select_related("author").all().order_by(
            "-is_pinned", "-created_at", "-id"
        )
        if keyword:
            queryset = queryset.filter(
                Q(content__icontains=keyword) | Q(author__username__icontains=keyword)
            )
        if pinned_filter in ("0", "1"):
            queryset = queryset.filter(is_pinned=(pinned_filter == "1"))
        paginator = Paginator(queryset, page_size)
        current_page = paginator.get_page(page)
        data = NoteAdminSerializer(current_page.object_list, many=True).data
        return Response({
            "code": 200,
            "msg": "success",
            "data": {
                "notes": data,
                "total": paginator.count,
                "total_pages": paginator.num_pages,
                "current_page": page if paginator.num_pages == 0 else current_page.number,
                "page_size": page_size,
            }
        })

    def put(self, request, note_id=None):
        note = self._get_note(note_id)
        if note is None:
            return Response({
                "code": 1,
                "msg": "留言不存在",
                "data": None
            }, status=status.HTTP_404_NOT_FOUND)
        values, error = self._parse_payload(request.data or {})
        if error:
            return Response({
                "code": 1,
                "msg": error,
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)
        note.content = values["content"]
        if "is_pinned" in values:
            note.is_pinned = values["is_pinned"]
        note.save(update_fields=["content", "is_pinned"])
        return Response({
            "code": 0,
            "msg": "留言更新成功",
            "data": {"note": NoteAdminSerializer(note).data}
        })

    def patch(self, request, note_id=None):
        note = self._get_note(note_id)
        if note is None:
            return Response({
                "code": 1,
                "msg": "留言不存在",
                "data": None
            }, status=status.HTTP_404_NOT_FOUND)
        if "is_pinned" not in request.data:
            return Response({
                "code": 1,
                "msg": "缺少要更新的字段",
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)
        note.is_pinned = bool(request.data.get("is_pinned"))
        note.save(update_fields=["is_pinned"])
        return Response({
            "code": 0,
            "msg": "留言已置顶" if note.is_pinned else "已取消置顶",
            "data": {"note": NoteAdminSerializer(note).data}
        })

    def delete(self, request, note_id=None):
        note = self._get_note(note_id)
        if note is None:
            return Response({
                "code": 1,
                "msg": "留言不存在",
                "data": None
            }, status=status.HTTP_404_NOT_FOUND)
        note.delete()
        return Response({
            "code": 0,
            "msg": "留言已删除",
            "data": None
        })