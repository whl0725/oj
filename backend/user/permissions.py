from rest_framework.permissions import BasePermission

from user.models import AdminModule, AdminPermission

# 后台模块清单（顺序即前端展示顺序）
MODULE_LABELS = [
    (AdminModule.ANNOUNCEMENT, "公告管理"),
    (AdminModule.COMPETITION, "比赛管理"),
    (AdminModule.PROBLEM, "题目管理"),
    (AdminModule.USER, "用户管理"),
    (AdminModule.JUDGER, "判题机"),
    (AdminModule.AI_CONFIG, "AI配置"),
    (AdminModule.MESSAGE, "留言模块"),
    (AdminModule.SELF_LEARNING, "自学习模块"),
]

MODULE_LIST = [module for module, _ in MODULE_LABELS]

# 管理端接口前缀
MANAGE_PREFIX = "/manage/"
# 仅超级管理员可访问的接口前缀（权限配置接口本身）
SUPER_ADMIN_ONLY_PREFIXES = ("/manage/admin/",)

# 路由前缀 -> 模块
ROUTE_MODULE_MAP = (
    ("/manage/announcement/", AdminModule.ANNOUNCEMENT),
    ("/manage/competition/", AdminModule.COMPETITION),
    ("/manage/problem/", AdminModule.PROBLEM),
    ("/manage/problemtest/", AdminModule.PROBLEM),
    ("/manage/tags/", AdminModule.PROBLEM),
    ("/manage/user/", AdminModule.USER),
    ("/manage/judger/", AdminModule.JUDGER),
    ("/manage/ai/", AdminModule.AI_CONFIG),
    ("/manage/message/", AdminModule.MESSAGE),
    ("/manage/self-learning/", AdminModule.SELF_LEARNING),
    # 兼容公告的旧接口路径
    ("/home/admin/announcement/", AdminModule.ANNOUNCEMENT),
)

# 请求方法 -> 操作
ACTION_BY_METHOD = {
    "GET": "view",
    "HEAD": "view",
    "POST": "edit",
    "PUT": "edit",
    "PATCH": "edit",
    "DELETE": "delete",
}


def resolve_module(path):
    for prefix, module in ROUTE_MODULE_MAP:
        if path.startswith(prefix):
            return module
    return None


def get_module_permissions(user):
    """返回 {module: {view, edit, delete}}，超管返回全部为 True"""
    if user.is_super_admin():
        return {
            module: {"view": True, "edit": True, "delete": True}
            for module in MODULE_LIST
        }
    permissions = {
        module: {"view": False, "edit": False, "delete": False}
        for module in MODULE_LIST
    }
    for item in AdminPermission.objects.filter(user=user):
        if item.module in permissions:
            permissions[item.module] = {
                "view": item.can_view,
                "edit": item.can_edit,
                "delete": item.can_delete,
            }
    return permissions


def has_module_permission(user, module, action):
    if user.is_super_admin():
        return True
    permission = AdminPermission.objects.filter(user=user, module=module).first()
    if not permission:
        return False
    return {
        "view": permission.can_view,
        "edit": permission.can_edit,
        "delete": permission.can_delete,
    }.get(action, False)


def check_request_permission(user, path, method):
    """管理端请求的统一权限判定"""
    if not path.startswith(MANAGE_PREFIX) and not path.startswith("/home/admin/"):
        return True
    if user is None or not user.is_authenticated:
        return False
    if not user.is_active or user.is_disabled:
        return False
    if user.is_super_admin():
        return True
    # 权限配置接口仅超级管理员可用
    if any(path.startswith(prefix) for prefix in SUPER_ADMIN_ONLY_PREFIXES):
        return False
    module = resolve_module(path)
    if not module:
        return False
    action = ACTION_BY_METHOD.get(method)
    if not action:
        return False
    return has_module_permission(user, module, action)


class AdminModulePermission(BasePermission):
    """全局 DRF 权限类：先由框架完成 token 认证，再按路径与请求方法校验模块权限"""

    message = "没有该操作的权限"

    def has_permission(self, request, view):
        return check_request_permission(request.user, request.path, request.method)
