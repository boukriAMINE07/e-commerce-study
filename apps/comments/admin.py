from django.contrib import admin
from .models import Comment


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('author', 'article', 'is_approved', 'created_at', 'parent')
    list_filter = ('is_approved', 'created_at')
    search_fields = ('author__username', 'content', 'article__title')
    list_editable = ('is_approved',)
    raw_id_fields = ('author', 'article', 'parent')
    list_per_page = 30
