from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.views import View
from django.utils.decorators import method_decorator
from .forms import RegistrationForm, LoginForm, UserUpdateForm, ProfileUpdateForm
from .models import UserProfile


class RegisterView(View):
    template_name = 'users/register.html'

    def get(self, request):
        if request.user.is_authenticated:
            return redirect('articles:list')
        return render(request, self.template_name, {'form': RegistrationForm()})

    def post(self, request):
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome, {user.username}! Your account has been created.')
            return redirect('articles:list')
        return render(request, self.template_name, {'form': form})


class LoginView(View):
    template_name = 'users/login.html'

    def get(self, request):
        if request.user.is_authenticated:
            return redirect('articles:list')
        return render(request, self.template_name, {'form': LoginForm()})

    def post(self, request):
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')
            next_url = request.GET.get('next', 'articles:list')
            return redirect(next_url)
        return render(request, self.template_name, {'form': form})


class LogoutView(View):
    def post(self, request):
        logout(request)
        messages.info(request, 'You have been logged out.')
        return redirect('articles:list')


class ProfileView(View):
    template_name = 'users/profile.html'

    def get(self, request, username):
        profile_user = get_object_or_404(User, username=username)
        articles = profile_user.articles.filter(status='published').select_related('category')
        bookmarks = []
        if request.user == profile_user:
            bookmarks = profile_user.bookmarks.select_related('article', 'article__category', 'article__author')
        return render(request, self.template_name, {
            'profile_user': profile_user,
            'articles': articles,
            'bookmarks': bookmarks,
        })


@method_decorator(login_required, name='dispatch')
class EditProfileView(View):
    template_name = 'users/edit_profile.html'

    def get(self, request):
        user_form = UserUpdateForm(instance=request.user)
        profile_form = ProfileUpdateForm(instance=request.user.profile)
        return render(request, self.template_name, {
            'user_form': user_form,
            'profile_form': profile_form,
        })

    def post(self, request):
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user.profile)
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Your profile has been updated!')
            return redirect('users:profile', username=request.user.username)
        return render(request, self.template_name, {
            'user_form': user_form,
            'profile_form': profile_form,
        })
