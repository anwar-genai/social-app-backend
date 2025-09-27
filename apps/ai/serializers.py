"""
Serializers for AI services.
"""
from rest_framework import serializers
from .models import ContentModeration, AutoCaption, AIUsageLog


class ContentModerationSerializer(serializers.ModelSerializer):
    """
    Serializer for content moderation results.
    """
    author = serializers.StringRelatedField(read_only=True)
    reviewed_by = serializers.StringRelatedField(read_only=True)
    
    class Meta:
        model = ContentModeration
        fields = (
            'id', 'content_type', 'content_id', 'author', 'status',
            'toxicity_score', 'spam_score', 'inappropriate_content',
            'hate_speech', 'violence', 'adult_content', 'detected_language',
            'sentiment_score', 'categories', 'keywords', 'reviewed_by',
            'review_notes', 'reviewed_at', 'created_at', 'updated_at'
        )
        read_only_fields = (
            'id', 'author', 'reviewed_by', 'reviewed_at',
            'created_at', 'updated_at'
        )


class AutoCaptionSerializer(serializers.ModelSerializer):
    """
    Serializer for auto-generated captions.
    """
    video_title = serializers.CharField(source='video.title', read_only=True)
    
    class Meta:
        model = AutoCaption
        fields = (
            'id', 'video', 'video_title', 'status', 'language',
            'captions', 'full_transcript', 'confidence_score',
            'processing_time', 'error_message', 'created_at', 'updated_at'
        )
        read_only_fields = (
            'id', 'video_title', 'status', 'captions', 'full_transcript',
            'confidence_score', 'processing_time', 'error_message',
            'created_at', 'updated_at'
        )


class AIUsageLogSerializer(serializers.ModelSerializer):
    """
    Serializer for AI usage logs.
    """
    user = serializers.StringRelatedField(read_only=True)
    
    class Meta:
        model = AIUsageLog
        fields = (
            'id', 'user', 'service', 'content_type', 'content_id',
            'tokens_used', 'processing_time', 'cost', 'request_size',
            'response_size', 'success', 'error_message', 'created_at'
        )
        read_only_fields = (
            'id', 'user', 'created_at'
        )
