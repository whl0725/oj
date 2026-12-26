#from backend.urls import urlpatterns
from django.urls import path

from management.views import (AnnouncementAdminViewAPI)

urlpatterns = [
    path('announcement/', AnnouncementAdminViewAPI.as_view()),
]