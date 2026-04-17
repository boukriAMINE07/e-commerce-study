from rest_framework import viewsets, permissions, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from apps.articles.models import Article, ArticleLike, Bookmark
from apps.categories.models import Category
from apps.comments.models import Comment
from .serializers import (
    ArticleListSerializer, ArticleDetailSerializer, ArticleWriteSerializer,
    CategorySerializer, CommentSerializer,
)
from apps.comments.forms import CommentForm


class IsAuthorOrReadOnly(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        author = getattr(obj, 'author', None)
        return author == request.user or request.user.is_staff


class ArticleViewSet(viewsets.ModelViewSet):
    queryset = (
        Article.objects
        .filter(status='published')
        .select_related('author', 'author__profile', 'category')
        .prefetch_related('tags')
    )
    permission_classes = [IsAuthorOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category__slug', 'status']
    search_fields = ['title', 'content', 'tags__name']
    ordering_fields = ['published_at', 'views_count', 'created_at']
    lookup_field = 'slug'

    def get_serializer_class(self):
        if self.action == 'list':
            return ArticleListSerializer
        if self.action in ('create', 'update', 'partial_update'):
            return ArticleWriteSerializer
        return ArticleDetailSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.is_authenticated:
            return Article.objects.select_related('author', 'author__profile', 'category').prefetch_related('tags')
        return qs

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def like(self, request, slug=None):
        article = self.get_object()
        like, created = ArticleLike.objects.get_or_create(article=article, user=request.user)
        if not created:
            like.delete()
            return Response({'liked': False, 'count': article.likes.count()})
        return Response({'liked': True, 'count': article.likes.count()})

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def bookmark(self, request, slug=None):
        article = self.get_object()
        bookmark, created = Bookmark.objects.get_or_create(article=article, user=request.user)
        if not created:
            bookmark.delete()
            return Response({'bookmarked': False})
        return Response({'bookmarked': True})


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    lookup_field = 'slug'
    permission_classes = [permissions.AllowAny]
