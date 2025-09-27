"""
Admin configuration for AI services.
"""
from django.contrib import admin
from .models import ContentModeration, AutoCaption, AIUsageLog


@admin.register(ContentModeration)
class ContentModerationAdmin(admin.ModelAdmin):
    """
    Admin interface for ContentModeration model.
    """
    list_display = (
        'id', 'content_type', 'content_id', 'author', 'status',
        'toxicity_score', 'inappropriate_content', 'hate_speech',
        'reviewed_by', 'created_at'
    )
    list_filter = ('status', 'content_type', 'inappropriate_content', 'hate_speech', 'violence', 'created_at')
    search_fields = ('author__username', 'author__email', 'review_notes')
    readonly_fields = ('created_at', 'updated_at', 'reviewed_at')
    
    fieldsets = (
        ('Content Information', {
            'fields': ('content_type', 'content_id', 'author')
        }),
        ('Moderation Results', {
            'fields': ('status', 'toxicity_score', 'spam_score', 'inappropriate_content', 'hate_speech', 'violence', 'adult_content')
        }),
        ('AI Analysis', {
            'fields': ('detected_language', 'sentiment_score', 'categories', 'keywords'),
            'classes': ('collapse',)
        }),
        ('Manual Review', {
            'fields': ('reviewed_by', 'review_notes', 'reviewed_at'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(AutoCaption)
class AutoCaptionAdmin(admin.ModelAdmin):
    """
    Admin interface for AutoCaption model.
    """
    list_display = ('id', 'video', 'status', 'language', 'confidence_score', 'created_at')
    list_filter = ('status', 'language', 'created_at')
    search_fields = ('video__title', 'video__author__username')
    readonly_fields = ('created_at', 'updated_at', 'processing_time')
    
    fieldsets = (
        ('Video Information', {
            'fields': ('video', 'language')
        }),
        ('Processing Status', {
            'fields': ('status', 'processing_time', 'error_message')
        }),
        ('Caption Data', {
            'fields': ('captions', 'full_transcript', 'confidence_score'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(AIUsageLog)
class AIUsageLogAdmin(admin.ModelAdmin):
    """
    Admin interface for AIUsageLog model.
    """
    list_display = ('id', 'user', 'service', 'content_type', 'content_id', 'success', 'tokens_used', 'cost', 'created_at')
    list_filter = ('service', 'content_type', 'success', 'created_at')
    search_fields = ('user__username', 'user__email', 'error_message')
    readonly_fields = ('created_at',)
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Request Information', {
            'fields': ('user', 'service', 'content_type', 'content_id')
        }),
        ('Usage Details', {
            'fields': ('tokens_used', 'processing_time', 'cost', 'request_size', 'response_size')
        }),
        ('Result', {
            'fields': ('success', 'error_message')
        }),
        ('Timestamp', {
            'fields': ('created_at',)
        }),
    )
