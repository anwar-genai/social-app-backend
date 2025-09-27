"""
Models for AI services.
"""
from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class ContentModeration(models.Model):
    """
    Model to store content moderation results.
    """
    MODERATION_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('flagged', 'Flagged for Review'),
    ]
    
    CONTENT_TYPE_CHOICES = [
        ('post', 'Post'),
        ('comment', 'Comment'),
        ('video', 'Video'),
        ('image', 'Image'),
    ]
    
    content_type = models.CharField(max_length=20, choices=CONTENT_TYPE_CHOICES)
    content_id = models.PositiveIntegerField()
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='moderated_content'
    )
    
    # Moderation results
    status = models.CharField(
        max_length=20,
        choices=MODERATION_STATUS_CHOICES,
        default='pending'
    )
    toxicity_score = models.FloatField(null=True, blank=True, help_text='Toxicity score (0-1)')
    spam_score = models.FloatField(null=True, blank=True, help_text='Spam score (0-1)')
    inappropriate_content = models.BooleanField(default=False)
    hate_speech = models.BooleanField(default=False)
    violence = models.BooleanField(default=False)
    adult_content = models.BooleanField(default=False)
    
    # AI analysis details
    detected_language = models.CharField(max_length=10, blank=True)
    sentiment_score = models.FloatField(null=True, blank=True, help_text='Sentiment score (-1 to 1)')
    categories = models.JSONField(default=list, help_text='Content categories detected')
    keywords = models.JSONField(default=list, help_text='Extracted keywords')
    
    # Manual review
    reviewed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='moderation_reviews'
    )
    review_notes = models.TextField(blank=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Content Moderation'
        verbose_name_plural = 'Content Moderations'
        db_table = 'content_moderations'
        unique_together = ('content_type', 'content_id')
        ordering = ['-created_at']
    
    def __str__(self):
        return f'{self.content_type} {self.content_id} - {self.status}'


class AutoCaption(models.Model):
    """
    Model to store auto-generated captions for videos.
    """
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]
    
    video = models.ForeignKey(
        'videos.Video',
        on_delete=models.CASCADE,
        related_name='auto_captions'
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )
    
    # Caption data
    language = models.CharField(max_length=10, default='en')
    captions = models.JSONField(default=list, help_text='List of caption segments with timestamps')
    full_transcript = models.TextField(blank=True, help_text='Full transcript text')
    
    # Processing details
    confidence_score = models.FloatField(null=True, blank=True, help_text='Overall confidence score')
    processing_time = models.DurationField(null=True, blank=True)
    error_message = models.TextField(blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Auto Caption'
        verbose_name_plural = 'Auto Captions'
        db_table = 'auto_captions'
        ordering = ['-created_at']
    
    def __str__(self):
        return f'Auto caption for video {self.video.id}'


class AIUsageLog(models.Model):
    """
    Model to log AI service usage for analytics and billing.
    """
    SERVICE_CHOICES = [
        ('moderation', 'Content Moderation'),
        ('caption', 'Auto Caption Generation'),
        ('translation', 'Translation'),
        ('sentiment', 'Sentiment Analysis'),
        ('classification', 'Content Classification'),
    ]
    
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='ai_usage_logs'
    )
    service = models.CharField(max_length=20, choices=SERVICE_CHOICES)
    content_type = models.CharField(max_length=20)
    content_id = models.PositiveIntegerField()
    
    # Usage details
    tokens_used = models.PositiveIntegerField(default=0)
    processing_time = models.DurationField(null=True, blank=True)
    cost = models.DecimalField(max_digits=10, decimal_places=4, default=0)
    
    # Request details
    request_size = models.PositiveIntegerField(default=0, help_text='Request size in bytes')
    response_size = models.PositiveIntegerField(default=0, help_text='Response size in bytes')
    
    # Success/failure
    success = models.BooleanField(default=True)
    error_message = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'AI Usage Log'
        verbose_name_plural = 'AI Usage Logs'
        db_table = 'ai_usage_logs'
        ordering = ['-created_at']
    
    def __str__(self):
        return f'{self.user.username} - {self.service} - {self.created_at}'
