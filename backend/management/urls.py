#from backend.urls import urlpatterns
from django.urls import path

from note.views import NoteAdminAPIView
from management.self_learning import (
    SelfLearningOverviewAPIView,
    SelfLearningExtraAPIView,
    SelfLearningTrainAPIView,
    SelfLearningStatusAPIView,
)
from management.views import (AnnouncementAdminViewAPI, AdminListAPIView,
                              AdminPermissionAPIView,ProblemTestAPIView,
                              ProBlemsTagsAPIView, ProBlems,
                              UserAdminListAPIView, UserAdminDetailAPIView,
                              UserAdminStatusAPIView, UserAdminResetPasswordAPIView,
                              UserAdminAssignAdminAPIView, JudgerAdminAPIView,
                              AIConfigAdminAPIView, CompetitionAdminAPIView,
                              CompetitionAdminDataAPIView,
                              CompetitionProblemAdminAPIView,
                              CompetitionAnnouncementAdminAPIView)

urlpatterns = [
    path('announcement/', AnnouncementAdminViewAPI.as_view()),
    path('announcement/visible/', AnnouncementAdminViewAPI.as_view()),
    path('admin/list/', AdminListAPIView.as_view()),
    path('admin/permissions/<int:user_id>/', AdminPermissionAPIView.as_view()),
    path('competition/', CompetitionAdminAPIView.as_view()),
    path('competition/<int:competition_id>/', CompetitionAdminAPIView.as_view()),
    path('competition/<int:competition_id>/data/', CompetitionAdminDataAPIView.as_view()),
    path('competition/<int:competition_id>/problems/', CompetitionProblemAdminAPIView.as_view()),
    path('competition/<int:competition_id>/problems/<int:cp_id>/', CompetitionProblemAdminAPIView.as_view()),
    path('competition/<int:competition_id>/announcements/', CompetitionAnnouncementAdminAPIView.as_view()),
    path('competition/<int:competition_id>/announcements/<int:announcement_id>/', CompetitionAnnouncementAdminAPIView.as_view()),
    path('problem/', ProBlems.as_view()),
    path('problem/<int:problem_id>/', ProBlems.as_view()),
    path('problemtest/',ProblemTestAPIView.as_view()),
    path('tags/',ProBlemsTagsAPIView.as_view()),
    path('user/',UserAdminListAPIView.as_view()),
    path('user/<int:user_id>/', UserAdminDetailAPIView.as_view()),
    path('user/<int:user_id>/status/', UserAdminStatusAPIView.as_view()),
    path('user/<int:user_id>/reset_password/', UserAdminResetPasswordAPIView.as_view()),
    path('user/<int:user_id>/assign_admin/', UserAdminAssignAdminAPIView.as_view()),
    path('judger/', JudgerAdminAPIView.as_view()),
    path('judger/<int:server_id>/', JudgerAdminAPIView.as_view()),
    path('ai/', AIConfigAdminAPIView.as_view()),
    path('ai/<int:kb_id>/', AIConfigAdminAPIView.as_view()),
    path('message/', NoteAdminAPIView.as_view()),
    path('message/<int:note_id>/', NoteAdminAPIView.as_view()),
    path('self-learning/', SelfLearningOverviewAPIView.as_view()),
    path('self-learning/extra/', SelfLearningExtraAPIView.as_view()),
    path('self-learning/train/', SelfLearningTrainAPIView.as_view()),
    path('self-learning/status/', SelfLearningStatusAPIView.as_view()),
]