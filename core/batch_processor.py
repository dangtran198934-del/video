"""
Batch processor - handles batch video processing.
"""

import os
import logging
from pathlib import Path
from typing import List, Optional, Callable

from core.video_processor import VideoProcessor
from config import ConversionSettings

logger = logging.getLogger(__name__)


class BatchProcessor:
    """Process multiple videos in batch."""
    
    def __init__(self):
        """Initialize batch processor."""
        self.video_processor = VideoProcessor()
        self.is_running = False
    
    def get_videos_from_directory(self, directory: str) -> List[str]:
        """Get all video files from directory."""
        video_formats = ('.mp4', '.avi', '.mov', '.mkv', '.flv', '.wmv', '.webm', '.3gp')
        videos = []
        
        if not os.path.isdir(directory):
            logger.error(f"Directory not found: {directory}")
            return videos
        
        for item in os.listdir(directory):
            if item.startswith('.'):
                continue
            
            item_path = os.path.join(directory, item)
            
            if os.path.isfile(item_path):
                ext = Path(item_path).suffix.lower()
                if ext in video_formats:
                    videos.append(item_path)
        
        return sorted(videos)
    
    def process_batch(
        self,
        input_directory: str,
        output_directory: str,
        settings: ConversionSettings,
        progress_callback: Optional[Callable] = None,
        item_callback: Optional[Callable] = None
    ) -> dict:
        """
        Process all videos in a directory.
        """
        self.is_running = True
        results = {
            'total': 0,
            'successful': 0,
            'failed': 0,
            'errors': []
        }
        
        # Get video list
        videos = self.get_videos_from_directory(input_directory)
        if not videos:
            logger.warning(f"No videos found in: {input_directory}")
            self.is_running = False
            return results
        
        total_videos = len(videos)
        results['total'] = total_videos
        
        logger.info(f"Starting batch processing: {total_videos} video(s)")
        
        # Create output directory
        os.makedirs(output_directory, exist_ok=True)
        
        # Process each video
        for idx, video_path in enumerate(videos, 1):
            if not self.is_running:
                logger.info("Batch processing cancelled")
                break
            
            video_name = Path(video_path).stem
            output_name = f"{video_name}_vertical.mp4"
            output_path = os.path.join(output_directory, output_name)
            
            logger.info(f"[{idx}/{total_videos}] Processing: {video_name}")
            
            try:
                success = self.video_processor.process_video(
                    input_path=video_path,
                    output_path=output_path,
                    settings=settings,
                    progress_callback=progress_callback
                )
                
                if success:
                    results['successful'] += 1
                    logger.info(f"✓ [{idx}/{total_videos}] Complete")
                else:
                    results['failed'] += 1
                    results['errors'].append(f"Conversion failed: {video_name}")
            
            except Exception as e:
                results['failed'] += 1
                results['errors'].append(f"Error: {video_name} - {str(e)}")
                logger.error(f"Error: {e}")
            
            # Call item callback
            if item_callback:
                item_callback(idx, total_videos)
        
        self.is_running = False
        logger.info(f"Batch completed: {results['successful']} successful, {results['failed']} failed")
        return results
    
    def stop(self):
        """Stop batch processing."""
        self.is_running = False
