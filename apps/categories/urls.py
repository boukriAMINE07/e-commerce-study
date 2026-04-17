from django.urls import path
from . import views

app_name = 'categories'

urlpatterns = [
    path('', views.CategoryListView.as_view(), name='list'),
    path('create/', views.CategoryCreateView.as_view(), name='create'),
    path('<slug:slug>/', views.CategoryDetailView.as_view(), name='detail'),
    path('<slug:slug>/edit/', views.CategoryEditView.as_view(), name='edit'),
    path('<slug:slug>/delete/', views.CategoryDeleteView.as_view(), name='delete'),
]
