"""
Admin configuration for the videos app.
"""
from django.contrib import admin
from .models import Video, VideoLike, VideoComment, VideoView


@admin.register(Video)
class VideoAdmin(admin.ModelAdmin):
    """
    Admin interface for Video model.
    """
    list_display = (
        'id', 'title', 'author', 'status', 'processed', 'visibility',
        'views_count', 'likes_count', 'duration', 'file_size', 'created_at'
    )
    list_filter = ('status', 'visibility', 'processed', 'created_at')
    search_fields = ('title', 'description', 'author__username', 'author__email')
    readonly_fields = (
        'duration', 'file_size', 'resolution_width', 'resolution_height',
        'fps', 'bitrate', 'views_count', 'likes_count', 'comments_count',
        'shares_count', 'processing_started_at', 'processing_completed_at',
        'processing_error', 'created_at', 'updated_at'
    )
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'description', 'author', 'visibility')
        }),
        ('Media Files', {
            'fields': ('video_file', 'thumbnail')
        }),
        ('Video Metadata', {
            'fields': ('duration', 'file_size', 'resolution_width', 'resolution_height', 'fps', 'bitrate'),
            'classes': ('collapse',)
        }),
        ('Processing Status', {
            'fields': ('status', 'processed', 'processing_started_at', 'processing_completed_at', 'processing_error'),
            'classes': ('collapse',)
        }),
        ('Engagement', {
            'fields': ('views_count', 'likes_count', 'comments_count', 'shares_count'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(VideoLike)
class VideoLikeAdmin(admin.ModelAdmin):
    """
    Admin interface for VideoLike model.
    """
    list_display = ('id', 'user', 'video', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__username', 'video__title')


@admin.register(VideoComment)
class VideoCommentAdmin(admin.ModelAdmin):
    """
    Admin interface for VideoComment model.
    """
    list_display = ('id', 'video', 'author', 'content_preview', 'timestamp', 'parent', 'likes_count', 'created_at')
    list_filter = ('created_at', 'is_edited')
    search_fields = ('content', 'author__username', 'video__title')
    readonly_fields = ('likes_count', 'created_at', 'updated_at')
    
    def content_preview(self, obj):
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    content_preview.short_description = 'Content Preview'


@admin.register(VideoView)
class VideoViewAdmin(admin.ModelAdmin):
    """
    Admin interface for VideoView model.
    """
    list_display = ('id', 'video', 'user', 'ip_address', 'watch_time', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('video__title', 'user__username', 'ip_address')
    readonly_fields = ('created_at',)
