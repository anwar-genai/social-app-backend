"""
URL configuration for the videos app.
"""
from django.urls import path
from . import views

app_name = 'videos'

urlpatterns = [
    path('', views.VideoListView.as_view(), name='list'),
    path('feed/', views.video_feed, name='feed'),
    path('trending/', views.trending_videos, name='trending'),
    path('stats/', views.user_video_stats, name='stats'),
    path('<int:pk>/', views.VideoDetailView.as_view(), name='detail'),
    path('<int:video_id>/like/', views.VideoLikeView.as_view(), name='like'),
    path('<int:video_id>/comments/', views.VideoCommentListView.as_view(), name='comments'),
    path('comments/<int:pk>/', views.VideoCommentDetailView.as_view(), name='comment-detail'),
]
