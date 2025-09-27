"""
Views for AI services.
"""
from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from django.contrib.auth import get_user_model
from django.db.models import Q, Sum
from django.utils import timezone
from .models import ContentModeration, AutoCaption, AIUsageLog
from .services import OpenAIService, ContentAnalysisService
from .serializers import (
    ContentModerationSerializer, AutoCaptionSerializer, AIUsageLogSerializer
)

User = get_user_model()


class ContentModerationView(APIView):
    """
    View to moderate content using AI.
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        """
        Moderate content.
        """
        content = request.data.get('content')
        content_type = request.data.get('content_type')
        content_id = request.data.get('content_id')
        
        if not all([content, content_type, content_id]):
            return Response(
                {'error': 'content, content_type, and content_id are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        ai_service = OpenAIService()
        result = ai_service.moderate_content(
            content=content,
            content_type=content_type,
            content_id=content_id,
            author_id=request.user.id
        )
        
        return Response(result)


class AutoCaptionView(APIView):
    """
    View to generate auto captions for videos.
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        """
        Generate captions for a video.
        """
        video_id = request.data.get('video_id')
        language = request.data.get('language', 'en')
        
        if not video_id:
            return Response(
                {'error': 'video_id is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        ai_service = OpenAIService()
        result = ai_service.generate_caption(
            video_id=video_id,
            language=language
        )
        
        return Response(result)


class ContentAnalysisView(APIView):
    """
    View for general content analysis.
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        """
        Analyze content sentiment and extract keywords.
        """
        content = request.data.get('content')
        
        if not content:
            return Response(
                {'error': 'content is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        analysis_service = ContentAnalysisService()
        
        # Analyze sentiment
        sentiment_result = analysis_service.analyze_sentiment(content)
        
        # Extract keywords
        keywords = analysis_service.extract_keywords(content)
        
        return Response({
            'sentiment': sentiment_result,
            'keywords': keywords
        })


class ModerationStatusView(generics.RetrieveAPIView):
    """
    View to check moderation status of content.
    """
    serializer_class = ContentModerationSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        content_type = self.kwargs.get('content_type')
        content_id = self.kwargs.get('content_id')
        
        try:
            return ContentModeration.objects.get(
                content_type=content_type,
                content_id=content_id
            )
        except ContentModeration.DoesNotExist:
            return None


class CaptionStatusView(generics.RetrieveAPIView):
    """
    View to check caption generation status.
    """
    serializer_class = AutoCaptionSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        video_id = self.kwargs.get('video_id')
        
        try:
            return AutoCaption.objects.get(video_id=video_id)
        except AutoCaption.DoesNotExist:
            return None


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def ai_usage_stats(request):
    """
    Get AI service usage statistics for the user.
    """
    user = request.user
    
    stats = {
        'total_requests': AIUsageLog.objects.filter(user=user).count(),
        'successful_requests': AIUsageLog.objects.filter(user=user, success=True).count(),
        'failed_requests': AIUsageLog.objects.filter(user=user, success=False).count(),
        'total_tokens': AIUsageLog.objects.filter(user=user).aggregate(
            total=Sum('tokens_used')
        )['total'] or 0,
        'total_cost': AIUsageLog.objects.filter(user=user).aggregate(
            total=Sum('cost')
        )['total'] or 0,
        'services_used': list(AIUsageLog.objects.filter(user=user).values_list(
            'service', flat=True
        ).distinct()),
    }
    
    return Response(stats)


@api_view(['GET'])
@permission_classes([permissions.IsAdminUser])
def moderation_queue(request):
    """
    Get content flagged for manual review (staff only).
    """
    flagged_content = ContentModeration.objects.filter(
        status='flagged'
    ).select_related('author').order_by('-created_at')
    
    serializer = ContentModerationSerializer(flagged_content, many=True)
    return Response(serializer.data)


@api_view(['POST'])
@permission_classes([permissions.IsAdminUser])
def review_moderation(request, moderation_id):
    """
    Review and approve/reject flagged content (staff only).
    """
    try:
        moderation = ContentModeration.objects.get(id=moderation_id)
    except ContentModeration.DoesNotExist:
        return Response(
            {'error': 'Moderation record not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    action = request.data.get('action')  # 'approve' or 'reject'
    notes = request.data.get('notes', '')
    
    if action not in ['approve', 'reject']:
        return Response(
            {'error': 'action must be "approve" or "reject"'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    moderation.status = 'approved' if action == 'approve' else 'rejected'
    moderation.reviewed_by = request.user
    moderation.review_notes = notes
    moderation.reviewed_at = timezone.now()
    moderation.save()
    
    return Response({
        'message': f'Content {action}d successfully',
        'status': moderation.status
    })
