"""
URL configuration for the posts app.
"""
from django.urls import path
from . import views

app_name = 'posts'

urlpatterns = [
    path('', views.PostListView.as_view(), name='list'),
    path('feed/', views.feed, name='feed'),
    path('<int:pk>/', views.PostDetailView.as_view(), name='detail'),
    path('<int:post_id>/like/', views.PostLikeView.as_view(), name='like'),
    path('<int:post_id>/comments/', views.CommentListView.as_view(), name='comments'),
    path('comments/<int:pk>/', views.CommentDetailView.as_view(), name='comment-detail'),
    path('comments/<int:comment_id>/like/', views.CommentLikeView.as_view(), name='comment-like'),
]
