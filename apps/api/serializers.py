from rest_framework import serializers
from django.contrib.auth.models import User
from apps.articles.models import Article, ArticleLike, Bookmark
from apps.categories.models import Category
from apps.comments.models import Comment
from taggit.serializers import TagListSerializerField, TaggitSerializer


class CategorySerializer(serializers.ModelSerializer):
    article_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Category
        fields = ('id', 'name', 'slug', 'description', 'article_count')


class AuthorSerializer(serializers.ModelSerializer):
    avatar = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ('id', 'username', 'first_name', 'last_name', 'avatar')

    def get_avatar(self, obj):
        request = self.context.get('request')
        if hasattr(obj, 'profile') and obj.profile.avatar:
            url = obj.profile.avatar.url
            return request.build_absolute_uri(url) if request else url
        return None


class CommentSerializer(serializers.ModelSerializer):
    author = AuthorSerializer(read_only=True)
    replies = serializers.SerializerMethodField()

    class Meta:
        model = Comment
        fields = ('id', 'author', 'content', 'created_at', 'replies')

    def get_replies(self, obj):
        return CommentSerializer(obj.approved_replies, many=True, context=self.context).data


class ArticleListSerializer(TaggitSerializer, serializers.ModelSerializer):
    author = AuthorSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    tags = TagListSerializerField()
    total_likes = serializers.IntegerField(read_only=True)
    total_comments = serializers.IntegerField(read_only=True)

    class Meta:
        model = Article
        fields = (
            'id', 'title', 'slug', 'author', 'category', 'cover_image',
            'excerpt', 'tags', 'status', 'views_count', 'total_likes',
            'total_comments', 'reading_time', 'published_at',
        )


class ArticleDetailSerializer(TaggitSerializer, serializers.ModelSerializer):
    author = AuthorSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    tags = TagListSerializerField()
    comments = serializers.SerializerMethodField()
    total_likes = serializers.IntegerField(read_only=True)
    total_comments = serializers.IntegerField(read_only=True)

    class Meta:
        model = Article
        fields = (
            'id', 'title', 'slug', 'author', 'category', 'cover_image',
            'excerpt', 'content', 'tags', 'status', 'views_count',
            'total_likes', 'total_comments', 'reading_time',
            'created_at', 'updated_at', 'published_at', 'comments',
        )

    def get_comments(self, obj):
        top_level = obj.comments.filter(is_approved=True, parent=None).select_related('author')
        return CommentSerializer(top_level, many=True, context=self.context).data


class ArticleWriteSerializer(TaggitSerializer, serializers.ModelSerializer):
    tags = TagListSerializerField()

    class Meta:
        model = Article
        fields = ('title', 'category', 'cover_image', 'excerpt', 'content', 'tags', 'status')

    def create(self, validated_data):
        validated_data['author'] = self.context['request'].user
        return super().create(validated_data)
