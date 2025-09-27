"""
Celery tasks for video processing.
"""
from celery import shared_task
from django.conf import settings
from django.utils import timezone
from datetime import timedelta
import os
import subprocess
import json
from .models import Video


@shared_task(bind=True)
def process_video(self, video_id):
    """
    Process uploaded video file.
    
    This task extracts video metadata and generates thumbnail.
    In a real implementation, this would:
    - Extract video metadata (duration, resolution, fps, bitrate)
    - Generate thumbnail from first frame
    - Create multiple quality versions
    - Upload to CDN if configured
    """
    try:
        video = Video.objects.get(id=video_id)
        video.status = 'processing'
        video.processing_started_at = timezone.now()
        video.save()
        
        video_path = video.video_file.path
        
        # Extract video metadata using ffprobe
        metadata = extract_video_metadata(video_path)
        
        # Update video with metadata
        video.duration = metadata.get('duration')
        video.resolution_width = metadata.get('width')
        video.resolution_height = metadata.get('height')
        video.fps = metadata.get('fps')
        video.bitrate = metadata.get('bitrate')
        video.file_size = os.path.getsize(video_path)
        
        # Generate thumbnail
        thumbnail_path = generate_thumbnail(video_path, video.id)
        if thumbnail_path and os.path.exists(thumbnail_path):
            video.thumbnail.name = f'videos/thumbnails/{video.id}_thumb.jpg'
        
        # Mark as processed
        video.status = 'ready'
        video.processed = True
        video.processing_completed_at = timezone.now()
        video.save()
        
        return f'Video {video_id} processed successfully'
        
    except Video.DoesNotExist:
        return f'Video {video_id} not found'
    except Exception as exc:
        # Update video status to failed
        try:
            video = Video.objects.get(id=video_id)
            video.status = 'failed'
            video.processing_error = str(exc)
            video.save()
        except:
            pass
        
        # Retry the task with exponential backoff
        raise self.retry(exc=exc, countdown=60, max_retries=3)


def extract_video_metadata(video_path):
    """
    Extract video metadata using ffprobe.
    """
    try:
        cmd = [
            'ffprobe',
            '-v', 'quiet',
            '-print_format', 'json',
            '-show_format',
            '-show_streams',
            video_path
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        data = json.loads(result.stdout)
        
        # Extract video stream
        video_stream = None
        for stream in data['streams']:
            if stream['codec_type'] == 'video':
                video_stream = stream
                break
        
        if not video_stream:
            return {}
        
        # Extract metadata
        metadata = {}
        
        # Duration
        if 'duration' in data['format']:
            duration_seconds = float(data['format']['duration'])
            metadata['duration'] = timedelta(seconds=duration_seconds)
        
        # Resolution and FPS
        if video_stream:
            metadata['width'] = video_stream.get('width')
            metadata['height'] = video_stream.get('height')
            
            # FPS calculation
            fps_str = video_stream.get('r_frame_rate', '0/1')
            if '/' in fps_str:
                num, den = fps_str.split('/')
                if int(den) > 0:
                    metadata['fps'] = float(num) / float(den)
        
        # Bitrate
        if 'bit_rate' in data['format']:
            metadata['bitrate'] = int(data['format']['bit_rate']) // 1000  # Convert to kbps
        
        return metadata
        
    except Exception as e:
        print(f"Error extracting metadata: {e}")
        return {}


def generate_thumbnail(video_path, video_id):
    """
    Generate thumbnail from video using ffmpeg.
    """
    try:
        thumbnail_path = f'media/videos/thumbnails/{video_id}_thumb.jpg'
        os.makedirs(os.path.dirname(thumbnail_path), exist_ok=True)
        
        cmd = [
            'ffmpeg',
            '-i', video_path,
            '-ss', '00:00:01',  # Seek to 1 second
            '-vframes', '1',
            '-q:v', '2',  # High quality
            thumbnail_path,
            '-y'  # Overwrite output file
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0 and os.path.exists(thumbnail_path):
            return thumbnail_path
        
        return None
        
    except Exception as e:
        print(f"Error generating thumbnail: {e}")
        return None


@shared_task
def cleanup_failed_videos():
    """
    Clean up videos that failed processing after a certain time.
    """
    from datetime import datetime, timedelta
    from django.utils import timezone
    
    cutoff_time = timezone.now() - timedelta(hours=24)
    
    failed_videos = Video.objects.filter(
        status='failed',
        processing_started_at__lt=cutoff_time
    )
    
    for video in failed_videos:
        # Delete the video file
        if video.video_file and os.path.exists(video.video_file.path):
            os.remove(video.video_file.path)
        
        # Delete the video record
        video.delete()
    
    return f'Cleaned up {failed_videos.count()} failed videos'


@shared_task
def generate_video_analytics():
    """
    Generate analytics for videos.
    """
    # This could include:
    # - Most watched videos
    # - User engagement metrics
    # - Popular content analysis
    pass
