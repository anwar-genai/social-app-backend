"""
Serializers for the videos app.
"""
from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.utils import timezone
from .models import Video, VideoLike, VideoComment, VideoView

User = get_user_model()


class VideoSerializer(serializers.ModelSerializer):
    """
    Serializer for videos.
    """
    author = serializers.StringRelatedField(read_only=True)
    author_username = serializers.CharField(source='author.username', read_only=True)
    author_avatar = serializers.SerializerMethodField()
    is_liked = serializers.SerializerMethodField()
    can_edit = serializers.SerializerMethodField()
    can_delete = serializers.SerializerMethodField()
    duration_formatted = serializers.SerializerMethodField()
    file_size_formatted = serializers.SerializerMethodField()
    
    class Meta:
        model = Video
        fields = (
            'id', 'title', 'description', 'video_file', 'thumbnail',
            'duration', 'duration_formatted', 'file_size', 'file_size_formatted',
            'resolution_width', 'resolution_height', 'fps', 'bitrate',
            'status', 'processed', 'visibility', 'views_count', 'likes_count',
            'comments_count', 'shares_count', 'author', 'author_username',
            'author_avatar', 'created_at', 'updated_at', 'is_liked',
            'can_edit', 'can_delete'
        )
        read_only_fields = (
            'id', 'author', 'author_username', 'author_avatar',
            'duration', 'file_size', 'resolution_width', 'resolution_height',
            'fps', 'bitrate', 'status', 'processed', 'views_count',
            'likes_count', 'comments_count', 'shares_count', 'created_at',
            'updated_at', 'is_liked', 'can_edit', 'can_delete'
        )
    
    def get_author_avatar(self, obj):
        if obj.author.profile.avatar:
            return obj.author.profile.avatar.url
        return None
    
    def get_is_liked(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return VideoLike.objects.filter(
                user=request.user,
                video=obj
            ).exists()
        return False
    
    def get_can_edit(self, obj):
        request = self.context.get('request')
        return request and request.user == obj.author
    
    def get_can_delete(self, obj):
        request = self.context.get('request')
        return request and request.user == obj.author
    
    def get_duration_formatted(self, obj):
        if obj.duration:
            total_seconds = int(obj.duration.total_seconds())
            hours = total_seconds // 3600
            minutes = (total_seconds % 3600) // 60
            seconds = total_seconds % 60
            
            if hours > 0:
                return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
            else:
                return f"{minutes:02d}:{seconds:02d}"
        return None
    
    def get_file_size_formatted(self, obj):
        if obj.file_size:
            for unit in ['B', 'KB', 'MB', 'GB']:
                if obj.file_size < 1024.0:
                    return f"{obj.file_size:.1f} {unit}"
                obj.file_size /= 1024.0
            return f"{obj.file_size:.1f} TB"
        return None


class VideoCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating videos.
    """
    class Meta:
        model = Video
        fields = ('title', 'description', 'video_file', 'visibility')
    
    def validate_video_file(self, value):
        """
        Validate video file.
        """
        # Check file size (100MB limit)
        if value.size > 100 * 1024 * 1024:
            raise serializers.ValidationError("Video file too large. Maximum size is 100MB.")
        
        # Check file extension
        allowed_extensions = ['mp4', 'avi', 'mov', 'wmv', 'flv', 'webm']
        file_extension = value.name.split('.')[-1].lower()
        if file_extension not in allowed_extensions:
            raise serializers.ValidationError(
                f"File type not supported. Allowed types: {', '.join(allowed_extensions)}"
            )
        
        return value


class VideoLikeSerializer(serializers.ModelSerializer):
    """
    Serializer for video likes.
    """
    user = serializers.StringRelatedField(read_only=True)
    
    class Meta:
        model = VideoLike
        fields = ('id', 'user', 'created_at')
        read_only_fields = ('id', 'created_at')


class VideoCommentSerializer(serializers.ModelSerializer):
    """
    Serializer for video comments.
    """
    author = serializers.StringRelatedField(read_only=True)
    author_username = serializers.CharField(source='author.username', read_only=True)
    author_avatar = serializers.SerializerMethodField()
    replies = serializers.SerializerMethodField()
    is_liked = serializers.SerializerMethodField()
    timestamp_formatted = serializers.SerializerMethodField()
    
    class Meta:
        model = VideoComment
        fields = (
            'id', 'content', 'timestamp', 'timestamp_formatted', 'author',
            'author_username', 'author_avatar', 'parent', 'likes_count',
            'is_edited', 'created_at', 'updated_at', 'replies', 'is_liked'
        )
        read_only_fields = (
            'id', 'author', 'author_username', 'author_avatar',
            'likes_count', 'is_edited', 'created_at', 'updated_at',
            'replies', 'is_liked'
        )
    
    def get_author_avatar(self, obj):
        if obj.author.profile.avatar:
            return obj.author.profile.avatar.url
        return None
    
    def get_replies(self, obj):
        if obj.parent is None:  # Only show replies for top-level comments
            replies = obj.replies.all()[:5]  # Limit to 5 replies
            return VideoCommentSerializer(replies, many=True, context=self.context).data
        return []
    
    def get_is_liked(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            # This would need a VideoCommentLike model
            return False  # Placeholder
        return False
    
    def get_timestamp_formatted(self, obj):
        if obj.timestamp:
            total_seconds = int(obj.timestamp.total_seconds())
            minutes = total_seconds // 60
            seconds = total_seconds % 60
            return f"{minutes:02d}:{seconds:02d}"
        return None


class VideoCommentCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating video comments.
    """
    class Meta:
        model = VideoComment
        fields = ('content', 'timestamp', 'parent')
    
    def validate_parent(self, value):
        if value and value.parent is not None:
            raise serializers.ValidationError("Cannot reply to a reply.")
        return value


class VideoViewSerializer(serializers.ModelSerializer):
    """
    Serializer for video views.
    """
    class Meta:
        model = VideoView
        fields = ('id', 'user', 'ip_address', 'watch_time', 'created_at')
        read_only_fields = ('id', 'created_at')
