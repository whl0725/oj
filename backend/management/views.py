from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
#from django.db.models.fields import return_None
from django.conf import settings
from django.db import transaction
from django.db.models import Q, ProtectedError
from django.utils import timezone
from django_ckeditor_5.forms import UploadFileForm
from django_ckeditor_5.views import NoImageException, handle_uploaded_file, image_verify
from problem.models import Problem, ProblemTest,ProblemTag
from rest_framework.authentication import SessionAuthentication, TokenAuthentication
from rest_framework.permissions import BasePermission
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.authentication import JWTAuthentication
# Create your views here.
from home.models import Announcement
from management.serializers import (
    AnnouncementAdminViewAPI as AnnouncementAdminViewSerializer,
    ProblemTestListSerializer,
    ProblemTagListSerializer,
    ProblemAdminListSerializer,
    ProblemAdminDetailSerializer,
    UserAdminListSerializer,
    UserAdminDetailSerializer,
)
from user.models import AdminType, AdminPermission, User, UserProfile
from user.permissions import (
    MODULE_LABELS,
    get_module_permissions,
)


class IsAdminRole(BasePermission):
    """仅管理员可上传富文本图片"""

    message = "没有上传文件的权限"

    def has_permission(self, request, view):
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and not getattr(user, "is_disabled", False)
            and user.is_admin_role()
        )


class CKEditorUploadImageView(APIView):
    """复用 django_ckeditor_5 的图片上传逻辑，支持前端 JWT 与 Django Admin 会话鉴权"""

    authentication_classes = [JWTAuthentication, TokenAuthentication, SessionAuthentication]
    permission_classes = [IsAdminRole]

    def post(self, request):
        upload = request.FILES.get("upload")
        if not upload:
            return Response({
                "error": {"message": "未选择要上传的文件"}
            }, status=status.HTTP_400_BAD_REQUEST)

        form = UploadFileForm(request.POST, request.FILES)
        if not form.is_valid():
            errors = form.errors.get("upload") or ["文件校验失败"]
            return Response({
                "error": {"message": errors[0]}
            }, status=status.HTTP_400_BAD_REQUEST)

        if not getattr(settings, "CKEDITOR_5_ALLOW_ALL_FILE_TYPES", False):
            try:
                image_verify(upload)
            except NoImageException:
                return Response({
                    "error": {"message": "上传的文件不是有效的图片"}
                }, status=status.HTTP_400_BAD_REQUEST)

        url = handle_uploaded_file(upload)
        return Response({"url": url})


class AnnouncementAdminViewAPI(APIView):

    def get(self, request):
        # 传 id 时返回单条公告，供后台编辑页使用
        announcement_id = request.GET.get('id')
        if announcement_id:
            try:
                announcement = Announcement.objects.get(id=announcement_id)
            except Announcement.DoesNotExist:
                return Response({
                    "code": 1,
                    "msg": "公告不存在",
                    "data": None
                }, status=status.HTTP_404_NOT_FOUND)
            serializer = AnnouncementAdminViewSerializer(announcement)
            return Response({
                "code": 0,
                "msg": "success",
                "data": {
                    "announcement": serializer.data
                }
            })

        page = int(request.GET.get('page', 1) or 1)
        page_size = int(request.GET.get('size', 10) or 10)
        keyword = request.GET.get('keyword', '').strip()
        announcements = Announcement.objects.all()
        if keyword:
            announcements = announcements.filter(title__icontains=keyword)
        paginator = Paginator(announcements, page_size)
        current_page = paginator.get_page(page)
        serializer = AnnouncementAdminViewSerializer(current_page.object_list, many=True)
        return Response({
            "code": 200,
            "msg": "success",
            "data": {
                "announcements": serializer.data,
                "total": paginator.count,
                "total_pages": paginator.num_pages,
                "current_page": current_page.number,
                "page_size": page_size,
            }
        })

    def _get_announcement(self, announcement_id):
        try:
            return Announcement.objects.get(id=announcement_id)
        except (Announcement.DoesNotExist, ValueError, TypeError):
            return None

    def post(self, request):
        data = request.data or {}
        title = (data.get('title') or '').strip()
        content = data.get('content') or ''
        if not title:
            return Response({
                "code": 1,
                "msg": "公告标题不能为空",
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)
        if not str(content).strip():
            return Response({
                "code": 1,
                "msg": "公告内容不能为空",
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)
        announcement = Announcement.objects.create(
            title=title,
            content=content,
            visible=bool(data.get('visible', True)),
            created_by=request.user
        )
        return Response({
            "code": 0,
            "msg": "公告已创建",
            "data": {
                "announcement": AnnouncementAdminViewSerializer(announcement).data
            }
        })

    def put(self, request):
        data = request.data or {}
        announcement_id = data.get('id') or request.GET.get('id')
        if not announcement_id:
            return Response({
                "code": 1,
                "msg": "缺少公告ID",
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)
        announcement = self._get_announcement(announcement_id)
        if announcement is None:
            return Response({
                "code": 1,
                "msg": "公告不存在",
                "data": None
            }, status=status.HTTP_404_NOT_FOUND)
        if 'title' in data:
            title = (data.get('title') or '').strip()
            if not title:
                return Response({
                    "code": 1,
                    "msg": "公告标题不能为空",
                    "data": None
                }, status=status.HTTP_400_BAD_REQUEST)
            announcement.title = title
        if 'content' in data:
            content = data.get('content') or ''
            if not str(content).strip():
                return Response({
                    "code": 1,
                    "msg": "公告内容不能为空",
                    "data": None
                }, status=status.HTTP_400_BAD_REQUEST)
            announcement.content = content
        if 'visible' in data:
            announcement.visible = bool(data.get('visible'))
        announcement.save()
        return Response({
            "code": 0,
            "msg": "公告已更新",
            "data": {
                "announcement": AnnouncementAdminViewSerializer(announcement).data
            }
        })

    def patch(self, request):
        data = request.data or {}
        announcement_id = data.get('id') or request.GET.get('id')
        if not announcement_id:
            return Response({
                "code": 1,
                "msg": "缺少公告ID",
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)
        if 'visible' not in data:
            return Response({
                "code": 1,
                "msg": "缺少要更新的字段",
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)
        announcement = self._get_announcement(announcement_id)
        if announcement is None:
            return Response({
                "code": 1,
                "msg": "公告不存在",
                "data": None
            }, status=status.HTTP_404_NOT_FOUND)
        announcement.visible = bool(data.get('visible'))
        announcement.save()
        return Response({
            "code": 0,
            "msg": "状态已更新",
            "data": {
                "id": announcement.id,
                "visible": announcement.visible
            }
        })

    def delete(self, request):
        announcement_id = request.data.get('id') if isinstance(request.data, dict) else None
        announcement_id = announcement_id or request.GET.get('id')
        if not announcement_id:
            return Response({
                "code": 1,
                "msg": "缺少公告ID",
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)
        announcement = self._get_announcement(announcement_id)
        if announcement is None:
            return Response({
                "code": 1,
                "msg": "公告不存在",
                "data": None
            }, status=status.HTTP_404_NOT_FOUND)
        announcement.delete()
        return Response({
            "code": 0,
            "msg": "公告已删除",
            "data": None
        })



class ProfileAdminView(APIView):
    def get(self, request):
        return Response({"code": 200, "msg": "success", "data": "Hello, world"})

    def post(self, request):
        return Response({"code": 200, "msg": "success", "data": "Hello, world"})

    def put(self, request):
        return Response({"code": 200, "msg": "success", "data": "Hello, world"})

    def delete(self, request):
        return Response({"code": 200, "msg": "success", "data": "Hello, world"})


class UserAdminListAPIView(APIView):
    """后台用户列表接口"""

    def get(self, request):
        page = int(request.GET.get("page", 1) or 1)
        page_size = int(request.GET.get("size", 10) or 10)
        keyword = (
            request.GET.get("keyword")
            or request.GET.get("keywords")
            or request.GET.get("key")
            or ""
        ).strip()
        queryset = User.objects.all().order_by("id")
        if keyword:
            queryset = queryset.filter(
                Q(username__icontains=keyword) | Q(email__icontains=keyword)
            )
        paginator = Paginator(queryset, page_size)
        current_page = paginator.get_page(page)
        data = UserAdminListSerializer(current_page.object_list, many=True).data
        return Response({
            "code": 200,
            "msg": "success",
            "data": {
                "users": data,
                "total": paginator.count,
                "total_pages": paginator.num_pages,
                "current_page": current_page.number,
                "page_size": page_size,
            }
        })


class UserAdminDetailAPIView(APIView):
    """后台用户详情、编辑、删除"""

    def _get_target(self, user_id):
        try:
            return User.objects.get(id=user_id)
        except User.DoesNotExist:
            return None

    def get(self, request, user_id):
        target = self._get_target(user_id)
        if target is None:
            return Response({
                "code": 1,
                "msg": "用户不存在",
                "data": None
            }, status=status.HTTP_404_NOT_FOUND)
        return Response({
            "code": 0,
            "msg": "success",
            "data": {"user": UserAdminDetailSerializer(target).data}
        })

    def put(self, request, user_id):
        target = self._get_target(user_id)
        if target is None:
            return Response({
                "code": 1,
                "msg": "用户不存在",
                "data": None
            }, status=status.HTTP_404_NOT_FOUND)
        data = request.data or {}
        if "email" in data:
            email = (data.get("email") or "").strip()
            if email and User.objects.filter(email=email).exclude(id=target.id).exists():
                return Response({
                    "code": 1,
                    "msg": "邮箱已被其他用户使用",
                    "data": None
                }, status=status.HTTP_400_BAD_REQUEST)
            target.email = email
            target.save(update_fields=["email"])

        profile_fields = [
            "real_name", "school", "major", "language",
            "github", "blog", "mood"
        ]
        profile = UserProfile.objects.filter(user=target).first()
        if profile is None:
            profile = UserProfile.objects.create(user=target)
        changed = False
        for field in profile_fields:
            if field in data:
                value = data.get(field)
                value = value.strip() if isinstance(value, str) else value
                setattr(profile, field, value or None)
                changed = True
        if changed:
            profile.save()
        return Response({
            "code": 0,
            "msg": "用户信息已更新",
            "data": {"user": UserAdminDetailSerializer(target).data}
        })

    def delete(self, request, user_id):
        target = self._get_target(user_id)
        if target is None:
            return Response({
                "code": 1,
                "msg": "用户不存在",
                "data": None
            }, status=status.HTTP_404_NOT_FOUND)
        if target.is_super_admin():
            return Response({
                "code": 1,
                "msg": "超级管理员不可删除",
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)
        if target.id == request.user.id:
            return Response({
                "code": 1,
                "msg": "不能删除当前登录账号",
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)
        try:
            with transaction.atomic():
                AdminPermission.objects.filter(user=target).delete()
                target.delete()
        except ProtectedError:
            return Response({
                "code": 1,
                "msg": "该用户存在关联数据（题目/提交记录/公告等），无法删除",
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)
        return Response({
            "code": 0,
            "msg": "用户已删除",
            "data": None
        })


class UserAdminStatusAPIView(APIView):
    """启用/禁用用户"""

    def patch(self, request, user_id):
        try:
            target = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response({
                "code": 1,
                "msg": "用户不存在",
                "data": None
            }, status=status.HTTP_404_NOT_FOUND)
        if "is_disabled" not in request.data:
            return Response({
                "code": 1,
                "msg": "缺少要更新的字段",
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)
        if target.is_super_admin():
            return Response({
                "code": 1,
                "msg": "超级管理员不可禁用",
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)
        disabled = bool(request.data.get("is_disabled"))
        if disabled and target.id == request.user.id:
            return Response({
                "code": 1,
                "msg": "不能禁用当前登录账号",
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)
        target.is_disabled = disabled
        target.is_active = not disabled
        target.save(update_fields=["is_disabled", "is_active"])
        return Response({
            "code": 0,
            "msg": "账号已禁用" if disabled else "账号已启用",
            "data": {
                "id": target.id,
                "is_disabled": target.is_disabled,
                "is_active": target.is_active,
            }
        })


class UserAdminResetPasswordAPIView(APIView):
    """重置用户密码"""

    def post(self, request, user_id):
        try:
            target = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response({
                "code": 1,
                "msg": "用户不存在",
                "data": None
            }, status=status.HTTP_404_NOT_FOUND)
        if target.is_super_admin() and not request.user.is_super_admin():
            return Response({
                "code": 1,
                "msg": "没有权限重置超级管理员密码",
                "data": None
            }, status=status.HTTP_403_FORBIDDEN)
        password = (request.data.get("password") or "").strip()
        if len(password) < 6:
            return Response({
                "code": 1,
                "msg": "新密码长度不能少于 6 位",
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)
        target.set_password(password)
        target.save(update_fields=["password"])
        return Response({
            "code": 0,
            "msg": "密码已重置",
            "data": None
        })


class UserAdminAssignAdminAPIView(APIView):
    """将用户设为管理员，并默认分配最低权限（全部模块仅可查看）"""

    def post(self, request, user_id):
        if not request.user.is_super_admin():
            return Response({
                "code": 1,
                "msg": "仅超级管理员可分配管理权限",
                "data": None
            }, status=status.HTTP_403_FORBIDDEN)
        try:
            target = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response({
                "code": 1,
                "msg": "用户不存在",
                "data": None
            }, status=status.HTTP_404_NOT_FOUND)
        if target.is_super_admin():
            return Response({
                "code": 1,
                "msg": "该用户已是超级管理员，无需分配",
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)
        if not target.is_admin_role():
            target.admin_type = AdminType.ADMIN
            target.save(update_fields=["admin_type"])
        for module, _ in MODULE_LABELS:
            AdminPermission.objects.get_or_create(
                user=target,
                module=module,
                defaults={
                    "can_view": True,
                    "can_edit": False,
                    "can_delete": False,
                },
            )
        return Response({
            "code": 0,
            "msg": "已分配管理员权限（默认仅可查看）",
            "data": {
                "id": target.id,
                "admin_type": target.admin_type,
            }
        })


class AdminListAPIView(APIView):
    """管理员列表，供超管配置模块权限时选择"""

    def get(self, request):
        admins = User.objects.filter(
            admin_type__in=[AdminType.ADMIN, AdminType.SUPER_ADMIN]
        ).order_by("username")
        return Response({
            "code": 0,
            "msg": "success",
            "data": {
                "admins": [
                    {
                        "id": user.id,
                        "username": user.username,
                        "admin_type": user.admin_type,
                        "is_super_admin": user.is_super_admin(),
                    }
                    for user in admins
                ]
            }
        })


class AdminPermissionAPIView(APIView):
    """超管查询/设置某个管理员的模块权限"""

    def get(self, request, user_id):
        try:
            target = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response({
                "code": 1,
                "msg": "用户不存在",
                "data": None
            }, status=status.HTTP_404_NOT_FOUND)
        if not target.is_admin_role():
            return Response({
                "code": 1,
                "msg": "该用户不是管理员",
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)

        permissions = get_module_permissions(target)
        return Response({
            "code": 0,
            "msg": "success",
            "data": {
                "user": {
                    "id": target.id,
                    "username": target.username,
                    "is_super_admin": target.is_super_admin(),
                },
                "modules": [
                    {
                        "module": module,
                        "label": label,
                        "view": permissions[module]["view"],
                        "edit": permissions[module]["edit"],
                        "delete": permissions[module]["delete"],
                    }
                    for module, label in MODULE_LABELS
                ],
            }
        })

    def put(self, request, user_id):
        try:
            target = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response({
                "code": 1,
                "msg": "用户不存在",
                "data": None
            }, status=status.HTTP_404_NOT_FOUND)
        if not target.is_admin_role():
            return Response({
                "code": 1,
                "msg": "该用户不是管理员",
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)
        if target.is_super_admin():
            return Response({
                "code": 1,
                "msg": "超级管理员拥有全部权限，无需配置",
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)

        permissions = request.data.get("permissions")
        if not isinstance(permissions, list):
            return Response({
                "code": 1,
                "msg": "参数格式错误",
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)

        valid_modules = {module for module, _ in MODULE_LABELS}
        payload = {}
        for item in permissions:
            module = item.get("module")
            if module not in valid_modules:
                return Response({
                    "code": 1,
                    "msg": f"未知模块：{module}",
                    "data": None
                }, status=status.HTTP_400_BAD_REQUEST)
            can_view = bool(item.get("view"))
            can_edit = bool(item.get("edit"))
            can_delete = bool(item.get("delete"))
            # 编辑/删除依赖查看权限
            if can_edit or can_delete:
                can_view = True
            payload[module] = {
                "can_view": can_view,
                "can_edit": can_edit,
                "can_delete": can_delete,
            }

        for module, values in payload.items():
            AdminPermission.objects.update_or_create(
                user=target, module=module, defaults=values
            )
        # 未提交的模块视为无权限
        AdminPermission.objects.filter(user=target).exclude(
            module__in=payload.keys()
        ).delete()

        return Response({
            "code": 0,
            "msg": "权限已更新",
            "data": None
        })

"""
    后台题目中心API
"""
def problem_has_testcases(problem):
    try:
        test_data = problem.test_data.test
    except Exception:
        return False
    return isinstance(test_data, list) and len(test_data) > 0


class ProBlems(APIView):

    def get(self, request, problem_id=None):
        # 题目详情
        if problem_id is not None:
            try:
                problem = Problem.objects.get(id=problem_id)
            except Problem.DoesNotExist:
                return Response({
                    "code": 1,
                    "msg": "题目不存在",
                    "data": None
                }, status=status.HTTP_404_NOT_FOUND)
            return Response({
                "code": 0,
                "msg": "success",
                "data": {
                    "problem": ProblemAdminDetailSerializer(problem).data
                }
            })

        # 题目列表
        page = int(request.GET.get("page", 1) or 1)
        page_size = int(request.GET.get("size", 10) or 10)
        keyword = (request.GET.get("keyword") or request.GET.get("keywords") or request.GET.get("key") or "").strip()
        difficulty = (request.GET.get("difficulty") or "").strip()
        mode = (request.GET.get("mode") or "").strip()
        queryset = Problem.objects.all().order_by("id")
        if keyword:
            if keyword.isdigit():
                queryset = queryset.filter(Q(_id__icontains=keyword) | Q(title__icontains=keyword))
            else:
                queryset = queryset.filter(title__icontains=keyword)
        if difficulty:
            queryset = queryset.filter(difficulty=difficulty)
        if mode:
            queryset = queryset.filter(mode=mode)
        paginator = Paginator(queryset, page_size)
        current_page = paginator.get_page(page)
        data = ProblemAdminListSerializer(current_page.object_list, many=True).data
        return Response({
            "code": 200,
            "msg": "success",
            "data": {
                "problems": data,
                "total": paginator.count,
                "total_pages": paginator.num_pages,
                "current_page": page if paginator.num_pages == 0 else current_page.number,
                "page_size": page_size,
            }
        })

    def post(self, request):
        data = request.data
        problem_display_id = (data.get("_id") or "").strip()
        title = (data.get("title") or "").strip()
        if not problem_display_id or not title:
            return Response({
                "code": 1,
                "msg": "题目ID和标题不能为空",
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)
        if Problem.objects.filter(_id=problem_display_id).exists():
            return Response({
                "code": 1,
                "msg": "题目ID已存在",
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)
        problem = Problem.objects.create(
            _id=problem_display_id,
            title=title,
            description=data.get("description") or "",
            hint=data.get("hint") or "",
            source=data.get("source") or "",
            difficulty=str(data.get("difficulty") or "1"),
            mode=data.get("mode") or "OI",
            visible=bool(data.get("visible", True)),
            is_public=bool(data.get("is_public", True)),
            samples=data.get("samples") or [],
            languages=data.get("languages") or {},
            time_limit=data.get("time_limit") or {},
            memory_limit=data.get("memory_limit") or {},
            created_by=request.user,
        )
        tag_ids = data.get("tag_ids") or []
        if tag_ids:
            problem.tags.set(ProblemTag.objects.filter(id__in=tag_ids))
        return Response({
            "code": 0,
            "msg": "题目创建成功",
            "data": {"id": problem.id}
        })

    def put(self, request, problem_id=None):
        if problem_id is None:
            return Response({
                "code": 1,
                "msg": "缺少题目ID",
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)
        try:
            problem = Problem.objects.get(id=problem_id)
        except Problem.DoesNotExist:
            return Response({
                "code": 1,
                "msg": "题目不存在",
                "data": None
            }, status=status.HTTP_404_NOT_FOUND)
        data = request.data
        if "_id" in data:
            problem_display_id = (data.get("_id") or "").strip()
            if not problem_display_id:
                return Response({
                    "code": 1,
                    "msg": "题目ID不能为空",
                    "data": None
                }, status=status.HTTP_400_BAD_REQUEST)
            if Problem.objects.filter(_id=problem_display_id).exclude(id=problem.id).exists():
                return Response({
                    "code": 1,
                    "msg": "题目ID已存在",
                    "data": None
                }, status=status.HTTP_400_BAD_REQUEST)
            problem._id = problem_display_id
        for field in ["title", "description", "hint", "source", "mode", "samples", "languages", "time_limit", "memory_limit"]:
            if field in data:
                setattr(problem, field, data.get(field))
        if "difficulty" in data:
            problem.difficulty = str(data.get("difficulty") or "1")
        if "visible" in data:
            target_visible = bool(data.get("visible"))
            if target_visible and not problem.visible and not problem_has_testcases(problem):
                return Response({
                    "code": 1,
                    "msg": "该题目没有对应的测试用例，无法设为可见",
                    "data": None
                }, status=status.HTTP_400_BAD_REQUEST)
            problem.visible = target_visible
        if "is_public" in data:
            problem.is_public = bool(data.get("is_public"))
        if "tag_ids" in data:
            tag_ids = data.get("tag_ids") or []
            problem.tags.set(ProblemTag.objects.filter(id__in=tag_ids))
        problem.last_update_time = timezone.now()
        problem.save()
        return Response({
            "code": 0,
            "msg": "题目更新成功",
            "data": {"id": problem.id}
        })

    def patch(self, request, problem_id=None):
        if problem_id is None:
            return Response({
                "code": 1,
                "msg": "缺少题目ID",
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)
        try:
            problem = Problem.objects.get(id=problem_id)
        except Problem.DoesNotExist:
            return Response({
                "code": 1,
                "msg": "题目不存在",
                "data": None
            }, status=status.HTTP_404_NOT_FOUND)
        if "visible" not in request.data:
            return Response({
                "code": 1,
                "msg": "缺少要更新的字段",
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)
        target_visible = bool(request.data.get("visible"))
        if target_visible and not problem.visible and not problem_has_testcases(problem):
            return Response({
                "code": 1,
                "msg": "该题目没有对应的测试用例，无法设为可见",
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)
        problem.visible = target_visible
        problem.last_update_time = timezone.now()
        problem.save()
        return Response({
            "code": 0,
            "msg": "状态已更新",
            "data": {"id": problem.id, "visible": problem.visible}
        })

    def delete(self, request, problem_id=None):
        if problem_id is None:
            return Response({
                "code": 1,
                "msg": "缺少题目ID",
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)
        try:
            problem = Problem.objects.get(id=problem_id)
        except Problem.DoesNotExist:
            return Response({
                "code": 1,
                "msg": "题目不存在",
                "data": None
            }, status=status.HTTP_404_NOT_FOUND)
        try:
            problem.delete()
        except ProtectedError:
            return Response({
                "code": 1,
                "msg": "该题目存在提交记录，无法删除",
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)
        return Response({
            "code": 0,
            "msg": "题目已删除",
            "data": None
        })



"""
    测试用例API
"""
class ProblemTestAPIView(APIView):
    def get(self, request):
        page = int(request.GET.get("page", 1))
        page_size = int(request.GET.get("size", 10))
        keyword = (request.GET.get("keyword") or request.GET.get("keywords") or request.GET.get("key") or "").strip()
        queryset = Problem.objects.all()
        if keyword:
            if keyword.isdigit():
                queryset = queryset.filter(_id__icontains=keyword)
            else:
                queryset = queryset.filter(title__icontains=keyword)
        paginator = Paginator(queryset, page_size)
        current_page = paginator.page(page)

        problems = current_page if isinstance(current_page, list) else current_page.object_list
        data = ProblemTestListSerializer(problems, many=True).data

        return Response({
            "code": 200,
            "msg": "success",
            "data": {
                "problems": data,
                "total": paginator.count,
                "total_pages": paginator.num_pages,
                "current_page": page if paginator.num_pages == 0 else current_page.number,
                "page_size": page_size,
            }
        })

    def delete(self, request):
        problem_id = (
            request.data.get("problem_id")
            or request.query_params.get("problem_id")
            or request.data.get("id")
        )
        if not problem_id:
            return Response({
                "code": 1,
                "msg": "缺少题目ID",
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)

        try:
            problem = Problem.objects.get(id=problem_id)
        except (Problem.DoesNotExist, ValueError, TypeError):
            return Response({
                "code": 1,
                "msg": "题目不存在",
                "data": None
            }, status=status.HTTP_404_NOT_FOUND)

        deleted, _ = ProblemTest.objects.filter(problem=problem).delete()
        if not deleted:
            return Response({
                "code": 1,
                "msg": "该题目暂无测试用例",
                "data": None
            })
        return Response({
            "code": 0,
            "msg": "测试用例已删除",
            "data": None
        })

    def put(self, request):
        problem_id = request.data.get("problem_id")
        return Response({
            "code": 200,
            "msg": "success",
            "data": {  }
        })


class ProBlemsTagsAPIView(APIView):

    def get(self, request):
        page = int(request.GET.get("page", 1))
        page_size = int(request.GET.get("size", 10))
        keyword = (request.GET.get("keyword") or request.GET.get("keywords") or request.GET.get("key") or "")
        queryset = ProblemTag.objects.all()
        if keyword:
            if keyword.isdigit():
                queryset = queryset.filter(id=keyword)
            else:
                queryset = queryset.filter(name__icontains=keyword)
        paginator = Paginator(queryset, page_size)
        current_page = paginator.page(page)
        # 序列化
        data = ProblemTagListSerializer(current_page.object_list, many=True).data
        
        return Response({
            "code": 200,
            "msg": "success",
            "data": {
                "problems": data,
                "total": paginator.count,
                "total_pages": paginator.num_pages,
                "current_page": page if paginator.num_pages == 0 else current_page.number,
                "page_size": page_size,
            }
        })

    def post(self, request):
        name = request.data.get("name").strip()
        if ProblemTag.objects.filter(name__iexact=name).exists():
            return Response({
                "code": 1,
                "msg": "标签名称已存在",
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)
        tag = ProblemTag.objects.create(name=name)
        return Response({
            "code": 200,
            "msg": "标签创建成功",
            "data": ProblemTagListSerializer(tag).data
        })

    def put(self, request):
        tag_id = request.data.get("id")
        name = (request.data.get("name") or "").strip()
        if not tag_id or not name:
            return Response({
                "code": 1,
                "msg": "缺少标签ID或名称",
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)
        try:
            tag = ProblemTag.objects.get(id=tag_id)
        except (ProblemTag.DoesNotExist, ValueError, TypeError):
            return Response({
                "code": 1,
                "msg": "标签不存在",
                "data": None
            }, status=status.HTTP_404_NOT_FOUND)
        if ProblemTag.objects.filter(name__iexact=name).exclude(id=tag.id).exists():
            return Response({
                "code": 1,
                "msg": "标签名称已存在",
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)
        tag.name = name
        tag.save()
        return Response({
            "code": 0,
            "msg": "标签修改成功",
            "data": ProblemTagListSerializer(tag).data
        })

    def delete(self, request):
        tag_id = request.data.get("id") or request.query_params.get("id")
        if not tag_id:
            return Response({
                "code": 1,
                "msg": "缺少标签ID",
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)
        try:
            tag = ProblemTag.objects.get(id=tag_id)
        except (ProblemTag.DoesNotExist, ValueError, TypeError):
            return Response({
                "code": 1,
                "msg": "标签不存在",
                "data": None
            }, status=status.HTTP_404_NOT_FOUND)
        tag.delete()
        return Response({
            "code": 0,
            "msg": "标签已删除",
            "data": None
        })
