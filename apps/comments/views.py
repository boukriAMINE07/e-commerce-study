from django.shortcuts import redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views import View
from django.utils.decorators import method_decorator
from .models import Comment
from .forms import CommentForm, ReplyForm
from apps.articles.models import Article


@method_decorator(login_required, name='dispatch')
class AddCommentView(View):
    def post(self, request, slug):
        article = get_object_or_404(Article, slug=slug, status='published')
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.article = article
            comment.author = request.user
            comment.save()
            messages.success(request, 'Comment added!')
        else:
            messages.error(request, 'Invalid comment.')
        return redirect(article.get_absolute_url() + '#comments')


@method_decorator(login_required, name='dispatch')
class AddReplyView(View):
    def post(self, request, comment_id):
        parent_comment = get_object_or_404(Comment, pk=comment_id, is_approved=True)
        article = parent_comment.article
        form = ReplyForm(request.POST)
        if form.is_valid():
            reply = form.save(commit=False)
            reply.article = article
            reply.author = request.user
            reply.parent = parent_comment
            reply.save()
            messages.success(request, 'Reply added!')
        else:
            messages.error(request, 'Invalid reply.')
        return redirect(article.get_absolute_url() + '#comments')


@method_decorator(login_required, name='dispatch')
class DeleteCommentView(View):
    def post(self, request, pk):
        comment = get_object_or_404(Comment, pk=pk)
        article = comment.article
        is_author_or_article_owner = (
            comment.author == request.user or
            article.author == request.user or
            request.user.is_staff
        )
        if is_author_or_article_owner:
            comment.delete()
            messages.success(request, 'Comment deleted.')
        else:
            messages.error(request, 'Permission denied.')
        return redirect(article.get_absolute_url() + '#comments')


@method_decorator(login_required, name='dispatch')
class ToggleApproveCommentView(View):
    def post(self, request, pk):
        comment = get_object_or_404(Comment, pk=pk)
        if comment.article.author != request.user and not request.user.is_staff:
            messages.error(request, 'Permission denied.')
            return redirect(comment.article.get_absolute_url())
        comment.is_approved = not comment.is_approved
        comment.save()
        status = 'approved' if comment.is_approved else 'hidden'
        messages.success(request, f'Comment {status}.')
        return redirect(comment.article.get_absolute_url() + '#comments')
