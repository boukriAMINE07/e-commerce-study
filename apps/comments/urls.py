from django.urls import path
from . import views

app_name = 'comments'

urlpatterns = [
    path('add/<slug:slug>/', views.AddCommentView.as_view(), name='add'),
    path('reply/<int:comment_id>/', views.AddReplyView.as_view(), name='reply'),
    path('delete/<int:pk>/', views.DeleteCommentView.as_view(), name='delete'),
    path('approve/<int:pk>/', views.ToggleApproveCommentView.as_view(), name='approve'),
]
