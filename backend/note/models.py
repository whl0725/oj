from django.db import models

from user.models import User


class Note(models.Model):
    """留言表：前台留言墙与后台留言管理共用的数据模型"""

    content = models.CharField(max_length=200, verbose_name="留言内容")
    author = models.ForeignKey(User, on_delete=models.PROTECT, related_name="notes")
    is_pinned = models.BooleanField(default=False, verbose_name="是否置顶")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="留言时间")

    class Meta:
        db_table = "note"
        ordering = ("-is_pinned", "-created_at", "-id")

    def __str__(self):
        return f"{self.author.username}: {self.content[:20]}"