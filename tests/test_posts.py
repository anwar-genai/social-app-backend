"""
Tests for posts app.
"""
import pytest
from django.urls import reverse
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from apps.posts.models import Post, PostLike, Comment, CommentLike
from .conftest import UserFactory, PostFactory

User = get_user_model()


@pytest.mark.django_db
class TestPostCreation:
    """Test post creation functionality."""
    
    def test_create_post_success(self, authenticated_client, user):
        """Test successful post creation."""
        data = {
            'content': 'This is a test post content',
            'visibility': 'public'
        }
        
        url = reverse('posts:list')
        response = authenticated_client.post(url, data)
        
        assert response.status_code == status.HTTP_201_CREATED
        assert Post.objects.filter(author=user, content=data['content']).exists()
    
    def test_create_post_with_images(self, authenticated_client, user):
        """Test creating post with images."""
        # This would require file upload testing
        data = {
            'content': 'Post with images',
            'visibility': 'public',
            'images': []  # Would contain image data in real test
        }
        
        url = reverse('posts:list')
        response = authenticated_client.post(url, data)
        
        assert response.status_code == status.HTTP_201_CREATED
    
    def test_create_post_empty_content(self, authenticated_client, user):
        """Test creating post with empty content."""
        data = {
            'content': '',
            'visibility': 'public'
        }
        
        url = reverse('posts:list')
        response = authenticated_client.post(url, data)
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
    
    def test_create_post_unauthorized(self, api_client):
        """Test creating post without authentication."""
        data = {
            'content': 'This is a test post content',
            'visibility': 'public'
        }
        
        url = reverse('posts:list')
        response = api_client.post(url, data)
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
class TestPostRetrieval:
    """Test post retrieval functionality."""
    
    def test_get_posts_list(self, api_client):
        """Test retrieving posts list."""
        post1 = PostFactory()
        post2 = PostFactory()
        post3 = PostFactory(visibility='private')
        
        url = reverse('posts:list')
        response = api_client.get(url)
        
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data['results']) == 3  # Assuming pagination
    
    def test_get_post_detail(self, api_client, post):
        """Test retrieving specific post."""
        url = reverse('posts:detail', kwargs={'pk': post.id})
        response = api_client.get(url)
        
        assert response.status_code == status.HTTP_200_OK
        assert response.data['id'] == post.id
        assert response.data['content'] == post.content
    
    def test_get_post_detail_not_found(self, api_client):
        """Test retrieving non-existent post."""
        url = reverse('posts:detail', kwargs={'pk': 99999})
        response = api_client.get(url)
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
    
    def test_search_posts(self, api_client):
        """Test searching posts by content."""
        post1 = PostFactory(content='Hello world')
        post2 = PostFactory(content='Goodbye world')
        post3 = PostFactory(content='Python programming')
        
        url = reverse('posts:list')
        response = api_client.get(url, {'search': 'world'})
        
        assert response.status_code == status.HTTP_200_OK
        # Should find posts containing 'world'
        assert any('world' in post['content'].lower() for post in response.data['results'])


@pytest.mark.django_db
class TestPostLikes:
    """Test post likes functionality."""
    
    def test_like_post(self, authenticated_client, user, post):
        """Test liking a post."""
        url = reverse('posts:like', kwargs={'post_id': post.id})
        response = authenticated_client.post(url)
        
        assert response.status_code == status.HTTP_201_CREATED
        assert PostLike.objects.filter(user=user, post=post).exists()
        
        # Check likes count
        post.refresh_from_db()
        assert post.likes_count == 1
    
    def test_unlike_post(self, authenticated_client, user, post):
        """Test unliking a post."""
        PostLike.objects.create(user=user, post=post)
        
        url = reverse('posts:like', kwargs={'post_id': post.id})
        response = authenticated_client.delete(url)
        
        assert response.status_code == status.HTTP_200_OK
        assert not PostLike.objects.filter(user=user, post=post).exists()
        
        # Check likes count
        post.refresh_from_db()
        assert post.likes_count == 0
    
    def test_like_post_twice(self, authenticated_client, user, post):
        """Test liking the same post twice."""
        PostLike.objects.create(user=user, post=post)
        
        url = reverse('posts:like', kwargs={'post_id': post.id})
        response = authenticated_client.post(url)
        
        assert response.status_code == status.HTTP_200_OK
        assert 'already liked' in response.data['message']
    
    def test_like_post_unauthorized(self, api_client, post):
        """Test liking post without authentication."""
        url = reverse('posts:like', kwargs={'post_id': post.id})
        response = api_client.post(url)
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
class TestComments:
    """Test comments functionality."""
    
    def test_create_comment(self, authenticated_client, user, post):
        """Test creating a comment on a post."""
        data = {
            'content': 'This is a test comment'
        }
        
        url = reverse('posts:comments', kwargs={'post_id': post.id})
        response = authenticated_client.post(url, data)
        
        assert response.status_code == status.HTTP_201_CREATED
        assert Comment.objects.filter(
            author=user, post=post, content=data['content']
        ).exists()
        
        # Check comments count
        post.refresh_from_db()
        assert post.comments_count == 1
    
    def test_create_reply_comment(self, authenticated_client, user, post):
        """Test creating a reply to a comment."""
        parent_comment = Comment.objects.create(
            author=user, post=post, content='Parent comment'
        )
        
        data = {
            'content': 'This is a reply',
            'parent': parent_comment.id
        }
        
        url = reverse('posts:comments', kwargs={'post_id': post.id})
        response = authenticated_client.post(url, data)
        
        assert response.status_code == status.HTTP_201_CREATED
        assert Comment.objects.filter(
            author=user, post=post, parent=parent_comment
        ).exists()
    
    def test_get_post_comments(self, api_client, post):
        """Test retrieving comments for a post."""
        comment1 = Comment.objects.create(
            author=post.author, post=post, content='Comment 1'
        )
        comment2 = Comment.objects.create(
            author=post.author, post=post, content='Comment 2'
        )
        
        url = reverse('posts:comments', kwargs={'post_id': post.id})
        response = api_client.get(url)
        
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 2
    
    def test_update_comment(self, authenticated_client, user, post):
        """Test updating a comment."""
        comment = Comment.objects.create(
            author=user, post=post, content='Original comment'
        )
        
        data = {
            'content': 'Updated comment'
        }
        
        url = reverse('posts:comment-detail', kwargs={'pk': comment.id})
        response = authenticated_client.patch(url, data)
        
        assert response.status_code == status.HTTP_200_OK
        comment.refresh_from_db()
        assert comment.content == 'Updated comment'
        assert comment.is_edited == True
    
    def test_delete_comment(self, authenticated_client, user, post):
        """Test deleting a comment."""
        comment = Comment.objects.create(
            author=user, post=post, content='Comment to delete'
        )
        
        url = reverse('posts:comment-detail', kwargs={'pk': comment.id})
        response = authenticated_client.delete(url)
        
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert not Comment.objects.filter(id=comment.id).exists()
        
        # Check comments count
        post.refresh_from_db()
        assert post.comments_count == 0


@pytest.mark.django_db
class TestFeed:
    """Test feed functionality."""
    
    def test_get_user_feed(self, authenticated_client, user):
        """Test getting user's feed."""
        # Create a user to follow
        followed_user = UserFactory()
        from apps.users.models import Follow
        Follow.objects.create(follower=user, following=followed_user)
        
        # Create posts from followed user
        post1 = PostFactory(author=followed_user, content='Feed post 1')
        post2 = PostFactory(author=followed_user, content='Feed post 2')
        
        # Create post from non-followed user (should not appear in feed)
        other_user = UserFactory()
        PostFactory(author=other_user, content='Not in feed')
        
        url = reverse('posts:feed')
        response = authenticated_client.get(url)
        
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 2
        
        # Check that only posts from followed users are in feed
        feed_authors = [post['author'] for post in response.data]
        assert all(author == followed_user.id for author in feed_authors)


@pytest.mark.django_db
class TestPostPermissions:
    """Test post permissions and authorization."""
    
    def test_update_own_post(self, authenticated_client, user):
        """Test updating own post."""
        post = PostFactory(author=user)
        
        data = {
            'content': 'Updated content'
        }
        
        url = reverse('posts:detail', kwargs={'pk': post.id})
        response = authenticated_client.patch(url, data)
        
        assert response.status_code == status.HTTP_200_OK
        post.refresh_from_db()
        assert post.content == 'Updated content'
    
    def test_update_other_user_post(self, authenticated_client):
        """Test updating another user's post."""
        other_user = UserFactory()
        post = PostFactory(author=other_user)
        
        data = {
            'content': 'Hacked content'
        }
        
        url = reverse('posts:detail', kwargs={'pk': post.id})
        response = authenticated_client.patch(url, data)
        
        assert response.status_code == status.HTTP_403_FORBIDDEN
    
    def test_delete_own_post(self, authenticated_client, user):
        """Test deleting own post."""
        post = PostFactory(author=user)
        
        url = reverse('posts:detail', kwargs={'pk': post.id})
        response = authenticated_client.delete(url)
        
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert not Post.objects.filter(id=post.id).exists()
    
    def test_delete_other_user_post(self, authenticated_client):
        """Test deleting another user's post."""
        other_user = UserFactory()
        post = PostFactory(author=other_user)
        
        url = reverse('posts:detail', kwargs={'pk': post.id})
        response = authenticated_client.delete(url)
        
        assert response.status_code == status.HTTP_403_FORBIDDEN
