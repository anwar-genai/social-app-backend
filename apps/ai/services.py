"""
AI service integrations for content moderation and auto-caption generation.
"""
import os
import json
import requests
from typing import Dict, List, Optional, Tuple
from django.conf import settings
from django.utils import timezone
from .models import ContentModeration, AutoCaption, AIUsageLog


class OpenAIService:
    """
    Service for OpenAI API integration.
    """
    
    def __init__(self):
        self.api_key = settings.OPENAI_API_KEY
        self.base_url = "https://api.openai.com/v1"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
    
    def moderate_content(self, content: str, content_type: str, content_id: int, author_id: int) -> Dict:
        """
        Moderate content using OpenAI's moderation API.
        """
        if not settings.AI_MODERATION_ENABLED or not self.api_key:
            return self._default_moderation_result()
        
        try:
            response = requests.post(
                f"{self.base_url}/moderations",
                headers=self.headers,
                json={"input": content}
            )
            response.raise_for_status()
            
            data = response.json()
            result = data["results"][0]
            
            # Extract moderation results
            moderation_result = {
                'flagged': result['flagged'],
                'categories': result['categories'],
                'category_scores': result['category_scores']
            }
            
            # Save to database
            moderation, created = ContentModeration.objects.get_or_create(
                content_type=content_type,
                content_id=content_id,
                defaults={
                    'author_id': author_id,
                    'status': 'flagged' if result['flagged'] else 'approved',
                    'inappropriate_content': result['categories'].get('sexual', False) or result['categories'].get('sexual/minors', False),
                    'hate_speech': result['categories'].get('hate', False),
                    'violence': result['categories'].get('violence', False),
                    'adult_content': result['categories'].get('sexual', False),
                    'toxicity_score': max(result['category_scores'].values()),
                    'categories': list(result['categories'].keys()),
                }
            )
            
            # Log usage
            self._log_usage(
                user_id=author_id,
                service='moderation',
                content_type=content_type,
                content_id=content_id,
                success=True,
                tokens_used=len(content.split())  # Rough estimate
            )
            
            return moderation_result
            
        except Exception as e:
            # Log error
            self._log_usage(
                user_id=author_id,
                service='moderation',
                content_type=content_type,
                content_id=content_id,
                success=False,
                error_message=str(e)
            )
            
            return self._default_moderation_result()
    
    def generate_caption(self, video_id: int, language: str = 'en') -> Dict:
        """
        Generate captions for a video using OpenAI's Whisper API.
        """
        if not settings.AI_CAPTION_GENERATION_ENABLED or not self.api_key:
            return {'success': False, 'error': 'Caption generation not enabled'}
        
        try:
            from apps.videos.models import Video
            video = Video.objects.get(id=video_id)
            
            # Create auto caption record
            auto_caption, created = AutoCaption.objects.get_or_create(
                video=video,
                defaults={
                    'status': 'processing',
                    'language': language
                }
            )
            
            # For demo purposes, we'll simulate caption generation
            # In production, you would upload the video file to OpenAI's Whisper API
            captions = self._simulate_caption_generation()
            
            auto_caption.status = 'completed'
            auto_caption.captions = captions
            auto_caption.full_transcript = ' '.join([cap['text'] for cap in captions])
            auto_caption.confidence_score = 0.95
            auto_caption.save()
            
            # Log usage
            self._log_usage(
                user_id=video.author_id,
                service='caption',
                content_type='video',
                content_id=video_id,
                success=True,
                tokens_used=len(auto_caption.full_transcript.split())
            )
            
            return {
                'success': True,
                'captions': captions,
                'transcript': auto_caption.full_transcript
            }
            
        except Exception as e:
            # Update auto caption status
            try:
                auto_caption = AutoCaption.objects.get(video_id=video_id)
                auto_caption.status = 'failed'
                auto_caption.error_message = str(e)
                auto_caption.save()
            except:
                pass
            
            # Log error
            self._log_usage(
                user_id=video.author_id if 'video' in locals() else None,
                service='caption',
                content_type='video',
                content_id=video_id,
                success=False,
                error_message=str(e)
            )
            
            return {'success': False, 'error': str(e)}
    
    def _default_moderation_result(self) -> Dict:
        """
        Return default moderation result when AI is disabled.
        """
        return {
            'flagged': False,
            'categories': {},
            'category_scores': {}
        }
    
    def _simulate_caption_generation(self) -> List[Dict]:
        """
        Simulate caption generation for demo purposes.
        """
        return [
            {
                'start': 0.0,
                'end': 3.0,
                'text': 'Welcome to our social media platform'
            },
            {
                'start': 3.0,
                'end': 6.0,
                'text': 'where you can share your thoughts and ideas'
            },
            {
                'start': 6.0,
                'end': 9.0,
                'text': 'with friends and the community'
            }
        ]
    
    def _log_usage(self, user_id: int, service: str, content_type: str, 
                   content_id: int, success: bool = True, tokens_used: int = 0, 
                   error_message: str = ''):
        """
        Log AI service usage.
        """
        AIUsageLog.objects.create(
            user_id=user_id,
            service=service,
            content_type=content_type,
            content_id=content_id,
            success=success,
            tokens_used=tokens_used,
            error_message=error_message
        )


class ContentAnalysisService:
    """
    Service for general content analysis.
    """
    
    def __init__(self):
        self.openai_service = OpenAIService()
    
    def analyze_sentiment(self, content: str) -> Dict:
        """
        Analyze sentiment of content.
        """
        if not settings.AI_MODERATION_ENABLED or not settings.OPENAI_API_KEY:
            return {'sentiment': 'neutral', 'score': 0.0}
        
        try:
            prompt = f"Analyze the sentiment of this text and return only a JSON object with 'sentiment' (positive/negative/neutral) and 'score' (-1 to 1): {content}"
            
            response = requests.post(
                f"{self.openai_service.base_url}/chat/completions",
                headers=self.openai_service.headers,
                json={
                    "model": "gpt-3.5-turbo",
                    "messages": [{"role": "user", "content": prompt}],
                    "max_tokens": 100,
                    "temperature": 0.1
                }
            )
            response.raise_for_status()
            
            data = response.json()
            result = json.loads(data["choices"][0]["message"]["content"])
            
            return result
            
        except Exception as e:
            return {'sentiment': 'neutral', 'score': 0.0, 'error': str(e)}
    
    def extract_keywords(self, content: str) -> List[str]:
        """
        Extract keywords from content.
        """
        # Simple keyword extraction (in production, use more sophisticated methods)
        words = content.lower().split()
        
        # Remove common stop words
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should'}
        
        keywords = [word for word in words if word not in stop_words and len(word) > 2]
        
        # Count frequency and return top keywords
        from collections import Counter
        keyword_counts = Counter(keywords)
        
        return [word for word, count in keyword_counts.most_common(10)]
