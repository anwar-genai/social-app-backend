"""
Models for the posts app.
"""
from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import FileExtensionValidator

User = get_user_model()


class Post(models.Model):
    """
    Model for user posts with text content and optional images.
    """
    VISIBILITY_CHOICES = [
        ('public', 'Public'),
        ('friends', 'Friends Only'),
        ('private', 'Private'),
    ]
    
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='posts'
    )
    content = models.TextField(max_length=5000)
    visibility = models.CharField(
        max_length=10,
        choices=VISIBILITY_CHOICES,
        default='public'
    )
    likes_count = models.PositiveIntegerField(default=0)
    comments_count = models.PositiveIntegerField(default=0)
    shares_count = models.PositiveIntegerField(default=0)
    is_edited = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Post'
        verbose_name_plural = 'Posts'
        db_table = 'posts'
        ordering = ['-created_at']
    
    def __str__(self):
        return f'{self.author.username}: {self.content[:50]}...'


class PostImage(models.Model):
    """
    Model for images attached to posts.
    """
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name='images'
    )
    image = models.ImageField(
        upload_to='posts/images/',
        validators=[
            FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png', 'gif', 'webp'])
        ]
    )
    caption = models.CharField(max_length=200, blank=True)
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Post Image'
        verbose_name_plural = 'Post Images'
        db_table = 'post_images'
        ordering = ['order', 'created_at']
    
    def __str__(self):
        return f'Image for post {self.post.id}'


class PostLike(models.Model):
    """
    Model for post likes.
    """
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='post_likes'
    )
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name='likes'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Post Like'
        verbose_name_plural = 'Post Likes'
        db_table = 'post_likes'
        unique_together = ('user', 'post')
    
    def __str__(self):
        return f'{self.user.username} likes post {self.post.id}'
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Update likes count
        self.post.likes_count = self.post.likes.count()
        self.post.save(update_fields=['likes_count'])
    
    def delete(self, *args, **kwargs):
        super().delete(*args, **kwargs)
        # Update likes count
        self.post.likes_count = self.post.likes.count()
        self.post.save(update_fields=['likes_count'])


class Comment(models.Model):
    """
    Model for post comments.
    """
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name='comments'
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='comments'
    )
    content = models.TextField(max_length=1000)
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
        verbose_name = 'Comment'
        verbose_name_plural = 'Comments'
        db_table = 'comments'
        ordering = ['-created_at']
    
    def __str__(self):
        return f'{self.author.username}: {self.content[:50]}...'
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Update comments count on post
        self.post.comments_count = self.post.comments.count()
        self.post.save(update_fields=['comments_count'])
    
    def delete(self, *args, **kwargs):
        post = self.post
        super().delete(*args, **kwargs)
        # Update comments count on post
        post.comments_count = post.comments.count()
        post.save(update_fields=['comments_count'])


class CommentLike(models.Model):
    """
    Model for comment likes.
    """
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='comment_likes'
    )
    comment = models.ForeignKey(
        Comment,
        on_delete=models.CASCADE,
        related_name='likes'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Comment Like'
        verbose_name_plural = 'Comment Likes'
        db_table = 'comment_likes'
        unique_together = ('user', 'comment')
    
    def __str__(self):
        return f'{self.user.username} likes comment {self.comment.id}'
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Update likes count
        self.comment.likes_count = self.comment.likes.count()
        self.comment.save(update_fields=['likes_count'])
    
    def delete(self, *args, **kwargs):
        super().delete(*args, **kwargs)
        # Update likes count
        self.comment.likes_count = self.comment.likes.count()
        self.comment.save(update_fields=['likes_count'])
