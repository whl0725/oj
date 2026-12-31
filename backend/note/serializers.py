from rest_framework import serializers

from .models import Note


class NoteSerializer(serializers.ModelSerializer):
    author = serializers.CharField(source="author.username", read_only=True)
    author_id = serializers.IntegerField(source="author.id", read_only=True)
    date = serializers.DateTimeField(source="created_at", format="%Y-%m-%d", read_only=True)

    class Meta:
        model = Note
        fields = [
            "id",
            "content",
            "author",
            "author_id",
            "is_pinned",
            "created_at",
            "date",
        ]


class NoteAdminSerializer(serializers.ModelSerializer):
    author = serializers.CharField(source="author.username", read_only=True)
    author_id = serializers.IntegerField(source="author.id", read_only=True)

    class Meta:
        model = Note
        fields = [
            "id",
            "content",
            "author",
            "author_id",
            "is_pinned",
            "created_at",
        ]