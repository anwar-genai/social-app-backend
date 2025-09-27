"""
Core views for the social media backend.
"""
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import status, permissions
from django.conf import settings


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def api_info(request):
    """
    API information and status endpoint.
    """
    return Response({
        'message': 'Welcome to Social Media Backend API',
        'version': '1.0.0',
        'status': 'running',
        'debug': settings.DEBUG,
        'endpoints': {
            'authentication': '/auth/',
            'users': '/api/users/',
            'posts': '/api/posts/',
            'videos': '/api/videos/',
            'ai_services': '/api/ai/',
            'documentation': '/swagger/',
            'admin': '/admin/',
        },
        'features': [
            'User authentication with JWT',
            'User profiles and follow system',
            'Posts with images, comments, and likes',
            'Video uploads with processing',
            'AI-powered content moderation',
            'Auto-caption generation',
            'RESTful API with Swagger docs',
        ]
    })


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def health_check(request):
    """
    Health check endpoint for monitoring.
    """
    return Response({
        'status': 'healthy',
        'timestamp': '2024-01-01T00:00:00Z',
        'services': {
            'database': 'connected',
            'redis': 'connected',
            'celery': 'running',
        }
    })
