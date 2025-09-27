"""
URL configuration for AI services.
"""
from django.urls import path
from . import views

app_name = 'ai'

urlpatterns = [
    path('moderate/', views.ContentModerationView.as_view(), name='moderate'),
    path('caption/', views.AutoCaptionView.as_view(), name='caption'),
    path('analyze/', views.ContentAnalysisView.as_view(), name='analyze'),
    path('usage-stats/', views.ai_usage_stats, name='usage-stats'),
    path('moderation-status/<str:content_type>/<int:content_id>/', 
         views.ModerationStatusView.as_view(), name='moderation-status'),
    path('caption-status/<int:video_id>/', 
         views.CaptionStatusView.as_view(), name='caption-status'),
    path('moderation-queue/', views.moderation_queue, name='moderation-queue'),
    path('review-moderation/<int:moderation_id>/', 
         views.review_moderation, name='review-moderation'),
]
