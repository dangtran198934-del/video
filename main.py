"""
Main entry point for Video Converter Pro.
"""

import sys
import logging
from PyQt5.QtWidgets import QApplication

from ui.main_window import VideoConverterApp

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('converter.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


def main():
    """Main application entry point."""
    try:
        logger.info("Starting Video Converter Pro")
        app = QApplication(sys.argv)
        window = VideoConverterApp()
        window.show()
        logger.info("Application window shown")
        sys.exit(app.exec_())
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
