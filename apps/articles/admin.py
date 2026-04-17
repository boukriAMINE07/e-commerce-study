from django.contrib import admin
from .models import Article, ArticleLike, Bookmark


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'category', 'status', 'views_count', 'created_at')
    list_filter = ('status', 'category', 'created_at')
    search_fields = ('title', 'content', 'author__username')
    prepopulated_fields = {'slug': ('title',)}
    raw_id_fields = ('author',)
    date_hierarchy = 'created_at'
    list_editable = ('status',)
    list_per_page = 25

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('author', 'category')


@admin.register(ArticleLike)
class ArticleLikeAdmin(admin.ModelAdmin):
    list_display = ('user', 'article', 'created_at')
    raw_id_fields = ('user', 'article')


@admin.register(Bookmark)
class BookmarkAdmin(admin.ModelAdmin):
    list_display = ('user', 'article', 'created_at')
    raw_id_fields = ('user', 'article')
