#from backend.urls import urlpatterns
from django.urls import path

from management.views import (AnnouncementAdminViewAPI, AdminListAPIView,
                              AdminPermissionAPIView,ProblemTestAPIView,
                              ProBlemsTagsAPIView, ProBlems,
                              UserAdminListAPIView, UserAdminDetailAPIView,
                              UserAdminStatusAPIView, UserAdminResetPasswordAPIView,
                              UserAdminAssignAdminAPIView)

urlpatterns = [
    path('announcement/', AnnouncementAdminViewAPI.as_view()),
    path('announcement/visible/', AnnouncementAdminViewAPI.as_view()),
    path('admin/list/', AdminListAPIView.as_view()),
    path('admin/permissions/<int:user_id>/', AdminPermissionAPIView.as_view()),
    path('problem/', ProBlems.as_view()),
    path('problem/<int:problem_id>/', ProBlems.as_view()),
    path('problemtest/',ProblemTestAPIView.as_view()),
    path('tags/',ProBlemsTagsAPIView.as_view()),
    path('user/',UserAdminListAPIView.as_view()),
    path('user/<int:user_id>/', UserAdminDetailAPIView.as_view()),
    path('user/<int:user_id>/status/', UserAdminStatusAPIView.as_view()),
    path('user/<int:user_id>/reset_password/', UserAdminResetPasswordAPIView.as_view()),
    path('user/<int:user_id>/assign_admin/', UserAdminAssignAdminAPIView.as_view()),
]