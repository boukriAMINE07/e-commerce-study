from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from django.views import View
from django.views.generic import ListView
from django.utils.decorators import method_decorator
from django.conf import settings
from .models import Category
from .forms import CategoryForm
from apps.articles.models import Article


class CategoryListView(ListView):
    model = Category
    template_name = 'categories/list.html'
    context_object_name = 'categories'
    queryset = Category.objects.all()


class CategoryDetailView(ListView):
    template_name = 'categories/detail.html'
    context_object_name = 'articles'
    paginate_by = getattr(settings, 'ARTICLES_PER_PAGE', 6)

    def get_queryset(self):
        self.category = get_object_or_404(Category, slug=self.kwargs['slug'])
        return (
            Article.objects
            .filter(category=self.category, status='published')
            .select_related('author', 'author__profile')
            .prefetch_related('tags')
        )

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['category'] = self.category
        return ctx


@method_decorator(staff_member_required, name='dispatch')
class CategoryCreateView(View):
    template_name = 'categories/form.html'

    def get(self, request):
        return render(request, self.template_name, {'form': CategoryForm(), 'action': 'Create'})

    def post(self, request):
        form = CategoryForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Category created.')
            return redirect('categories:list')
        return render(request, self.template_name, {'form': form, 'action': 'Create'})


@method_decorator(staff_member_required, name='dispatch')
class CategoryEditView(View):
    template_name = 'categories/form.html'

    def get(self, request, slug):
        category = get_object_or_404(Category, slug=slug)
        return render(request, self.template_name, {'form': CategoryForm(instance=category), 'action': 'Edit', 'category': category})

    def post(self, request, slug):
        category = get_object_or_404(Category, slug=slug)
        form = CategoryForm(request.POST, request.FILES, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, 'Category updated.')
            return redirect('categories:detail', slug=category.slug)
        return render(request, self.template_name, {'form': form, 'action': 'Edit', 'category': category})


@method_decorator(staff_member_required, name='dispatch')
class CategoryDeleteView(View):
    def post(self, request, slug):
        category = get_object_or_404(Category, slug=slug)
        category.delete()
        messages.success(request, 'Category deleted.')
        return redirect('categories:list')
