"""
User models for the social media application.
"""
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.validators import RegexValidator


class User(AbstractUser):
    """
    Custom User model extending Django's AbstractUser.
    Uses email as the primary identifier instead of username.
    """
    email = models.EmailField(unique=True)
    username = models.CharField(
        max_length=150,
        unique=True,
        validators=[RegexValidator(
            regex=r'^[\w.@+-]+$',
            message='Username can only contain letters, numbers, and @/./+/-/_ characters.'
        )]
    )
    first_name = models.CharField(max_length=150, blank=True)
    last_name = models.CharField(max_length=150, blank=True)
    date_joined = models.DateTimeField(auto_now_add=True)
    is_verified = models.BooleanField(default=False)
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']
    
    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        db_table = 'users'
    
    def __str__(self):
        return self.email


class UserProfile(models.Model):
    """
    Extended user profile information.
    """
    PRIVACY_CHOICES = [
        ('public', 'Public'),
        ('friends', 'Friends Only'),
        ('private', 'Private'),
    ]
    
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile'
    )
    bio = models.TextField(max_length=500, blank=True)
    avatar = models.ImageField(
        upload_to='avatars/',
        blank=True,
        null=True,
        help_text='Profile picture'
    )
    birth_date = models.DateField(blank=True, null=True)
    location = models.CharField(max_length=100, blank=True)
    website = models.URLField(blank=True)
    privacy_level = models.CharField(
        max_length=10,
        choices=PRIVACY_CHOICES,
        default='public'
    )
    followers_count = models.PositiveIntegerField(default=0)
    following_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'User Profile'
        verbose_name_plural = 'User Profiles'
        db_table = 'user_profiles'
    
    def __str__(self):
        return f'{self.user.username}\'s Profile'


class Follow(models.Model):
    """
    Model to track user follows/following relationships.
    """
    follower = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='following'
    )
    following = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='followers'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Follow'
        verbose_name_plural = 'Follows'
        db_table = 'follows'
        unique_together = ('follower', 'following')
    
    def __str__(self):
        return f'{self.follower.username} follows {self.following.username}'
    
    def save(self, *args, **kwargs):
        # Prevent self-following
        if self.follower == self.following:
            raise ValueError("Users cannot follow themselves.")
        
        super().save(*args, **kwargs)
        
        # Update follower/following counts
        self.follower.profile.following_count = self.follower.following.count()
        self.follower.profile.save(update_fields=['following_count'])
        
        self.following.profile.followers_count = self.following.followers.count()
        self.following.profile.save(update_fields=['followers_count'])
    
    def delete(self, *args, **kwargs):
        super().delete(*args, **kwargs)
        
        # Update follower/following counts
        self.follower.profile.following_count = self.follower.following.count()
        self.follower.profile.save(update_fields=['following_count'])
        
        self.following.profile.followers_count = self.following.followers.count()
        self.following.profile.save(update_fields=['followers_count'])
