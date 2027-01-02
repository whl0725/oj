from datetime import datetime

from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
#from django.db.models.fields import return_None
from django.conf import settings
from django.core.cache import cache
from django.db import transaction
from django.db.models import Q, ProtectedError, Case, When, Value, IntegerField
from django.utils import timezone
from django.utils.dateparse import parse_date, parse_datetime
from django_ckeditor_5.forms import UploadFileForm
from django_ckeditor_5.views import NoImageException, handle_uploaded_file, image_verify
from AI.models import KnowledgeBase
from competition.models import Competition, CompetitionProblem
from judger.constants import JUDGE_SERVER_CACHE_KEY
from judger.models import JudgeServer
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
    CompetitionAdminDetailSerializer,
    CompetitionAdminListSerializer,
    CompetitionAnnouncementAdminSerializer,
    CompetitionProblemAdminSerializer,
    ProblemTestListSerializer,
    ProblemTagListSerializer,
    ProblemAdminListSerializer,
    ProblemAdminDetailSerializer,
    JudgeServerAdminSerializer,
    KnowledgeBaseAdminSerializer,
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
        queryset = User.objects.annotate(
            role_priority=Case(
                When(admin_type=AdminType.SUPER_ADMIN, then=Value(0)),
                When(admin_type=AdminType.ADMIN, then=Value(1)),
                default=Value(2),
                output_field=IntegerField(),
            )
        ).order_by("role_priority", "id")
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

    def post(self, request):
        username = (request.data.get("username") or "").strip()
        password = (request.data.get("password") or "").strip()
        email = (request.data.get("email") or "").strip()
        admin_type = request.data.get("admin_type") or AdminType.REGULAR_USER
        if not username:
            return Response({
                "code": 1,
                "msg": "用户名不能为空",
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)
        if User.objects.filter(username=username).exists():
            return Response({
                "code": 1,
                "msg": "用户名已存在",
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)
        if len(password) < 6:
            return Response({
                "code": 1,
                "msg": "密码长度不能少于 6 位",
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)
        if admin_type not in (AdminType.REGULAR_USER, AdminType.ADMIN):
            return Response({
                "code": 1,
                "msg": "用户角色不合法",
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)
        if admin_type == AdminType.ADMIN and not request.user.is_super_admin():
            return Response({
                "code": 1,
                "msg": "仅超级管理员可创建管理员账号",
                "data": None
            }, status=status.HTTP_403_FORBIDDEN)
        if email and User.objects.filter(email=email).exists():
            return Response({
                "code": 1,
                "msg": "邮箱已被其他用户使用",
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)
        with transaction.atomic():
            user = User(
                username=username,
                email=email or None,
                admin_type=admin_type,
                is_active=True,
                is_staff=admin_type == AdminType.ADMIN,
            )
            user.set_password(password)
            user.save()
            UserProfile.objects.create(user=user)
            if admin_type == AdminType.ADMIN:
                for module, _ in MODULE_LABELS:
                    AdminPermission.objects.create(
                        user=user,
                        module=module,
                        can_view=True,
                        can_edit=False,
                        can_delete=False,
                    )
        return Response({
            "code": 0,
            "msg": "用户创建成功",
            "data": {"user": UserAdminListSerializer(user).data}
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
        admins_data = []
        for user in admins:
            profile = getattr(user, "userprofile", None)
            admins_data.append({
                "id": user.id,
                "username": user.username,
                "admin_type": user.admin_type,
                "is_super_admin": user.is_super_admin(),
                "avatar": profile.avatar if profile and profile.avatar else "/static/default.jpg",
            })
        return Response({
            "code": 0,
            "msg": "success",
            "data": {
                "admins": admins_data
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


"""
    后台判题机管理API
"""
class JudgerAdminAPIView(APIView):
    """判题机列表、详情、新增、编辑、启停与删除"""

    def _get_server(self, server_id):
        try:
            return JudgeServer.objects.get(id=server_id)
        except (JudgeServer.DoesNotExist, ValueError, TypeError):
            return None

    def _parse_payload(self, data, instance=None):
        """校验请求数据并返回 (字段字典, 错误信息)"""
        values = {}
        if instance is None or "server_name" in data:
            name = (data.get("server_name") or "").strip()
            if not name:
                return None, "判题机名称不能为空"
            values["server_name"] = name
        if instance is None or "server_ip" in data:
            ip = (data.get("server_ip") or "").strip()
            if not ip:
                return None, "服务器 IP 不能为空"
            values["server_ip"] = ip
        if instance is None or "server_port" in data:
            try:
                port = int(data.get("server_port"))
            except (TypeError, ValueError):
                return None, "端口必须为整数"
            if not (1 <= port <= 65535):
                return None, "端口范围应为 1-65535"
            values["server_port"] = port
        if instance is None or "server_token" in data:
            token = (data.get("server_token") or "").strip()
            if not token:
                return None, "通信 Token 不能为空"
            values["server_token"] = token

        ip = values.get("server_ip", instance.server_ip if instance else "")
        port = values.get("server_port", instance.server_port if instance else None)
        duplicate = JudgeServer.objects.filter(server_ip=ip, server_port=port)
        if instance is not None:
            duplicate = duplicate.exclude(id=instance.id)
        if duplicate.exists():
            return None, "该地址和端口的判题机已存在"
        return values, None

    def get(self, request, server_id=None):
        if server_id is not None:
            server = self._get_server(server_id)
            if server is None:
                return Response({
                    "code": 1,
                    "msg": "判题机不存在",
                    "data": None
                }, status=status.HTTP_404_NOT_FOUND)
            return Response({
                "code": 0,
                "msg": "success",
                "data": {"judger": JudgeServerAdminSerializer(server).data}
            })

        page = int(request.GET.get("page", 1) or 1)
        page_size = int(request.GET.get("size", 10) or 10)
        keyword = (
            request.GET.get("keyword")
            or request.GET.get("keywords")
            or request.GET.get("key")
            or ""
        ).strip()
        status_filter = (request.GET.get("status") or "").strip()
        queryset = JudgeServer.objects.all().order_by("id")
        if keyword:
            queryset = queryset.filter(
                Q(server_name__icontains=keyword) | Q(server_ip__icontains=keyword)
            )
        if status_filter:
            # 状态包含心跳与禁用判断，需先序列化后按有效状态过滤
            items = JudgeServerAdminSerializer(queryset, many=True).data
            items = [item for item in items if item["status"] == status_filter]
            paginator = Paginator(items, page_size)
            current_page = paginator.get_page(page)
            data = list(current_page.object_list)
        else:
            paginator = Paginator(queryset, page_size)
            current_page = paginator.get_page(page)
            data = JudgeServerAdminSerializer(current_page.object_list, many=True).data
        return Response({
            "code": 200,
            "msg": "success",
            "data": {
                "judgers": data,
                "total": paginator.count,
                "total_pages": paginator.num_pages,
                "current_page": page if paginator.num_pages == 0 else current_page.number,
                "page_size": page_size,
            }
        })

    def post(self, request):
        values, error = self._parse_payload(request.data or {})
        if error:
            return Response({
                "code": 1,
                "msg": error,
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)
        server = JudgeServer.objects.create(
            server_name=values["server_name"],
            server_ip=values["server_ip"],
            server_port=values["server_port"],
            server_token=values["server_token"],
            server_status="0",
            is_disabled=False,
        )
        cache.delete(JUDGE_SERVER_CACHE_KEY)
        return Response({
            "code": 0,
            "msg": "判题机创建成功",
            "data": {"judger": JudgeServerAdminSerializer(server).data}
        })

    def put(self, request, server_id=None):
        server = self._get_server(server_id)
        if server is None:
            return Response({
                "code": 1,
                "msg": "判题机不存在",
                "data": None
            }, status=status.HTTP_404_NOT_FOUND)
        values, error = self._parse_payload(request.data or {}, instance=server)
        if error:
            return Response({
                "code": 1,
                "msg": error,
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)
        if values:
            # 使用 update 避免 auto_now 刷新最后心跳时间
            JudgeServer.objects.filter(id=server.id).update(**values)
            server.refresh_from_db()
        cache.delete(JUDGE_SERVER_CACHE_KEY)
        return Response({
            "code": 0,
            "msg": "判题机更新成功",
            "data": {"judger": JudgeServerAdminSerializer(server).data}
        })

    def patch(self, request, server_id=None):
        server = self._get_server(server_id)
        if server is None:
            return Response({
                "code": 1,
                "msg": "判题机不存在",
                "data": None
            }, status=status.HTTP_404_NOT_FOUND)
        if "is_disabled" not in request.data:
            return Response({
                "code": 1,
                "msg": "缺少要更新的字段",
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)
        disabled = bool(request.data.get("is_disabled"))
        JudgeServer.objects.filter(id=server.id).update(is_disabled=disabled)
        server.refresh_from_db()
        cache.delete(JUDGE_SERVER_CACHE_KEY)
        return Response({
            "code": 0,
            "msg": "判题机已禁用" if disabled else "判题机已启用",
            "data": {
                "id": server.id,
                "is_disabled": server.is_disabled,
                "judger": JudgeServerAdminSerializer(server).data,
            }
        })

    def delete(self, request, server_id=None):
        server = self._get_server(server_id)
        if server is None:
            return Response({
                "code": 1,
                "msg": "判题机不存在",
                "data": None
            }, status=status.HTTP_404_NOT_FOUND)
        server.delete()
        cache.delete(JUDGE_SERVER_CACHE_KEY)
        return Response({
            "code": 0,
            "msg": "判题机已删除",
            "data": None
        })


"""
    后台AI配置（知识库）管理API
"""
class AIConfigAdminAPIView(APIView):
    """AI 知识库配置的列表、详情、新增、编辑、启停与删除"""

    def _get_config(self, kb_id):
        try:
            return KnowledgeBase.objects.get(id=kb_id)
        except (KnowledgeBase.DoesNotExist, ValueError, TypeError):
            return None

    def _parse_payload(self, data, instance=None):
        """校验请求数据并返回 (字段字典, 错误信息)"""
        values = {}
        if instance is None or "name" in data:
            name = (data.get("name") or "").strip()
            if not name:
                return None, "配置名称不能为空"
            if len(name) > 100:
                return None, "配置名称不能超过 100 个字符"
            values["name"] = name
        if instance is None or "ip" in data:
            ip = (data.get("ip") or "").strip()
            if not ip:
                return None, "接口地址不能为空"
            if len(ip) > 100:
                return None, "接口地址不能超过 100 个字符"
            if not (ip.startswith("http://") or ip.startswith("https://")):
                return None, "接口地址必须以 http:// 或 https:// 开头"
            values["ip"] = ip
        if "app_id" in data:
            app_id = (data.get("app_id") or "").strip()
            if len(app_id) > 100:
                return None, "应用 ID 不能超过 100 个字符"
            values["app_id"] = app_id or None
        if instance is None or "api_key" in data:
            api_key = (data.get("api_key") or "").strip()
            if not api_key:
                return None, "API Key 不能为空"
            if len(api_key) > 100:
                return None, "API Key 不能超过 100 个字符"
            values["api_key"] = api_key
        if instance is None or "description" in data:
            values["description"] = (data.get("description") or "").strip() or None
        if "is_active" in data:
            values["is_active"] = bool(data.get("is_active"))

        name = values.get("name", instance.name if instance else "")
        duplicate = KnowledgeBase.objects.filter(name=name)
        if instance is not None:
            duplicate = duplicate.exclude(id=instance.id)
        if duplicate.exists():
            return None, "配置名称已存在"
        return values, None

    def get(self, request, kb_id=None):
        if kb_id is not None:
            config = self._get_config(kb_id)
            if config is None:
                return Response({
                    "code": 1,
                    "msg": "AI配置不存在",
                    "data": None
                }, status=status.HTTP_404_NOT_FOUND)
            return Response({
                "code": 0,
                "msg": "success",
                "data": {"config": KnowledgeBaseAdminSerializer(config).data}
            })

        page = int(request.GET.get("page", 1) or 1)
        page_size = int(request.GET.get("size", 10) or 10)
        keyword = (
            request.GET.get("keyword")
            or request.GET.get("keywords")
            or request.GET.get("key")
            or ""
        ).strip()
        active_filter = (request.GET.get("is_active") or "").strip()
        queryset = KnowledgeBase.objects.all().order_by("id")
        if keyword:
            queryset = queryset.filter(
                Q(name__icontains=keyword)
                | Q(description__icontains=keyword)
                | Q(ip__icontains=keyword)
            )
        if active_filter in ("0", "1"):
            queryset = queryset.filter(is_active=(active_filter == "1"))
        paginator = Paginator(queryset, page_size)
        current_page = paginator.get_page(page)
        data = KnowledgeBaseAdminSerializer(current_page.object_list, many=True).data
        return Response({
            "code": 200,
            "msg": "success",
            "data": {
                "configs": data,
                "total": paginator.count,
                "total_pages": paginator.num_pages,
                "current_page": page if paginator.num_pages == 0 else current_page.number,
                "page_size": page_size,
            }
        })

    def post(self, request):
        values, error = self._parse_payload(request.data or {})
        if error:
            return Response({
                "code": 1,
                "msg": error,
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)
        config = KnowledgeBase.objects.create(
            name=values["name"],
            description=values.get("description"),
            ip=values["ip"],
            api_key=values["api_key"],
            app_id=values.get("app_id"),
            is_active=values.get("is_active", True),
        )
        return Response({
            "code": 0,
            "msg": "AI配置创建成功",
            "data": {"config": KnowledgeBaseAdminSerializer(config).data}
        })

    def put(self, request, kb_id=None):
        config = self._get_config(kb_id)
        if config is None:
            return Response({
                "code": 1,
                "msg": "AI配置不存在",
                "data": None
            }, status=status.HTTP_404_NOT_FOUND)
        values, error = self._parse_payload(request.data or {}, instance=config)
        if error:
            return Response({
                "code": 1,
                "msg": error,
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)
        for field, value in values.items():
            setattr(config, field, value)
        config.save()
        return Response({
            "code": 0,
            "msg": "AI配置更新成功",
            "data": {"config": KnowledgeBaseAdminSerializer(config).data}
        })

    def patch(self, request, kb_id=None):
        config = self._get_config(kb_id)
        if config is None:
            return Response({
                "code": 1,
                "msg": "AI配置不存在",
                "data": None
            }, status=status.HTTP_404_NOT_FOUND)
        if "is_active" not in request.data:
            return Response({
                "code": 1,
                "msg": "缺少要更新的字段",
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)
        config.is_active = bool(request.data.get("is_active"))
        config.save(update_fields=["is_active"])
        return Response({
            "code": 0,
            "msg": "AI配置已启用" if config.is_active else "AI配置已禁用",
            "data": {
                "id": config.id,
                "is_active": config.is_active,
                "config": KnowledgeBaseAdminSerializer(config).data,
            }
        })

    def delete(self, request, kb_id=None):
        config = self._get_config(kb_id)
        if config is None:
            return Response({
                "code": 1,
                "msg": "AI配置不存在",
                "data": None
            }, status=status.HTTP_404_NOT_FOUND)
        config.delete()
        return Response({
            "code": 0,
            "msg": "AI配置已删除",
            "data": None
        })


"""
    后台比赛中心管理API
"""
class CompetitionAdminAPIView(APIView):
    """比赛列表、详情、新建、编辑、可见性切换与删除"""

    def _get_competition(self, competition_id):
        try:
            return Competition.objects.select_related("created_by").get(id=competition_id)
        except (Competition.DoesNotExist, ValueError, TypeError):
            return None

    def _parse_time(self, value, field_label):
        if value in (None, ""):
            return None, f"{field_label}不能为空"
        text = str(value).strip()
        if not text:
            return None, f"{field_label}不能为空"
        parsed = parse_datetime(text)
        if parsed is None:
            try:
                date_value = parse_date(text[:10])
            except Exception:
                date_value = None
            if date_value is not None:
                parsed = datetime(date_value.year, date_value.month, date_value.day)
        if parsed is None:
            return None, f"{field_label}格式不正确"
        if timezone.is_naive(parsed):
            parsed = timezone.make_aware(parsed, timezone.get_current_timezone())
        return parsed, None

    def _parse_payload(self, data, instance=None):
        """校验请求数据并返回 (字段字典, 错误信息)"""
        values = {}
        if instance is None or "title" in data:
            title = str(data.get("title") or "").strip()
            if not title:
                return None, "比赛标题不能为空"
            values["title"] = title
        if instance is None or "description" in data:
            values["description"] = data.get("description") or ""
        if instance is None or "rule_type" in data:
            raw_rule = data.get("rule_type")
            rule_type = str(raw_rule if raw_rule is not None else "0")
            if rule_type not in ("0", "1"):
                return None, "赛制类型不合法"
            values["rule_type"] = rule_type

        contest_type_present = "contest_type" in data or "ContestType" in data
        if instance is None or contest_type_present:
            raw_type = data.get("contest_type", data.get("ContestType", "0"))
            contest_type = str(raw_type if raw_type is not None else "0")
            if contest_type not in ("0", "1"):
                return None, "比赛类型不合法"
            values["ContestType"] = contest_type

        effective_contest_type = values.get(
            "ContestType", instance.ContestType if instance else "0"
        )
        if instance is None or "password" in data or contest_type_present:
            password = str(data.get("password") or "").strip()
            if effective_contest_type == "1" and not password:
                return None, "密码保护的比赛必须设置访问密码"
            values["password"] = password or None

        if instance is None or "visible" in data:
            values["visible"] = bool(data.get("visible", True))
        if instance is None or "is_promoted" in data:
            values["is_promoted"] = bool(data.get("is_promoted", False))

        if instance is None or "start_time" in data:
            start_time, error = self._parse_time(data.get("start_time"), "开始时间")
            if error:
                return None, error
            values["start_time"] = start_time
        if instance is None or "end_time" in data:
            end_time, error = self._parse_time(data.get("end_time"), "结束时间")
            if error:
                return None, error
            values["end_time"] = end_time

        start_time = values.get("start_time", instance.start_time if instance else None)
        end_time = values.get("end_time", instance.end_time if instance else None)
        if start_time and end_time and end_time <= start_time:
            return None, "结束时间必须晚于开始时间"

        if instance is None or "rank_display_mode" in data or "rank_freeze_time" in data:
            raw_mode = data.get("rank_display_mode")
            if raw_mode in (None, ""):
                raw_mode = instance.rank_display_mode if instance else "realtime"
            rank_mode = str(raw_mode)
            if rank_mode not in ("realtime", "freeze", "hidden"):
                return None, "排名展示方式不合法"
            values["rank_display_mode"] = rank_mode
            # 兼容旧字段：仅实时展示排名时标记为实时排名
            values["real_time_rank"] = rank_mode == "realtime"
            if rank_mode == "freeze":
                if "rank_freeze_time" in data:
                    raw_freeze = data.get("rank_freeze_time")
                else:
                    raw_freeze = instance.rank_freeze_time if instance else None
                freeze_time, error = self._parse_time(raw_freeze, "封榜时间")
                if error:
                    return None, "定时封榜必须设置封榜时间"
                if start_time and freeze_time < start_time:
                    return None, "封榜时间不能早于开始时间"
                if end_time and freeze_time > end_time:
                    return None, "封榜时间不能晚于结束时间"
                values["rank_freeze_time"] = freeze_time
            else:
                values["rank_freeze_time"] = None
        return values, None

    def get(self, request, competition_id=None):
        if competition_id is not None:
            competition = self._get_competition(competition_id)
            if competition is None:
                return Response({
                    "code": 1,
                    "msg": "比赛不存在",
                    "data": None
                }, status=status.HTTP_404_NOT_FOUND)
            return Response({
                "code": 0,
                "msg": "success",
                "data": {
                    "competition": CompetitionAdminDetailSerializer(competition).data
                }
            })

        page = int(request.GET.get("page", 1) or 1)
        page_size = int(request.GET.get("size", 10) or 10)
        keyword = (
            request.GET.get("keyword")
            or request.GET.get("keywords")
            or request.GET.get("key")
            or ""
        ).strip()
        rule_type = (request.GET.get("rule_type") or "").strip()
        status_filter = (request.GET.get("status") or "").strip()

        queryset = Competition.objects.select_related("created_by").order_by(
            "-start_time", "-id"
        )
        if keyword:
            query = Q(title__icontains=keyword)
            if keyword.isdigit():
                query |= Q(id=int(keyword))
            queryset = queryset.filter(query)
        if rule_type in ("0", "1"):
            queryset = queryset.filter(rule_type=rule_type)
        if status_filter:
            now = timezone.now()
            if status_filter == "upcoming":
                queryset = queryset.filter(start_time__gt=now)
            elif status_filter == "underway":
                queryset = queryset.filter(start_time__lte=now, end_time__gte=now)
            elif status_filter == "ended":
                queryset = queryset.filter(end_time__lt=now)

        paginator = Paginator(queryset, page_size)
        current_page = paginator.get_page(page)
        data = CompetitionAdminListSerializer(current_page.object_list, many=True).data
        return Response({
            "code": 200,
            "msg": "success",
            "data": {
                "competitions": data,
                "total": paginator.count,
                "total_pages": paginator.num_pages,
                "current_page": page if paginator.num_pages == 0 else current_page.number,
                "page_size": page_size,
            }
        })

    def post(self, request):
        values, error = self._parse_payload(request.data or {})
        if error:
            return Response({
                "code": 1,
                "msg": error,
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)
        competition = Competition.objects.create(created_by=request.user, **values)
        return Response({
            "code": 0,
            "msg": "比赛创建成功",
            "data": {
                "competition": CompetitionAdminDetailSerializer(competition).data
            }
        })

    def put(self, request, competition_id=None):
        competition = self._get_competition(competition_id)
        if competition is None:
            return Response({
                "code": 1,
                "msg": "比赛不存在",
                "data": None
            }, status=status.HTTP_404_NOT_FOUND)
        values, error = self._parse_payload(request.data or {}, instance=competition)
        if error:
            return Response({
                "code": 1,
                "msg": error,
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)
        for field, value in values.items():
            setattr(competition, field, value)
        competition.save()
        return Response({
            "code": 0,
            "msg": "比赛更新成功",
            "data": {
                "competition": CompetitionAdminDetailSerializer(competition).data
            }
        })

    def patch(self, request, competition_id=None):
        competition = self._get_competition(competition_id)
        if competition is None:
            return Response({
                "code": 1,
                "msg": "比赛不存在",
                "data": None
            }, status=status.HTTP_404_NOT_FOUND)
        update_fields = []
        if "visible" in request.data:
            competition.visible = bool(request.data.get("visible"))
            update_fields.append("visible")
        if "is_promoted" in request.data:
            competition.is_promoted = bool(request.data.get("is_promoted"))
            update_fields.append("is_promoted")
        if not update_fields:
            return Response({
                "code": 1,
                "msg": "缺少要更新的字段",
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)
        competition.save(update_fields=update_fields + ["last_update_time"])
        return Response({
            "code": 0,
            "msg": "状态已更新",
            "data": {
                "id": competition.id,
                "visible": competition.visible,
                "is_promoted": competition.is_promoted
            }
        })

    def delete(self, request, competition_id=None):
        competition = self._get_competition(competition_id)
        if competition is None:
            return Response({
                "code": 1,
                "msg": "比赛不存在",
                "data": None
            }, status=status.HTTP_404_NOT_FOUND)
        try:
            with transaction.atomic():
                competition.delete()
        except ProtectedError:
            return Response({
                "code": 1,
                "msg": "该比赛存在提交记录，无法删除",
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)
        return Response({
            "code": 0,
            "msg": "比赛已删除",
            "data": None
        })


class CompetitionAdminDataAPIView(APIView):
    """后台比赛数据：比赛结束后查看统计结果与完整排名"""

    def get(self, request, competition_id):
        competition = Competition.objects.filter(id=competition_id).first()
        if competition is None:
            return Response({
                "code": 1,
                "msg": "比赛不存在",
                "data": None
            }, status=status.HTTP_404_NOT_FOUND)
        if timezone.now() <= competition.end_time:
            return Response({
                "code": 1,
                "msg": "比赛尚未结束，暂无比赛数据",
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)

        from competition.views import collect_competition_rankings
        problems_info, rows, is_acm, problem_stats = collect_competition_rankings(
            competition, apply_freeze=False
        )

        problems = []
        total_submissions = 0
        total_accepted = 0
        for problem in problems_info:
            stats = problem_stats.get(
                problem["id"], {"submission_count": 0, "accepted_count": 0}
            )
            submission_count = stats["submission_count"]
            accepted_count = stats["accepted_count"]
            total_submissions += submission_count
            total_accepted += accepted_count
            problems.append({
                **problem,
                "submission_count": submission_count,
                "accepted_count": accepted_count,
                "ac_rate": round(
                    accepted_count / submission_count * 100, 2
                ) if submission_count else 0.0,
            })

        rankings = [
            {key: value for key, value in row.items() if key != "last_accepted"}
            for row in rows
        ]

        return Response({
            "code": 0,
            "msg": "success",
            "data": {
                "competition": {
                    "id": competition.id,
                    "title": competition.title,
                    "rule_type": competition.rule_type,
                    "rule_text": "ACM" if str(competition.rule_type) == "0" else "OI",
                    "start_time": competition.start_time,
                    "end_time": competition.end_time,
                    "rank_display_mode": competition.rank_display_mode,
                    "rank_freeze_time": competition.rank_freeze_time,
                },
                "overview": {
                    "participant_count": len(rows),
                    "submission_count": total_submissions,
                    "accepted_count": total_accepted,
                    "problem_count": len(problems_info),
                    "ac_rate": round(
                        total_accepted / total_submissions * 100, 2
                    ) if total_submissions else 0.0,
                },
                "problems": problems,
                "rankings": rankings,
            }
        })


class CompetitionProblemAdminAPIView(APIView):
    """后台比赛题目管理：列表、添加、编辑别名与分值、移除"""

    def _get_competition(self, competition_id):
        return Competition.objects.filter(id=competition_id).first()

    def get(self, request, competition_id):
        competition = self._get_competition(competition_id)
        if competition is None:
            return Response({
                "code": 1,
                "msg": "比赛不存在",
                "data": None
            }, status=status.HTTP_404_NOT_FOUND)
        # available=1 返回可添加到本场比赛的题目候选，避免依赖题目模块权限
        if request.GET.get("available") in ("1", "true"):
            keyword = (
                request.GET.get("keyword")
                or request.GET.get("keywords")
                or ""
            ).strip()
            existing_ids = CompetitionProblem.objects.filter(
                competition=competition
            ).values_list("problem_id", flat=True)
            candidates = Problem.objects.exclude(id__in=existing_ids).order_by("_id")
            if keyword:
                query = Q(title__icontains=keyword)
                if keyword.isdigit():
                    query |= Q(_id=int(keyword)) | Q(id=int(keyword))
                candidates = candidates.filter(query)
            data = [
                {
                    "id": problem.id,
                    "_id": problem._id,
                    "title": problem.title,
                }
                for problem in candidates[:50]
            ]
            return Response({
                "code": 0,
                "msg": "success",
                "data": {
                    "problems": data,
                    "total": len(data),
                }
            })
        queryset = CompetitionProblem.objects.select_related("problem").filter(
            competition=competition
        ).order_by("id")
        data = CompetitionProblemAdminSerializer(queryset, many=True).data
        return Response({
            "code": 0,
            "msg": "success",
            "data": {
                "problems": data,
                "total": len(data),
                "rule_type": competition.rule_type,
                "rule_text": "ACM" if str(competition.rule_type) == "0" else "OI",
            }
        })

    def post(self, request, competition_id):
        competition = self._get_competition(competition_id)
        if competition is None:
            return Response({
                "code": 1,
                "msg": "比赛不存在",
                "data": None
            }, status=status.HTTP_404_NOT_FOUND)
        problem_id = request.data.get("problem_id")
        if not problem_id:
            return Response({
                "code": 1,
                "msg": "请选择要添加的题目",
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)
        problem = Problem.objects.filter(id=problem_id).first()
        if problem is None:
            return Response({
                "code": 1,
                "msg": "题目不存在",
                "data": None
            }, status=status.HTTP_404_NOT_FOUND)
        if CompetitionProblem.objects.filter(
            competition=competition, problem=problem
        ).exists():
            return Response({
                "code": 1,
                "msg": "该题目已在比赛中",
                "data": None
            }, status=status.HTTP_400_BAD_REQUEST)
        is_oi = str(competition.rule_type) == "1"
        score = 0
        # OI 赛制必须设置题目分数，ACM 赛制不需要分数
        if is_oi:
            raw_score = request.data.get("score")
            if raw_score in (None, ""):
                return Response({
                    "code": 1,
                    "msg": "OI赛制需要设置题目分数",
                    "data": None
                }, status=status.HTTP_400_BAD_REQUEST)
            try:
                score = int(raw_score)
            except (TypeError, ValueError):
                return Response({
                    "code": 1,
                    "msg": "分数必须为整数",
                    "data": None
                }, status=status.HTTP_400_BAD_REQUEST)
            if score <= 0:
                return Response({
                    "code": 1,
                    "msg": "题目分数必须大于0",
                    "data": None
                }, status=status.HTTP_400_BAD_REQUEST)
        alias = str(request.data.get("alias") or "").strip() or problem.title
        competition_problem = CompetitionProblem.objects.create(
            competition=competition,
            problem=problem,
            alias=alias,
            score=score,
        )
        return Response({
            "code": 0,
            "msg": "题目已添加到比赛",
            "data": {
                "problem": CompetitionProblemAdminSerializer(competition_problem).data
            }
        })

    def put(self, request, competition_id, cp_id):
        competition_problem = CompetitionProblem.objects.select_related(
            "problem", "competition"
        ).filter(id=cp_id, competition_id=competition_id).first()
        if competition_problem is None:
            return Response({
                "code": 1,
                "msg": "比赛题目不存在",
                "data": None
            }, status=status.HTTP_404_NOT_FOUND)
        if "alias" in request.data:
            alias = str(request.data.get("alias") or "").strip()
            competition_problem.alias = alias or competition_problem.problem.title
        is_oi = str(competition_problem.competition.rule_type) == "1"
        # OI 赛制可设置题目分数，ACM 赛制忽略分数
        if is_oi:
            raw_score = request.data.get("score", competition_problem.score)
            if raw_score in (None, ""):
                return Response({
                    "code": 1,
                    "msg": "OI赛制需要设置题目分数",
                    "data": None
                }, status=status.HTTP_400_BAD_REQUEST)
            try:
                score = int(raw_score)
            except (TypeError, ValueError):
                return Response({
                    "code": 1,
                    "msg": "分数必须为整数",
                    "data": None
                }, status=status.HTTP_400_BAD_REQUEST)
            if score <= 0:
                return Response({
                    "code": 1,
                    "msg": "题目分数必须大于0",
                    "data": None
                }, status=status.HTTP_400_BAD_REQUEST)
            competition_problem.score = score
        competition_problem.save(update_fields=["alias", "score"])
        return Response({
            "code": 0,
            "msg": "比赛题目已更新",
            "data": {
                "problem": CompetitionProblemAdminSerializer(competition_problem).data
            }
        })

    def delete(self, request, competition_id, cp_id):
        competition_problem = CompetitionProblem.objects.filter(
            id=cp_id, competition_id=competition_id
        ).first()
        if competition_problem is None:
            return Response({
                "code": 1,
                "msg": "比赛题目不存在",
                "data": None
            }, status=status.HTTP_404_NOT_FOUND)
        competition_problem.delete()
        return Response({
            "code": 0,
            "msg": "题目已从比赛中移除",
            "data": None
        })


class CompetitionAnnouncementAdminAPIView(APIView):
    """后台比赛公告管理：列表、关联已有公告、新建并关联、移除关联"""

    def _get_competition(self, competition_id):
        return Competition.objects.filter(id=competition_id).first()

    def get(self, request, competition_id):
        competition = self._get_competition(competition_id)
        if competition is None:
            return Response({
                "code": 1,
                "msg": "比赛不存在",
                "data": None
            }, status=status.HTTP_404_NOT_FOUND)
        announcements = competition.announcements.select_related(
            "created_by"
        ).order_by("-create_time")
        data = CompetitionAnnouncementAdminSerializer(announcements, many=True).data
        return Response({
            "code": 0,
            "msg": "success",
            "data": {
                "announcements": data,
                "total": len(data),
            }
        })

    def post(self, request, competition_id):
        competition = self._get_competition(competition_id)
        if competition is None:
            return Response({
                "code": 1,
                "msg": "比赛不存在",
                "data": None
            }, status=status.HTTP_404_NOT_FOUND)
        announcement_id = request.data.get("announcement_id")
        if announcement_id:
            announcement = Announcement.objects.filter(id=announcement_id).first()
            if announcement is None:
                return Response({
                    "code": 1,
                    "msg": "公告不存在",
                    "data": None
                }, status=status.HTTP_404_NOT_FOUND)
            if competition.announcements.filter(id=announcement.id).exists():
                return Response({
                    "code": 1,
                    "msg": "该公告已关联到本场比赛",
                    "data": None
                }, status=status.HTTP_400_BAD_REQUEST)
            competition.announcements.add(announcement)
            return Response({
                "code": 0,
                "msg": "公告已关联",
                "data": {
                    "announcement": CompetitionAnnouncementAdminSerializer(announcement).data
                }
            })

        title = str(request.data.get("title") or "").strip()
        content = request.data.get("content") or ""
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
            visible=True,
            created_by=request.user,
        )
        competition.announcements.add(announcement)
        return Response({
            "code": 0,
            "msg": "公告已创建并关联",
            "data": {
                "announcement": CompetitionAnnouncementAdminSerializer(announcement).data
            }
        })

    def delete(self, request, competition_id, announcement_id):
        competition = self._get_competition(competition_id)
        if competition is None:
            return Response({
                "code": 1,
                "msg": "比赛不存在",
                "data": None
            }, status=status.HTTP_404_NOT_FOUND)
        announcement = competition.announcements.filter(id=announcement_id).first()
        if announcement is None:
            return Response({
                "code": 1,
                "msg": "该公告未关联到本场比赛",
                "data": None
            }, status=status.HTTP_404_NOT_FOUND)
        competition.announcements.remove(announcement)
        return Response({
            "code": 0,
            "msg": "公告已从比赛中移除",
            "data": None
        })
