"""
Tests for videos app.
"""
import pytest
from django.urls import reverse
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from apps.videos.models import Video, VideoLike, VideoComment, VideoView
from .conftest import UserFactory, VideoFactory

User = get_user_model()


@pytest.mark.django_db
class TestVideoUpload:
    """Test video upload functionality."""
    
    def test_create_video_success(self, authenticated_client, user):
        """Test successful video creation."""
        data = {
            'title': 'Test Video',
            'description': 'This is a test video description',
            'visibility': 'public'
            # video_file would be included in real test with file upload
        }
        
        url = reverse('videos:list')
        response = authenticated_client.post(url, data)
        
        assert response.status_code == status.HTTP_201_CREATED
        assert Video.objects.filter(author=user, title=data['title']).exists()
    
    def test_create_video_empty_title(self, authenticated_client, user):
        """Test creating video with empty title."""
        data = {
            'title': '',
            'description': 'Test description',
            'visibility': 'public'
        }
        
        url = reverse('videos:list')
        response = authenticated_client.post(url, data)
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
    
    def test_create_video_unauthorized(self, api_client):
        """Test creating video without authentication."""
        data = {
            'title': 'Test Video',
            'description': 'Test description',
            'visibility': 'public'
        }
        
        url = reverse('videos:list')
        response = api_client.post(url, data)
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
class TestVideoRetrieval:
    """Test video retrieval functionality."""
    
    def test_get_videos_list(self, api_client):
        """Test retrieving videos list."""
        video1 = VideoFactory()
        video2 = VideoFactory()
        video3 = VideoFactory(status='processing')  # Should not appear
        
        url = reverse('videos:list')
        response = api_client.get(url)
        
        assert response.status_code == status.HTTP_200_OK
        # Only ready videos should appear
        assert len(response.data['results']) >= 2
    
    def test_get_video_detail(self, api_client, video):
        """Test retrieving specific video."""
        url = reverse('videos:detail', kwargs={'pk': video.id})
        response = api_client.get(url)
        
        assert response.status_code == status.HTTP_200_OK
        assert response.data['id'] == video.id
        assert response.data['title'] == video.title
    
    def test_get_video_detail_not_found(self, api_client):
        """Test retrieving non-existent video."""
        url = reverse('videos:detail', kwargs={'pk': 99999})
        response = api_client.get(url)
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
    
    def test_search_videos(self, api_client):
        """Test searching videos by title and description."""
        video1 = VideoFactory(title='Python Tutorial')
        video2 = VideoFactory(title='Django Guide')
        video3 = VideoFactory(description='Learn Python programming')
        
        url = reverse('videos:list')
        response = api_client.get(url, {'search': 'Python'})
        
        assert response.status_code == status.HTTP_200_OK
        # Should find videos containing 'Python'
        titles_and_descriptions = [
            video['title'] + ' ' + video.get('description', '')
            for video in response.data['results']
        ]
        assert any('Python' in content for content in titles_and_descriptions)


@pytest.mark.django_db
class TestVideoLikes:
    """Test video likes functionality."""
    
    def test_like_video(self, authenticated_client, user, video):
        """Test liking a video."""
        url = reverse('videos:like', kwargs={'video_id': video.id})
        response = authenticated_client.post(url)
        
        assert response.status_code == status.HTTP_201_CREATED
        assert VideoLike.objects.filter(user=user, video=video).exists()
        
        # Check likes count
        video.refresh_from_db()
        assert video.likes_count == 1
    
    def test_unlike_video(self, authenticated_client, user, video):
        """Test unliking a video."""
        VideoLike.objects.create(user=user, video=video)
        
        url = reverse('videos:like', kwargs={'video_id': video.id})
        response = authenticated_client.delete(url)
        
        assert response.status_code == status.HTTP_200_OK
        assert not VideoLike.objects.filter(user=user, video=video).exists()
        
        # Check likes count
        video.refresh_from_db()
        assert video.likes_count == 0
    
    def test_like_video_twice(self, authenticated_client, user, video):
        """Test liking the same video twice."""
        VideoLike.objects.create(user=user, video=video)
        
        url = reverse('videos:like', kwargs={'video_id': video.id})
        response = authenticated_client.post(url)
        
        assert response.status_code == status.HTTP_200_OK
        assert 'already liked' in response.data['message']
    
    def test_like_video_unauthorized(self, api_client, video):
        """Test liking video without authentication."""
        url = reverse('videos:like', kwargs={'video_id': video.id})
        response = api_client.post(url)
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
class TestVideoComments:
    """Test video comments functionality."""
    
    def test_create_comment(self, authenticated_client, user, video):
        """Test creating a comment on a video."""
        data = {
            'content': 'This is a test comment on video'
        }
        
        url = reverse('videos:comments', kwargs={'video_id': video.id})
        response = authenticated_client.post(url, data)
        
        assert response.status_code == status.HTTP_201_CREATED
        assert VideoComment.objects.filter(
            author=user, video=video, content=data['content']
        ).exists()
        
        # Check comments count
        video.refresh_from_db()
        assert video.comments_count == 1
    
    def test_create_comment_with_timestamp(self, authenticated_client, user, video):
        """Test creating a comment with timestamp."""
        from datetime import timedelta
        
        data = {
            'content': 'Comment at specific time',
            'timestamp': '00:01:30'  # 1 minute 30 seconds
        }
        
        url = reverse('videos:comments', kwargs={'video_id': video.id})
        response = authenticated_client.post(url, data)
        
        assert response.status_code == status.HTTP_201_CREATED
        comment = VideoComment.objects.get(author=user, video=video)
        assert comment.timestamp == timedelta(seconds=90)
    
    def test_get_video_comments(self, api_client, video):
        """Test retrieving comments for a video."""
        comment1 = VideoComment.objects.create(
            author=video.author, video=video, content='Comment 1'
        )
        comment2 = VideoComment.objects.create(
            author=video.author, video=video, content='Comment 2'
        )
        
        url = reverse('videos:comments', kwargs={'video_id': video.id})
        response = api_client.get(url)
        
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 2
    
    def test_update_comment(self, authenticated_client, user, video):
        """Test updating a video comment."""
        comment = VideoComment.objects.create(
            author=user, video=video, content='Original comment'
        )
        
        data = {
            'content': 'Updated comment'
        }
        
        url = reverse('videos:comment-detail', kwargs={'pk': comment.id})
        response = authenticated_client.patch(url, data)
        
        assert response.status_code == status.HTTP_200_OK
        comment.refresh_from_db()
        assert comment.content == 'Updated comment'
        assert comment.is_edited == True


@pytest.mark.django_db
class TestVideoViews:
    """Test video views functionality."""
    
    def test_video_view_tracking(self, api_client, video):
        """Test that video views are tracked."""
        initial_views = video.views_count
        
        url = reverse('videos:detail', kwargs={'pk': video.id})
        response = api_client.get(url)
        
        assert response.status_code == status.HTTP_200_OK
        
        video.refresh_from_db()
        assert video.views_count > initial_views
    
    def test_multiple_views_same_user(self, authenticated_client, user, video):
        """Test that multiple views from same user are tracked appropriately."""
        initial_views = video.views_count
        
        # First view
        url = reverse('videos:detail', kwargs={'pk': video.id})
        response1 = authenticated_client.get(url)
        assert response1.status_code == status.HTTP_200_OK
        
        # Second view (should not count immediately)
        response2 = authenticated_client.get(url)
        assert response2.status_code == status.HTTP_200_OK
        
        video.refresh_from_db()
        # Should have at least one new view
        assert video.views_count > initial_views


@pytest.mark.django_db
class TestVideoFeed:
    """Test video feed functionality."""
    
    def test_get_user_video_feed(self, authenticated_client, user):
        """Test getting user's video feed."""
        # Create a user to follow
        followed_user = UserFactory()
        from apps.users.models import Follow
        Follow.objects.create(follower=user, following=followed_user)
        
        # Create videos from followed user
        video1 = VideoFactory(author=followed_user, title='Feed video 1')
        video2 = VideoFactory(author=followed_user, title='Feed video 2')
        
        # Create video from non-followed user (should not appear in feed)
        other_user = UserFactory()
        VideoFactory(author=other_user, title='Not in feed')
        
        url = reverse('videos:feed')
        response = authenticated_client.get(url)
        
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 2
        
        # Check that only videos from followed users are in feed
        feed_authors = [video['author'] for video in response.data]
        assert all(author == followed_user.id for author in feed_authors)


@pytest.mark.django_db
class TestTrendingVideos:
    """Test trending videos functionality."""
    
    def test_get_trending_videos(self, api_client):
        """Test getting trending videos."""
        # Create videos with different view counts
        video1 = VideoFactory(views_count=100, likes_count=50)
        video2 = VideoFactory(views_count=200, likes_count=30)
        video3 = VideoFactory(views_count=50, likes_count=100)
        
        url = reverse('videos:trending')
        response = api_client.get(url)
        
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) >= 3
        
        # Videos should be ordered by engagement
        videos = response.data
        assert videos[0]['id'] == video2.id  # Highest views
        assert videos[1]['id'] == video1.id  # Second highest views


@pytest.mark.django_db
class TestVideoStats:
    """Test video statistics functionality."""
    
    def test_get_user_video_stats(self, authenticated_client, user):
        """Test getting user's video statistics."""
        # Create some videos for the user
        video1 = VideoFactory(author=user, status='ready', views_count=100, likes_count=50)
        video2 = VideoFactory(author=user, status='ready', views_count=200, likes_count=30)
        video3 = VideoFactory(author=user, status='processing')
        video4 = VideoFactory(author=user, status='failed')
        
        url = reverse('videos:stats')
        response = authenticated_client.get(url)
        
        assert response.status_code == status.HTTP_200_OK
        assert response.data['total_videos'] == 4
        assert response.data['total_views'] == 300
        assert response.data['total_likes'] == 80
        assert response.data['processing_videos'] == 1
        assert response.data['failed_videos'] == 1


@pytest.mark.django_db
class TestVideoPermissions:
    """Test video permissions and authorization."""
    
    def test_update_own_video(self, authenticated_client, user):
        """Test updating own video."""
        video = VideoFactory(author=user)
        
        data = {
            'title': 'Updated title',
            'description': 'Updated description'
        }
        
        url = reverse('videos:detail', kwargs={'pk': video.id})
        response = authenticated_client.patch(url, data)
        
        assert response.status_code == status.HTTP_200_OK
        video.refresh_from_db()
        assert video.title == 'Updated title'
        assert video.description == 'Updated description'
    
    def test_update_other_user_video(self, authenticated_client):
        """Test updating another user's video."""
        other_user = UserFactory()
        video = VideoFactory(author=other_user)
        
        data = {
            'title': 'Hacked title'
        }
        
        url = reverse('videos:detail', kwargs={'pk': video.id})
        response = authenticated_client.patch(url, data)
        
        assert response.status_code == status.HTTP_403_FORBIDDEN
    
    def test_delete_own_video(self, authenticated_client, user):
        """Test deleting own video."""
        video = VideoFactory(author=user)
        
        url = reverse('videos:detail', kwargs={'pk': video.id})
        response = authenticated_client.delete(url)
        
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert not Video.objects.filter(id=video.id).exists()
    
    def test_delete_other_user_video(self, authenticated_client):
        """Test deleting another user's video."""
        other_user = UserFactory()
        video = VideoFactory(author=other_user)
        
        url = reverse('videos:detail', kwargs={'pk': video.id})
        response = authenticated_client.delete(url)
        
        assert response.status_code == status.HTTP_403_FORBIDDEN
