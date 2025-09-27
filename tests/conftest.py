"""
Pytest configuration and fixtures.
"""
import pytest
import factory
from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from apps.users.models import UserProfile, Follow
from apps.posts.models import Post, PostImage, PostLike, Comment, CommentLike
from apps.videos.models import Video, VideoLike, VideoComment

User = get_user_model()


@pytest.fixture
def api_client():
    """Create API client for testing."""
    return APIClient()


@pytest.fixture
def user():
    """Create a test user."""
    return UserFactory()


@pytest.fixture
def authenticated_client(api_client, user):
    """Create an authenticated API client."""
    refresh = RefreshToken.for_user(user)
    api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
    return api_client


@pytest.fixture
def user_profile(user):
    """Create a user profile."""
    return UserProfile.objects.get_or_create(user=user)[0]


@pytest.fixture
def post(user):
    """Create a test post."""
    return PostFactory(author=user)


@pytest.fixture
def video(user):
    """Create a test video."""
    return VideoFactory(author=user)


class UserFactory(factory.django.DjangoModelFactory):
    """Factory for creating test users."""
    
    class Meta:
        model = User
    
    email = factory.Sequence(lambda n: f'user{n}@example.com')
    username = factory.Sequence(lambda n: f'user{n}')
    first_name = factory.Faker('first_name')
    last_name = factory.Faker('last_name')
    is_verified = True


class PostFactory(factory.django.DjangoModelFactory):
    """Factory for creating test posts."""
    
    class Meta:
        model = Post
    
    content = factory.Faker('text', max_nb_chars=500)
    author = factory.SubFactory(UserFactory)
    visibility = 'public'


class VideoFactory(factory.django.DjangoModelFactory):
    """Factory for creating test videos."""
    
    class Meta:
        model = Video
    
    title = factory.Faker('sentence', nb_words=4)
    description = factory.Faker('text', max_nb_chars=1000)
    author = factory.SubFactory(UserFactory)
    visibility = 'public'
    status = 'ready'


@pytest.mark.django_db
class BaseTestCase(TestCase):
    """Base test case with common setup."""
    
    def setUp(self):
        """Set up test data."""
        self.user1 = UserFactory()
        self.user2 = UserFactory()
        self.user_profile1 = UserProfile.objects.get_or_create(user=self.user1)[0]
        self.user_profile2 = UserProfile.objects.get_or_create(user=self.user2)[0]
        
        self.client = APIClient()
        refresh = RefreshToken.for_user(self.user1)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
