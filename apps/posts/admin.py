"""
Admin configuration for the posts app.
"""
from django.contrib import admin
from .models import Post, PostImage, PostLike, Comment, CommentLike


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    """
    Admin interface for Post model.
    """
    list_display = ('id', 'author', 'content_preview', 'visibility', 'likes_count', 'comments_count', 'created_at')
    list_filter = ('visibility', 'created_at', 'is_edited')
    search_fields = ('content', 'author__username', 'author__email')
    readonly_fields = ('likes_count', 'comments_count', 'shares_count', 'created_at', 'updated_at')
    date_hierarchy = 'created_at'
    
    def content_preview(self, obj):
        return obj.content[:100] + '...' if len(obj.content) > 100 else obj.content
    content_preview.short_description = 'Content Preview'


@admin.register(PostImage)
class PostImageAdmin(admin.ModelAdmin):
    """
    Admin interface for PostImage model.
    """
    list_display = ('id', 'post', 'image', 'caption', 'order', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('post__content', 'caption')


@admin.register(PostLike)
class PostLikeAdmin(admin.ModelAdmin):
    """
    Admin interface for PostLike model.
    """
    list_display = ('id', 'user', 'post', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__username', 'post__content')


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    """
    Admin interface for Comment model.
    """
    list_display = ('id', 'post', 'author', 'content_preview', 'parent', 'likes_count', 'created_at')
    list_filter = ('created_at', 'is_edited')
    search_fields = ('content', 'author__username', 'post__content')
    readonly_fields = ('likes_count', 'created_at', 'updated_at')
    
    def content_preview(self, obj):
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    content_preview.short_description = 'Content Preview'


@admin.register(CommentLike)
class CommentLikeAdmin(admin.ModelAdmin):
    """
    Admin interface for CommentLike model.
    """
    list_display = ('id', 'user', 'comment', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__username', 'comment__content')
