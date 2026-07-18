"""
Configuration and constants for the video converter application.
"""

from enum import Enum
from dataclasses import dataclass

# Output resolutions
class Resolution(Enum):
    """Supported output resolutions."""
    p720 = (720, 1280)    # 9:16 aspect ratio
    p1080 = (1080, 1920)
    p4K = (2160, 3840)

# Supported video formats
SUPPORTED_VIDEO_FORMATS = ('.mp4', '.avi', '.mov', '.mkv', '.flv', '.wmv', '.webm', '.3gp')
SUPPORTED_IMAGE_FORMATS = ('.png', '.jpg', '.jpeg', '.gif')

# FFmpeg settings
FFMPEG_ENCODING = 'libx264'
FFMPEG_PRESET = 'medium'  # fast, medium, slow
FFMPEG_CRF = 23  # Quality (0-51, lower=better)

# UI Settings
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 800
THEME_PRIMARY_COLOR = '#2c3e50'
THEME_ACCENT_COLOR = '#3498db'
THEME_SUCCESS_COLOR = '#27ae60'
THEME_WARNING_COLOR = '#e67e22'
THEME_DANGER_COLOR = '#e74c3c'

# Logging
LOG_FILE = 'converter.log'
LOG_LEVEL = 'INFO'

@dataclass
class ConversionSettings:
    """Settings for video conversion."""
    resolution: Resolution = Resolution.p1080
    blur_effect: bool = True
    blur_strength: int = 25
    use_black_background: bool = False
    add_watermark: bool = False
    watermark_path: str = None
    watermark_position: str = 'bottom-right'
    watermark_scale: float = 0.15
    trim_video: bool = False
    trim_start: float = 0.0
    trim_end: float = None
