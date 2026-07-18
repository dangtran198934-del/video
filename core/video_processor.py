"""
Video processor - high-level video processing logic.
"""

import os
import logging
from pathlib import Path
from typing import Optional, Callable

from core.ffmpeg_handler import FFmpegHandler
from config import Resolution, ConversionSettings

logger = logging.getLogger(__name__)


class VideoProcessor:
    """High-level video processing class."""
    
    def __init__(self):
        """Initialize video processor."""
        self.ffmpeg = FFmpegHandler()
    
    def process_video(
        self,
        input_path: str,
        output_path: str,
        settings: ConversionSettings,
        progress_callback: Optional[Callable] = None
    ) -> bool:
        """
        Process a single video file.
        """
        # Validate input
        if not os.path.exists(input_path):
            logger.error(f"Input file not found: {input_path}")
            return False
        
        # Create output directory if needed
        output_dir = os.path.dirname(output_path)
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)
        
        logger.info(f"Processing: {Path(input_path).name}")
        logger.info(f"Resolution: {settings.resolution.value}")
        
        # Calculate dimensions
        target_width, target_height = settings.resolution.value
        
        # Process video
        success = self.ffmpeg.convert_video(
            input_path=input_path,
            output_path=output_path,
            target_width=target_width,
            target_height=target_height,
            blur=settings.blur_effect,
            blur_strength=settings.blur_strength,
            use_black_bg=settings.use_black_background,
            watermark_path=settings.watermark_path if settings.add_watermark else None,
            watermark_pos=settings.watermark_position,
            watermark_scale=settings.watermark_scale,
            trim_start=settings.trim_start,
            trim_end=settings.trim_end,
            progress_callback=progress_callback
        )
        
        if success:
            logger.info(f"✓ Successfully saved to: {output_path}")
        else:
            logger.error(f"✗ Conversion failed for: {input_path}")
        
        return success
    
    def validate_video(self, file_path: str) -> bool:
        """Check if file is a valid video."""
        if not os.path.exists(file_path):
            return False
        
        ext = Path(file_path).suffix.lower()
        video_formats = ('.mp4', '.avi', '.mov', '.mkv', '.flv', '.wmv', '.webm', '.3gp')
        return ext in video_formats
