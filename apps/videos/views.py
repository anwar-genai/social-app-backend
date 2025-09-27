"""
Views for the videos app.
"""
from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from django.contrib.auth import get_user_model
from django.db.models import Q
from django.utils import timezone
from .models import Video, VideoLike, VideoComment, VideoView
from .serializers import (
    VideoSerializer, VideoCreateSerializer, VideoLikeSerializer,
    VideoCommentSerializer, VideoCommentCreateSerializer, VideoViewSerializer
)
from .tasks import process_video

User = get_user_model()


class VideoListView(generics.ListCreateAPIView):
    """
    View to list and create videos.
    """
    serializer_class = VideoSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    
    def get_queryset(self):
        queryset = Video.objects.select_related('author', 'author__profile').filter(
            status='ready'
        ).all()
        
        # Filter by visibility
        visibility = self.request.query_params.get('visibility')
        if visibility:
            queryset = queryset.filter(visibility=visibility)
        
        # Filter by author
        author_id = self.request.query_params.get('author_id')
        if author_id:
            queryset = queryset.filter(author_id=author_id)
        
        # Search videos
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) | Q(description__icontains=search)
            )
        
        # Filter by duration range
        min_duration = self.request.query_params.get('min_duration')
        max_duration = self.request.query_params.get('max_duration')
        
        if min_duration:
            try:
                min_duration_seconds = int(min_duration)
                queryset = queryset.filter(duration__gte=timezone.timedelta(seconds=min_duration_seconds))
            except ValueError:
                pass
        
        if max_duration:
            try:
                max_duration_seconds = int(max_duration)
                queryset = queryset.filter(duration__lte=timezone.timedelta(seconds=max_duration_seconds))
            except ValueError:
                pass
        
        return queryset
    
    def perform_create(self, serializer):
        video = serializer.save(author=self.request.user)
        # Start video processing task
        process_video.delay(video.id)


class VideoDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    View to retrieve, update, or delete a specific video.
    """
    serializer_class = VideoSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    queryset = Video.objects.select_related('author', 'author__profile').all()
    
    def get_permissions(self):
        """
        Return appropriate permissions based on action.
        """
        if self.request.method in ['PUT', 'PATCH', 'DELETE']:
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]
    
    def get_object(self):
        """
        Return the video object, checking permissions for edit/delete.
        """
        video = super().get_object()
        
        if self.request.method in ['PUT', 'PATCH', 'DELETE']:
            if video.author != self.request.user:
                raise permissions.PermissionDenied("You can only edit your own videos.")
        
        # Track view
        self.track_view(video)
        
        return video
    
    def track_view(self, video):
        """
        Track video view.
        """
        # Only track views for authenticated users or unique IPs
        user = self.request.user if self.request.user.is_authenticated else None
        ip_address = self.get_client_ip()
        
        # Check if this is a unique view (user or IP hasn't viewed recently)
        recent_view = VideoView.objects.filter(
            video=video,
            created_at__gte=timezone.now() - timezone.timedelta(minutes=5)
        )
        
        if user:
            recent_view = recent_view.filter(user=user)
        else:
            recent_view = recent_view.filter(ip_address=ip_address)
        
        if not recent_view.exists():
            VideoView.objects.create(
                video=video,
                user=user,
                ip_address=ip_address,
                user_agent=self.request.META.get('HTTP_USER_AGENT', '')
            )
            video.views_count += 1
            video.save(update_fields=['views_count'])
    
    def get_client_ip(self):
        """
        Get client IP address.
        """
        x_forwarded_for = self.request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = self.request.META.get('REMOTE_ADDR')
        return ip


class VideoLikeView(APIView):
    """
    View to like or unlike a video.
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request, video_id):
        """
        Like a video.
        """
        try:
            video = Video.objects.get(id=video_id)
        except Video.DoesNotExist:
            return Response(
                {'error': 'Video not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        like, created = VideoLike.objects.get_or_create(
            user=request.user,
            video=video
        )
        
        if created:
            return Response(
                {'message': 'Video liked successfully'},
                status=status.HTTP_201_CREATED
            )
        else:
            return Response(
                {'message': 'Video already liked'},
                status=status.HTTP_200_OK
            )
    
    def delete(self, request, video_id):
        """
        Unlike a video.
        """
        try:
            video = Video.objects.get(id=video_id)
            like = VideoLike.objects.get(user=request.user, video=video)
            like.delete()
            return Response(
                {'message': 'Video unliked successfully'},
                status=status.HTTP_200_OK
            )
        except Video.DoesNotExist:
            return Response(
                {'error': 'Video not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        except VideoLike.DoesNotExist:
            return Response(
                {'error': 'Video not liked'},
                status=status.HTTP_400_BAD_REQUEST
            )


class VideoCommentListView(generics.ListCreateAPIView):
    """
    View to list and create comments for a video.
    """
    serializer_class = VideoCommentSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    
    def get_queryset(self):
        video_id = self.kwargs['video_id']
        return VideoComment.objects.filter(
            video_id=video_id,
            parent=None  # Only top-level comments
        ).select_related('author', 'author__profile').prefetch_related('replies')
    
    def perform_create(self, serializer):
        video_id = self.kwargs['video_id']
        video = Video.objects.get(id=video_id)
        serializer.save(author=self.request.user, video=video)


class VideoCommentDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    View to retrieve, update, or delete a specific video comment.
    """
    serializer_class = VideoCommentSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    
    def get_queryset(self):
        return VideoComment.objects.select_related('author', 'author__profile')
    
    def get_permissions(self):
        """
        Return appropriate permissions based on action.
        """
        if self.request.method in ['PUT', 'PATCH', 'DELETE']:
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]
    
    def get_object(self):
        """
        Return the comment object, checking permissions for edit/delete.
        """
        comment = super().get_object()
        
        if self.request.method in ['PUT', 'PATCH', 'DELETE']:
            if comment.author != self.request.user:
                raise permissions.PermissionDenied("You can only edit your own comments.")
        
        return comment


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def video_feed(request):
    """
    Get user's video feed (videos from followed users).
    """
    followed_users = request.user.following.values_list('following_id', flat=True)
    feed_videos = Video.objects.filter(
        author_id__in=followed_users,
        visibility__in=['public', 'friends'],
        status='ready'
    ).select_related('author', 'author__profile').order_by('-created_at')[:50]
    
    serializer = VideoSerializer(feed_videos, many=True, context={'request': request})
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def trending_videos(request):
    """
    Get trending videos based on views and likes.
    """
    trending = Video.objects.filter(
        status='ready',
        visibility='public',
        created_at__gte=timezone.now() - timezone.timedelta(days=7)
    ).select_related('author', 'author__profile').order_by(
        '-views_count', '-likes_count', '-created_at'
    )[:20]
    
    serializer = VideoSerializer(trending, many=True, context={'request': request})
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def user_video_stats(request):
    """
    Get user's video statistics.
    """
    user = request.user
    stats = {
        'total_videos': user.videos.count(),
        'total_views': sum(video.views_count for video in user.videos.all()),
        'total_likes': sum(video.likes_count for video in user.videos.all()),
        'total_comments': sum(video.comments_count for video in user.videos.all()),
        'processing_videos': user.videos.filter(status='processing').count(),
        'failed_videos': user.videos.filter(status='failed').count(),
    }
    return Response(stats)
