from django.urls import path

from .views import NoteListCreateAPI

urlpatterns = [
    path('messages/', NoteListCreateAPI.as_view(), name='note-messages'),
]