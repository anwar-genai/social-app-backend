"""
Tests for users app.
"""
import pytest
from django.urls import reverse
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from apps.users.models import UserProfile, Follow
from .conftest import UserFactory

User = get_user_model()


@pytest.mark.django_db
class TestUserRegistration:
    """Test user registration functionality."""
    
    def test_user_registration_success(self, api_client):
        """Test successful user registration."""
        data = {
            'email': 'newuser@example.com',
            'username': 'newuser',
            'first_name': 'New',
            'last_name': 'User',
            'password': 'testpass123',
            'password_confirm': 'testpass123'
        }
        
        url = reverse('djoser:user-list')
        response = api_client.post(url, data)
        
        assert response.status_code == status.HTTP_201_CREATED
        assert User.objects.filter(email='newuser@example.com').exists()
        
        # Check if user profile was created
        user = User.objects.get(email='newuser@example.com')
        assert hasattr(user, 'profile')
    
    def test_user_registration_password_mismatch(self, api_client):
        """Test user registration with password mismatch."""
        data = {
            'email': 'newuser@example.com',
            'username': 'newuser',
            'password': 'testpass123',
            'password_confirm': 'differentpass'
        }
        
        url = reverse('djoser:user-list')
        response = api_client.post(url, data)
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'Passwords don\'t match' in str(response.data)
    
    def test_user_registration_duplicate_email(self, api_client, user):
        """Test user registration with duplicate email."""
        data = {
            'email': user.email,
            'username': 'differentuser',
            'password': 'testpass123',
            'password_confirm': 'testpass123'
        }
        
        url = reverse('djoser:user-list')
        response = api_client.post(url, data)
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
class TestUserProfile:
    """Test user profile functionality."""
    
    def test_get_user_profile(self, authenticated_client, user, user_profile):
        """Test retrieving user profile."""
        url = reverse('users:profile')
        response = authenticated_client.get(url)
        
        assert response.status_code == status.HTTP_200_OK
        assert response.data['bio'] == user_profile.bio
    
    def test_update_user_profile(self, authenticated_client, user, user_profile):
        """Test updating user profile."""
        data = {
            'bio': 'Updated bio',
            'location': 'New York',
            'privacy_level': 'friends'
        }
        
        url = reverse('users:profile')
        response = authenticated_client.patch(url, data)
        
        assert response.status_code == status.HTTP_200_OK
        user_profile.refresh_from_db()
        assert user_profile.bio == 'Updated bio'
        assert user_profile.location == 'New York'
        assert user_profile.privacy_level == 'friends'
    
    def test_get_user_detail(self, api_client, user):
        """Test retrieving user details by username."""
        url = reverse('users:detail', kwargs={'username': user.username})
        response = api_client.get(url)
        
        assert response.status_code == status.HTTP_200_OK
        assert response.data['username'] == user.username
        assert response.data['email'] == user.email


@pytest.mark.django_db
class TestUserSearch:
    """Test user search functionality."""
    
    def test_search_users_by_username(self, authenticated_client):
        """Test searching users by username."""
        user1 = UserFactory(username='john_doe')
        user2 = UserFactory(username='jane_doe')
        user3 = UserFactory(username='bob_smith')
        
        url = reverse('users:search')
        response = authenticated_client.get(url, {'q': 'doe'})
        
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 2
        usernames = [user['username'] for user in response.data]
        assert 'john_doe' in usernames
        assert 'jane_doe' in usernames
        assert 'bob_smith' not in usernames
    
    def test_search_users_by_email(self, authenticated_client):
        """Test searching users by email."""
        user1 = UserFactory(email='john@example.com')
        user2 = UserFactory(email='jane@example.com')
        
        url = reverse('users:search')
        response = authenticated_client.get(url, {'q': 'john@example.com'})
        
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]['email'] == 'john@example.com'


@pytest.mark.django_db
class TestFollowSystem:
    """Test follow system functionality."""
    
    def test_follow_user(self, authenticated_client, user):
        """Test following a user."""
        target_user = UserFactory()
        
        url = reverse('users:follow')
        data = {'user_id': target_user.id}
        response = authenticated_client.post(url, data)
        
        assert response.status_code == status.HTTP_201_CREATED
        assert Follow.objects.filter(
            follower=user,
            following=target_user
        ).exists()
        
        # Check follower/following counts
        target_user.profile.refresh_from_db()
        user.profile.refresh_from_db()
        assert target_user.profile.followers_count == 1
        assert user.profile.following_count == 1
    
    def test_unfollow_user(self, authenticated_client, user):
        """Test unfollowing a user."""
        target_user = UserFactory()
        Follow.objects.create(follower=user, following=target_user)
        
        url = reverse('users:follow')
        data = {'user_id': target_user.id}
        response = authenticated_client.delete(url, data)
        
        assert response.status_code == status.HTTP_200_OK
        assert not Follow.objects.filter(
            follower=user,
            following=target_user
        ).exists()
    
    def test_follow_self_validation(self, authenticated_client, user):
        """Test that users cannot follow themselves."""
        url = reverse('users:follow')
        data = {'user_id': user.id}
        response = authenticated_client.post(url, data)
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'Cannot follow yourself' in str(response.data)
    
    def test_get_followers_list(self, authenticated_client, user):
        """Test getting list of followers."""
        follower1 = UserFactory()
        follower2 = UserFactory()
        Follow.objects.create(follower=follower1, following=user)
        Follow.objects.create(follower=follower2, following=user)
        
        url = reverse('users:followers', kwargs={'user_id': user.id})
        response = authenticated_client.get(url)
        
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 2
    
    def test_get_following_list(self, authenticated_client, user):
        """Test getting list of following."""
        following1 = UserFactory()
        following2 = UserFactory()
        Follow.objects.create(follower=user, following=following1)
        Follow.objects.create(follower=user, following=following2)
        
        url = reverse('users:followers', kwargs={'user_id': user.id})
        response = authenticated_client.get(url, {'type': 'following'})
        
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 2


@pytest.mark.django_db
class TestUserStats:
    """Test user statistics functionality."""
    
    def test_get_user_stats(self, authenticated_client, user):
        """Test getting user statistics."""
        from apps.posts.models import Post, PostLike
        
        # Create some posts and likes for the user
        post1 = Post.objects.create(author=user, content='Test post 1')
        post2 = Post.objects.create(author=user, content='Test post 2')
        
        # Create likes for the posts
        liker1 = UserFactory()
        liker2 = UserFactory()
        PostLike.objects.create(user=liker1, post=post1)
        PostLike.objects.create(user=liker2, post=post1)
        PostLike.objects.create(user=liker1, post=post2)
        
        url = reverse('users:stats')
        response = authenticated_client.get(url)
        
        assert response.status_code == status.HTTP_200_OK
        assert response.data['posts_count'] == 2
        assert response.data['total_likes_received'] == 3
