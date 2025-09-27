"""
Views for the users app.
"""
from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from django.contrib.auth import get_user_model
from django.db.models import Q
from .models import UserProfile, Follow
from .serializers import (
    UserSerializer, UserProfileSerializer, FollowSerializer, FollowActionSerializer
)

User = get_user_model()


class UserProfileView(generics.RetrieveUpdateAPIView):
    """
    View to retrieve and update user profile.
    """
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        return self.request.user.profile


class UserDetailView(generics.RetrieveAPIView):
    """
    View to retrieve user details by username.
    """
    serializer_class = UserSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = 'username'
    queryset = User.objects.select_related('profile').all()


class UserSearchView(generics.ListAPIView):
    """
    View to search users by username or email.
    """
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        query = self.request.query_params.get('q', '')
        if not query:
            return User.objects.none()
        
        return User.objects.filter(
            Q(username__icontains=query) | 
            Q(email__icontains=query) |
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query)
        ).select_related('profile')[:20]


class FollowListView(generics.ListAPIView):
    """
    View to list followers or following for a user.
    """
    serializer_class = FollowSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user_id = self.kwargs.get('user_id')
        follow_type = self.request.query_params.get('type', 'followers')
        
        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Follow.objects.none()
        
        if follow_type == 'following':
            return Follow.objects.filter(follower=user).select_related('following__profile')
        else:
            return Follow.objects.filter(following=user).select_related('follower__profile')


class FollowActionView(APIView):
    """
    View to follow or unfollow a user.
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        """
        Follow a user.
        """
        serializer = FollowActionSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            user_id = serializer.validated_data['user_id']
            target_user = User.objects.get(id=user_id)
            
            follow, created = Follow.objects.get_or_create(
                follower=request.user,
                following=target_user
            )
            
            if created:
                return Response(
                    {'message': f'Successfully followed {target_user.username}'},
                    status=status.HTTP_201_CREATED
                )
            else:
                return Response(
                    {'message': f'Already following {target_user.username}'},
                    status=status.HTTP_200_OK
                )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def delete(self, request):
        """
        Unfollow a user.
        """
        serializer = FollowActionSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            user_id = serializer.validated_data['user_id']
            target_user = User.objects.get(id=user_id)
            
            try:
                follow = Follow.objects.get(
                    follower=request.user,
                    following=target_user
                )
                follow.delete()
                return Response(
                    {'message': f'Successfully unfollowed {target_user.username}'},
                    status=status.HTTP_200_OK
                )
            except Follow.DoesNotExist:
                return Response(
                    {'message': f'Not following {target_user.username}'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def user_stats(request):
    """
    Get user statistics.
    """
    user = request.user
    stats = {
        'posts_count': user.posts.count(),
        'followers_count': user.profile.followers_count,
        'following_count': user.profile.following_count,
        'total_likes_received': sum(post.likes.count() for post in user.posts.all()),
    }
    return Response(stats)
