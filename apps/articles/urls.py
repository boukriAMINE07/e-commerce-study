from django.urls import path
from . import views

app_name = 'articles'

urlpatterns = [
    path('', views.ArticleListView.as_view(), name='list'),
    path('search/', views.ArticleSearchView.as_view(), name='search'),
    path('create/', views.ArticleCreateView.as_view(), name='create'),
    path('tag/<slug:slug>/', views.ArticlesByTagView.as_view(), name='by_tag'),
    path('<slug:slug>/', views.ArticleDetailView.as_view(), name='detail'),
    path('<slug:slug>/edit/', views.ArticleEditView.as_view(), name='edit'),
    path('<slug:slug>/delete/', views.ArticleDeleteView.as_view(), name='delete'),
    path('<slug:slug>/like/', views.toggle_like, name='like'),
    path('<slug:slug>/bookmark/', views.toggle_bookmark, name='bookmark'),
]
