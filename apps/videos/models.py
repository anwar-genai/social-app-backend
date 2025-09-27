"""
Models for the videos app.
"""
from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import FileExtensionValidator, MaxValueValidator, MinValueValidator

User = get_user_model()


class Video(models.Model):
    """
    Model for user uploaded videos with metadata.
    """
    STATUS_CHOICES = [
        ('uploading', 'Uploading'),
        ('processing', 'Processing'),
        ('ready', 'Ready'),
        ('failed', 'Failed'),
        ('deleted', 'Deleted'),
    ]
    
    VISIBILITY_CHOICES = [
        ('public', 'Public'),
        ('friends', 'Friends Only'),
        ('private', 'Private'),
    ]
    
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='videos'
    )
    title = models.CharField(max_length=200)
    description = models.TextField(max_length=2000, blank=True)
    video_file = models.FileField(
        upload_to='videos/',
        validators=[
            FileExtensionValidator(allowed_extensions=['mp4', 'avi', 'mov', 'wmv', 'flv', 'webm'])
        ]
    )
    thumbnail = models.ImageField(
        upload_to='videos/thumbnails/',
        blank=True,
        null=True,
        help_text='Video thumbnail image'
    )
    
    # Video metadata
    duration = models.DurationField(null=True, blank=True, help_text='Video duration')
    file_size = models.BigIntegerField(null=True, blank=True, help_text='File size in bytes')
    resolution_width = models.PositiveIntegerField(null=True, blank=True)
    resolution_height = models.PositiveIntegerField(null=True, blank=True)
    fps = models.FloatField(
        null=True, 
        blank=True, 
        validators=[MinValueValidator(1.0), MaxValueValidator(120.0)],
        help_text='Frames per second'
    )
    bitrate = models.PositiveIntegerField(null=True, blank=True, help_text='Bitrate in kbps')
    
    # Processing status
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='uploading'
    )
    processed = models.BooleanField(default=False)
    processing_started_at = models.DateTimeField(null=True, blank=True)
    processing_completed_at = models.DateTimeField(null=True, blank=True)
    processing_error = models.TextField(blank=True, help_text='Error message if processing failed')
    
    # Visibility and engagement
    visibility = models.CharField(
        max_length=10,
        choices=VISIBILITY_CHOICES,
        default='public'
    )
    views_count = models.PositiveIntegerField(default=0)
    likes_count = models.PositiveIntegerField(default=0)
    comments_count = models.PositiveIntegerField(default=0)
    shares_count = models.PositiveIntegerField(default=0)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Video'
        verbose_name_plural = 'Videos'
        db_table = 'videos'
        ordering = ['-created_at']
    
    def __str__(self):
        return f'{self.title} by {self.author.username}'


class VideoLike(models.Model):
    """
    Model for video likes.
    """
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='video_likes'
    )
    video = models.ForeignKey(
        Video,
        on_delete=models.CASCADE,
        related_name='likes'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Video Like'
        verbose_name_plural = 'Video Likes'
        db_table = 'video_likes'
        unique_together = ('user', 'video')
    
    def __str__(self):
        return f'{self.user.username} likes video {self.video.id}'
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Update likes count
        self.video.likes_count = self.video.likes.count()
        self.video.save(update_fields=['likes_count'])
    
    def delete(self, *args, **kwargs):
        super().delete(*args, **kwargs)
        # Update likes count
        self.video.likes_count = self.video.likes.count()
        self.video.save(update_fields=['likes_count'])


class VideoComment(models.Model):
    """
    Model for video comments.
    """
    video = models.ForeignKey(
        Video,
        on_delete=models.CASCADE,
        related_name='comments'
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='video_comments'
    )
    content = models.TextField(max_length=1000)
    timestamp = models.DurationField(
        null=True, 
        blank=True, 
        help_text='Timestamp in video where comment was made'
    )
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='replies'
    )
    likes_count = models.PositiveIntegerField(default=0)
    is_edited = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Video Comment'
        verbose_name_plural = 'Video Comments'
        db_table = 'video_comments'
        ordering = ['-created_at']
    
    def __str__(self):
        return f'{self.author.username}: {self.content[:50]}...'
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Update comments count on video
        self.video.comments_count = self.video.comments.count()
        self.video.save(update_fields=['comments_count'])
    
    def delete(self, *args, **kwargs):
        video = self.video
        super().delete(*args, **kwargs)
        # Update comments count on video
        video.comments_count = video.comments.count()
        video.save(update_fields=['comments_count'])


class VideoView(models.Model):
    """
    Model to track video views.
    """
    video = models.ForeignKey(
        Video,
        on_delete=models.CASCADE,
        related_name='views'
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='video_views',
        null=True,
        blank=True
    )
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    watch_time = models.DurationField(
        null=True, 
        blank=True, 
        help_text='How long the user watched the video'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Video View'
        verbose_name_plural = 'Video Views'
        db_table = 'video_views'
        ordering = ['-created_at']
    
    def __str__(self):
        return f'View of {self.video.title} at {self.created_at}'
