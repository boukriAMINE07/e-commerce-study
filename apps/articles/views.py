from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views import View
from django.views.generic import ListView, DetailView
from django.utils.decorators import method_decorator
from django.db.models import Q
from django.http import JsonResponse
from django.conf import settings
from django.core.paginator import Paginator
from .models import Article, ArticleLike, Bookmark
from .forms import ArticleForm, ArticleSearchForm
from apps.categories.models import Category
from apps.comments.forms import CommentForm, ReplyForm
from apps.comments.models import Comment


class ArticleListView(ListView):
    model = Article
    template_name = 'articles/list.html'
    context_object_name = 'articles'
    paginate_by = getattr(settings, 'ARTICLES_PER_PAGE', 6)

    def get_queryset(self):
        return (
            Article.objects
            .filter(status='published')
            .select_related('author', 'author__profile', 'category')
            .prefetch_related('tags')
        )

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['featured'] = self.get_queryset().order_by('-views_count').first()
        ctx['search_form'] = ArticleSearchForm()
        return ctx


class ArticleDetailView(View):
    template_name = 'articles/detail.html'

    def get(self, request, slug):
        article = get_object_or_404(
            Article.objects.select_related('author', 'author__profile', 'category')
            .prefetch_related('tags', 'comments__author', 'comments__author__profile', 'comments__replies'),
            slug=slug,
            status='published',
        )
        article.increment_views()

        comments = article.comments.filter(is_approved=True, parent=None).select_related(
            'author', 'author__profile'
        ).prefetch_related('replies__author', 'replies__author__profile')

        related = (
            Article.objects
            .filter(status='published', category=article.category)
            .exclude(pk=article.pk)
            .select_related('author', 'category')[:3]
        )

        return render(request, self.template_name, {
            'article': article,
            'comments': comments,
            'comment_form': CommentForm(),
            'reply_form': ReplyForm(),
            'related_articles': related,
            'is_liked': article.is_liked_by(request.user),
            'is_bookmarked': article.is_bookmarked_by(request.user),
        })


class ArticleSearchView(View):
    template_name = 'articles/search.html'

    def get(self, request):
        form = ArticleSearchForm(request.GET)
        articles = Article.objects.none()
        query = ''

        if form.is_valid():
            query = form.cleaned_data['q']
            if query:
                articles = (
                    Article.objects
                    .filter(
                        Q(title__icontains=query) |
                        Q(content__icontains=query) |
                        Q(excerpt__icontains=query) |
                        Q(tags__name__icontains=query),
                        status='published',
                    )
                    .distinct()
                    .select_related('author', 'category')
                )

        paginator = Paginator(articles, getattr(settings, 'ARTICLES_PER_PAGE', 6))
        page = paginator.get_page(request.GET.get('page'))

        return render(request, self.template_name, {
            'articles': page,
            'query': query,
            'form': form,
            'total': articles.count() if query else 0,
        })


class ArticlesByTagView(ListView):
    template_name = 'articles/by_tag.html'
    context_object_name = 'articles'
    paginate_by = getattr(settings, 'ARTICLES_PER_PAGE', 6)

    def get_queryset(self):
        self.tag_slug = self.kwargs['slug']
        return (
            Article.objects
            .filter(tags__slug=self.tag_slug, status='published')
            .select_related('author', 'category')
            .prefetch_related('tags')
        )

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['tag_slug'] = self.tag_slug
        return ctx


@method_decorator(login_required, name='dispatch')
class ArticleCreateView(View):
    template_name = 'articles/create.html'

    def get(self, request):
        return render(request, self.template_name, {'form': ArticleForm()})

    def post(self, request):
        form = ArticleForm(request.POST, request.FILES)
        if form.is_valid():
            article = form.save(commit=False)
            article.author = request.user
            article.save()
            form.save_m2m()
            messages.success(request, 'Article created successfully!')
            return redirect(article.get_absolute_url())
        return render(request, self.template_name, {'form': form})


@method_decorator(login_required, name='dispatch')
class ArticleEditView(View):
    template_name = 'articles/edit.html'

    def get_article(self, request, slug):
        article = get_object_or_404(Article, slug=slug)
        if article.author != request.user and not request.user.is_staff:
            messages.error(request, 'You do not have permission to edit this article.')
            return None, True
        return article, False

    def get(self, request, slug):
        article, redirect_needed = self.get_article(request, slug)
        if redirect_needed:
            return redirect(article.get_absolute_url() if article else 'articles:list')
        return render(request, self.template_name, {'form': ArticleForm(instance=article), 'article': article})

    def post(self, request, slug):
        article, redirect_needed = self.get_article(request, slug)
        if redirect_needed:
            return redirect('articles:list')
        form = ArticleForm(request.POST, request.FILES, instance=article)
        if form.is_valid():
            form.save()
            messages.success(request, 'Article updated successfully!')
            return redirect(article.get_absolute_url())
        return render(request, self.template_name, {'form': form, 'article': article})


@method_decorator(login_required, name='dispatch')
class ArticleDeleteView(View):
    def post(self, request, slug):
        article = get_object_or_404(Article, slug=slug)
        if article.author != request.user and not request.user.is_staff:
            messages.error(request, 'You cannot delete this article.')
            return redirect(article.get_absolute_url())
        article.delete()
        messages.success(request, 'Article deleted.')
        return redirect('articles:list')


@login_required
def toggle_like(request, slug):
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    article = get_object_or_404(Article, slug=slug, status='published')
    like, created = ArticleLike.objects.get_or_create(article=article, user=request.user)
    if not created:
        like.delete()
        liked = False
    else:
        liked = True
    return JsonResponse({'liked': liked, 'count': article.likes.count()})


@login_required
def toggle_bookmark(request, slug):
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    article = get_object_or_404(Article, slug=slug, status='published')
    bookmark, created = Bookmark.objects.get_or_create(article=article, user=request.user)
    if not created:
        bookmark.delete()
        bookmarked = False
    else:
        bookmarked = True
    return JsonResponse({'bookmarked': bookmarked})
