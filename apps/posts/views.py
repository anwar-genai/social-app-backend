"""
Views for the posts app.
"""
from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from django.contrib.auth import get_user_model
from django.db.models import Q
from .models import Post, PostLike, Comment, CommentLike
from .serializers import (
    PostSerializer, PostCreateSerializer, PostLikeSerializer,
    CommentSerializer, CommentCreateSerializer
)

User = get_user_model()


class PostListView(generics.ListCreateAPIView):
    """
    View to list and create posts.
    """
    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    
    def get_queryset(self):
        queryset = Post.objects.select_related('author', 'author__profile').prefetch_related(
            'images', 'likes', 'comments'
        ).all()
        
        # Filter by visibility
        visibility = self.request.query_params.get('visibility')
        if visibility:
            queryset = queryset.filter(visibility=visibility)
        
        # Filter by author
        author_id = self.request.query_params.get('author_id')
        if author_id:
            queryset = queryset.filter(author_id=author_id)
        
        # Search posts
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(content__icontains=search)
        
        return queryset
    
    def perform_create(self, serializer):
        serializer.save(author=self.request.user)


class PostDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    View to retrieve, update, or delete a specific post.
    """
    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    queryset = Post.objects.select_related('author', 'author__profile').prefetch_related(
        'images', 'likes', 'comments'
    ).all()
    
    def get_permissions(self):
        """
        Return appropriate permissions based on action.
        """
        if self.request.method in ['PUT', 'PATCH', 'DELETE']:
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]
    
    def get_object(self):
        """
        Return the post object, checking permissions for edit/delete.
        """
        post = super().get_object()
        
        if self.request.method in ['PUT', 'PATCH', 'DELETE']:
            if post.author != self.request.user:
                raise permissions.PermissionDenied("You can only edit your own posts.")
        
        return post


class PostLikeView(APIView):
    """
    View to like or unlike a post.
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request, post_id):
        """
        Like a post.
        """
        try:
            post = Post.objects.get(id=post_id)
        except Post.DoesNotExist:
            return Response(
                {'error': 'Post not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        like, created = PostLike.objects.get_or_create(
            user=request.user,
            post=post
        )
        
        if created:
            return Response(
                {'message': 'Post liked successfully'},
                status=status.HTTP_201_CREATED
            )
        else:
            return Response(
                {'message': 'Post already liked'},
                status=status.HTTP_200_OK
            )
    
    def delete(self, request, post_id):
        """
        Unlike a post.
        """
        try:
            post = Post.objects.get(id=post_id)
            like = PostLike.objects.get(user=request.user, post=post)
            like.delete()
            return Response(
                {'message': 'Post unliked successfully'},
                status=status.HTTP_200_OK
            )
        except Post.DoesNotExist:
            return Response(
                {'error': 'Post not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        except PostLike.DoesNotExist:
            return Response(
                {'error': 'Post not liked'},
                status=status.HTTP_400_BAD_REQUEST
            )


class CommentListView(generics.ListCreateAPIView):
    """
    View to list and create comments for a post.
    """
    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    
    def get_queryset(self):
        post_id = self.kwargs['post_id']
        return Comment.objects.filter(
            post_id=post_id,
            parent=None  # Only top-level comments
        ).select_related('author', 'author__profile').prefetch_related('replies', 'likes')
    
    def perform_create(self, serializer):
        post_id = self.kwargs['post_id']
        post = Post.objects.get(id=post_id)
        serializer.save(author=self.request.user, post=post)


class CommentDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    View to retrieve, update, or delete a specific comment.
    """
    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    
    def get_queryset(self):
        return Comment.objects.select_related('author', 'author__profile').prefetch_related('likes')
    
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


class CommentLikeView(APIView):
    """
    View to like or unlike a comment.
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request, comment_id):
        """
        Like a comment.
        """
        try:
            comment = Comment.objects.get(id=comment_id)
        except Comment.DoesNotExist:
            return Response(
                {'error': 'Comment not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        like, created = CommentLike.objects.get_or_create(
            user=request.user,
            comment=comment
        )
        
        if created:
            return Response(
                {'message': 'Comment liked successfully'},
                status=status.HTTP_201_CREATED
            )
        else:
            return Response(
                {'message': 'Comment already liked'},
                status=status.HTTP_200_OK
            )
    
    def delete(self, request, comment_id):
        """
        Unlike a comment.
        """
        try:
            comment = Comment.objects.get(id=comment_id)
            like = CommentLike.objects.get(user=request.user, comment=comment)
            like.delete()
            return Response(
                {'message': 'Comment unliked successfully'},
                status=status.HTTP_200_OK
            )
        except Comment.DoesNotExist:
            return Response(
                {'error': 'Comment not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        except CommentLike.DoesNotExist:
            return Response(
                {'error': 'Comment not liked'},
                status=status.HTTP_400_BAD_REQUEST
            )


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def feed(request):
    """
    Get user's feed (posts from followed users).
    """
    followed_users = request.user.following.values_list('following_id', flat=True)
    feed_posts = Post.objects.filter(
        author_id__in=followed_users,
        visibility__in=['public', 'friends']
    ).select_related('author', 'author__profile').prefetch_related(
        'images', 'likes', 'comments'
    ).order_by('-created_at')[:50]
    
    serializer = PostSerializer(feed_posts, many=True, context={'request': request})
    return Response(serializer.data)
