"""
Serializers for the posts app.
"""
from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Post, PostImage, PostLike, Comment, CommentLike

User = get_user_model()


class PostImageSerializer(serializers.ModelSerializer):
    """
    Serializer for post images.
    """
    class Meta:
        model = PostImage
        fields = ('id', 'image', 'caption', 'order', 'created_at')
        read_only_fields = ('id', 'created_at')


class PostLikeSerializer(serializers.ModelSerializer):
    """
    Serializer for post likes.
    """
    user = serializers.StringRelatedField(read_only=True)
    
    class Meta:
        model = PostLike
        fields = ('id', 'user', 'created_at')
        read_only_fields = ('id', 'created_at')


class CommentSerializer(serializers.ModelSerializer):
    """
    Serializer for comments.
    """
    author = serializers.StringRelatedField(read_only=True)
    author_username = serializers.CharField(source='author.username', read_only=True)
    author_avatar = serializers.SerializerMethodField()
    replies = serializers.SerializerMethodField()
    is_liked = serializers.SerializerMethodField()
    
    class Meta:
        model = Comment
        fields = (
            'id', 'content', 'author', 'author_username', 'author_avatar',
            'parent', 'likes_count', 'is_edited', 'created_at', 'updated_at',
            'replies', 'is_liked'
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
            return CommentSerializer(replies, many=True, context=self.context).data
        return []
    
    def get_is_liked(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return CommentLike.objects.filter(
                user=request.user,
                comment=obj
            ).exists()
        return False


class PostSerializer(serializers.ModelSerializer):
    """
    Serializer for posts.
    """
    author = serializers.StringRelatedField(read_only=True)
    author_username = serializers.CharField(source='author.username', read_only=True)
    author_avatar = serializers.SerializerMethodField()
    images = PostImageSerializer(many=True, read_only=True)
    comments = serializers.SerializerMethodField()
    is_liked = serializers.SerializerMethodField()
    can_edit = serializers.SerializerMethodField()
    can_delete = serializers.SerializerMethodField()
    
    class Meta:
        model = Post
        fields = (
            'id', 'content', 'visibility', 'author', 'author_username', 'author_avatar',
            'images', 'likes_count', 'comments_count', 'shares_count',
            'is_edited', 'created_at', 'updated_at', 'comments',
            'is_liked', 'can_edit', 'can_delete'
        )
        read_only_fields = (
            'id', 'author', 'author_username', 'author_avatar',
            'likes_count', 'comments_count', 'shares_count',
            'is_edited', 'created_at', 'updated_at', 'comments',
            'is_liked', 'can_edit', 'can_delete'
        )
    
    def get_author_avatar(self, obj):
        if obj.author.profile.avatar:
            return obj.author.profile.avatar.url
        return None
    
    def get_comments(self, obj):
        comments = obj.comments.filter(parent=None)[:10]  # Top-level comments only, limit to 10
        return CommentSerializer(comments, many=True, context=self.context).data
    
    def get_is_liked(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return PostLike.objects.filter(
                user=request.user,
                post=obj
            ).exists()
        return False
    
    def get_can_edit(self, obj):
        request = self.context.get('request')
        return request and request.user == obj.author
    
    def get_can_delete(self, obj):
        request = self.context.get('request')
        return request and request.user == obj.author


class PostCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating posts.
    """
    images = PostImageSerializer(many=True, required=False)
    
    class Meta:
        model = Post
        fields = ('content', 'visibility', 'images')
    
    def create(self, validated_data):
        images_data = validated_data.pop('images', [])
        post = Post.objects.create(**validated_data)
        
        for image_data in images_data:
            PostImage.objects.create(post=post, **image_data)
        
        return post


class CommentCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating comments.
    """
    class Meta:
        model = Comment
        fields = ('content', 'parent')
    
    def validate_parent(self, value):
        if value and value.parent is not None:
            raise serializers.ValidationError("Cannot reply to a reply.")
        return value
