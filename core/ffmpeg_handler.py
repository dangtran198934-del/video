"""
FFmpeg handler - manages all FFmpeg operations for video processing.
"""

import subprocess
import os
import sys
from pathlib import Path
from typing import Optional, Callable
import logging

logger = logging.getLogger(__name__)


class FFmpegHandler:
    """Wrapper for FFmpeg operations."""
    
    def __init__(self, ffmpeg_path: str = 'ffmpeg'):
        """
        Initialize FFmpeg handler.
        
        Args:
            ffmpeg_path: Path to FFmpeg executable
        """
        self.ffmpeg_path = ffmpeg_path
        self._check_ffmpeg()
    
    def _check_ffmpeg(self):
        """Check if FFmpeg is installed and accessible."""
        try:
            subprocess.run([self.ffmpeg_path, '-version'], 
                         capture_output=True, 
                         timeout=5)
            logger.info("✓ FFmpeg is available")
        except FileNotFoundError:
            raise RuntimeError(
                "❌ FFmpeg not found. Please install FFmpeg:\n"
                "Windows: choco install ffmpeg\n"
                "macOS: brew install ffmpeg\n"
                "Linux: sudo apt install ffmpeg"
            )
    
    def get_video_duration(self, input_path: str) -> float:
        """Get video duration in seconds."""
        try:
            cmd = [
                self.ffmpeg_path, '-v', 'error', '-show_entries',
                'format=duration', '-of',
                'default=noprint_wrappers=1:nokey=1:noprint_sections=1',
                input_path
            ]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            return float(result.stdout.strip())
        except:
            return 0.0
    
    def convert_video(
        self,
        input_path: str,
        output_path: str,
        target_width: int,
        target_height: int,
        blur: bool = True,
        blur_strength: int = 25,
        use_black_bg: bool = False,
        watermark_path: Optional[str] = None,
        watermark_pos: str = 'bottom-right',
        watermark_scale: float = 0.15,
        trim_start: float = 0.0,
        trim_end: Optional[float] = None,
        progress_callback: Optional[Callable] = None
    ) -> bool:
        """
        Convert video from 16:9 to 9:16 with effects.
        """
        try:
            # Build FFmpeg filter complex
            filters = self._build_filter_complex(
                target_width, target_height, blur, blur_strength,
                use_black_bg, watermark_path, watermark_pos, watermark_scale
            )
            
            # Build FFmpeg command
            cmd = [self.ffmpeg_path, '-i', input_path]
            
            # Add trim if specified
            if trim_start > 0 or trim_end:
                trim_filter = f"trim=start={trim_start}"
                if trim_end:
                    trim_filter += f":end={trim_end}"
                if filters:
                    filters = f"{trim_filter},{filters}"
                else:
                    filters = trim_filter
            
            # Add filter complex
            if filters:
                cmd.extend(['-filter_complex', filters])
            
            # Add watermark input if specified
            if watermark_path and os.path.exists(watermark_path):
                cmd.insert(2, '-i')
                cmd.insert(3, watermark_path)
            
            # Add output options
            cmd.extend([
                '-c:v', 'libx264',
                '-preset', 'medium',
                '-crf', '23',
                '-c:a', 'aac',
                '-b:a', '128k',
                '-y',
                output_path
            ])
            
            logger.info(f"Running FFmpeg conversion...")
            return self._run_ffmpeg(cmd, progress_callback)
        
        except Exception as e:
            logger.error(f"Error during conversion: {e}")
            return False
    
    def _build_filter_complex(self,
        target_width: int,
        target_height: int,
        blur: bool,
        blur_strength: int,
        use_black_bg: bool,
        watermark_path: Optional[str],
        watermark_pos: str,
        watermark_scale: float
    ) -> str:
        """Build FFmpeg filter complex string."""
        
        if blur and not use_black_bg:
            # Blur background: scale video, blur it, then overlay original
            filter_str = (
                f"[0:v]scale={target_width}:{target_height}:force_original_aspect_ratio=decrease,"
                f"pad={target_width}:{target_height}:(ow-iw)/2:(oh-ih)/2,"
                f"boxblur={blur_strength}[bg];"
                f"[0:v]scale={target_width}:-1:force_original_aspect_ratio=decrease[fg];"
                f"[bg][fg]overlay=(W-w)/2:(H-h)/2[out];"
                f"[out]format=yuv420p"
            )
        elif use_black_bg:
            # Black background
            filter_str = (
                f"[0:v]scale={target_width}:-1:force_original_aspect_ratio=decrease,"
                f"pad={target_width}:{target_height}:(ow-iw)/2:(oh-ih)/2:black,"
                f"format=yuv420p"
            )
        else:
            # No effect, just scale
            filter_str = (
                f"[0:v]scale={target_width}:{target_height},"
                f"format=yuv420p"
            )
        
        # Add watermark if specified
        if watermark_path and os.path.exists(watermark_path):
            positions = {
                'top-left': '10:10',
                'top-right': f'W-w-10:10',
                'bottom-left': '10:H-h-10',
                'bottom-right': 'W-w-10:H-h-10'
            }
            pos_str = positions.get(watermark_pos, positions['bottom-right'])
            
            filter_str += (
                f";"
                f"[1:v]scale=iw*{watermark_scale}:ih*{watermark_scale}[wm];"
                f"[out][wm]overlay={pos_str}[final];"
                f"[final]format=yuv420p"
            )
        
        return filter_str
    
    def _run_ffmpeg(self, cmd: list, progress_callback: Optional[Callable] = None) -> bool:
        """Run FFmpeg command and track progress."""
        try:
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True
            )
            
            for line in process.stderr:
                logger.debug(line.strip())
                
                # Parse progress
                if 'time=' in line and progress_callback:
                    try:
                        time_str = line.split('time=')[1].split()[0]
                        parts = time_str.split(':')
                        if len(parts) >= 3:
                            seconds = int(parts[0]) * 3600 + int(parts[1]) * 60 + float(parts[2])
                            progress_callback(seconds)
                    except (ValueError, IndexError):
                        pass
            
            returncode = process.wait()
            
            if returncode == 0:
                logger.info("✓ FFmpeg conversion completed")
                return True
            else:
                logger.error(f"FFmpeg error (code {returncode})")
                return False
        
        except Exception as e:
            logger.error(f"Error running FFmpeg: {e}")
            return False
