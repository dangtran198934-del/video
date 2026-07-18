"""
Main application window - PyQt5 GUI with drag & drop support.
"""

import os
import sys
import logging
from pathlib import Path
from typing import Optional

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QComboBox, QCheckBox, QSpinBox, QDoubleSpinBox,
    QFileDialog, QProgressBar, QTextEdit, QTabWidget, QFrame,
    QLineEdit, QSlider, QGroupBox, QFormLayout, QMessageBox
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt5.QtGui import QIcon, QFont, QColor, QDropEvent
from PyQt5.QtWidgets import QApplication

from config import Resolution, ConversionSettings, WINDOW_WIDTH, WINDOW_HEIGHT
from core.video_processor import VideoProcessor
from core.batch_processor import BatchProcessor

logger = logging.getLogger(__name__)


class ConversionWorker(QThread):
    """Worker thread for video conversion."""
    progress = pyqtSignal(float)
    finished = pyqtSignal(bool)
    
    def __init__(self, processor, input_path, output_path, settings):
        super().__init__()
        self.processor = processor
        self.input_path = input_path
        self.output_path = output_path
        self.settings = settings
    
    def run(self):
        try:
            success = self.processor.process_video(
                self.input_path,
                self.output_path,
                self.settings,
                progress_callback=self.progress.emit
            )
            self.finished.emit(success)
        except Exception as e:
            logger.error(f"Conversion error: {e}")
            self.finished.emit(False)


class BatchWorker(QThread):
    """Worker thread for batch conversion."""
    item_progress = pyqtSignal(int, int)
    finished = pyqtSignal(dict)
    
    def __init__(self, processor, input_dir, output_dir, settings):
        super().__init__()
        self.processor = processor
        self.input_dir = input_dir
        self.output_dir = output_dir
        self.settings = settings
    
    def run(self):
        try:
            results = self.processor.process_batch(
                self.input_dir,
                self.output_dir,
                self.settings,
                item_callback=self.item_progress.emit
            )
            self.finished.emit(results)
        except Exception as e:
            logger.error(f"Batch error: {e}")
            self.finished.emit({'total': 0, 'successful': 0, 'failed': 1})


class VideoConverterApp(QMainWindow):
    """Main application window."""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🎬 Video Converter Pro")
        self.setGeometry(100, 100, WINDOW_WIDTH, WINDOW_HEIGHT)
        
        # Initialize processors
        self.video_processor = VideoProcessor()
        self.batch_processor = BatchProcessor()
        self.current_worker = None
        
        # Current conversion settings
        self.settings = ConversionSettings()
        
        # Setup UI
        self._create_ui()
        self._setup_styles()
    
    def _create_ui(self):
        """Create user interface."""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QVBoxLayout()
        
        # Title
        title = QLabel("🎬 Video Converter Pro")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title.setFont(title_font)
        main_layout.addWidget(title)
        
        # Create tabs
        tabs = QTabWidget()
        tabs.addTab(self._create_single_tab(), "Single Video")
        tabs.addTab(self._create_batch_tab(), "Batch Processing")
        tabs.addTab(self._create_settings_tab(), "Settings")
        main_layout.addWidget(tabs)
        
        central_widget.setLayout(main_layout)
    
    def _create_single_tab(self) -> QWidget:
        """Create single video conversion tab."""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Input section
        input_group = QGroupBox("Input Video")
        input_layout = QHBoxLayout()
        self.input_path = QLineEdit()
        self.input_path.setPlaceholderText("Drag and drop video here or click Browse")
        self.input_path.setAcceptDrops(True)
        browse_btn = QPushButton("Browse")
        browse_btn.clicked.connect(self._browse_input)
        input_layout.addWidget(self.input_path)
        input_layout.addWidget(browse_btn)
        input_group.setLayout(input_layout)
        layout.addWidget(input_group)
        
        # Output section
        output_group = QGroupBox("Output")
        output_layout = QHBoxLayout()
        self.output_path = QLineEdit()
        self.output_path.setPlaceholderText("Output file path")
        output_browse = QPushButton("Browse")
        output_browse.clicked.connect(self._browse_output)
        output_layout.addWidget(self.output_path)
        output_layout.addWidget(output_browse)
        output_group.setLayout(output_layout)
        layout.addWidget(output_group)
        
        # Resolution
        res_layout = QHBoxLayout()
        res_layout.addWidget(QLabel("Resolution:"))
        self.resolution_combo = QComboBox()
        for res in Resolution:
            self.resolution_combo.addItem(f"{res.value[0]}x{res.value[1]}", res)
        self.resolution_combo.currentIndexChanged.connect(self._on_resolution_changed)
        res_layout.addWidget(self.resolution_combo)
        res_layout.addStretch()
        layout.addLayout(res_layout)
        
        # Effect options
        effect_group = QGroupBox("Effects")
        effect_layout = QFormLayout()
        
        self.blur_check = QCheckBox("Blur Effect")
        self.blur_check.setChecked(True)
        self.blur_check.toggled.connect(self._on_blur_toggled)
        effect_layout.addRow(self.blur_check)
        
        blur_layout = QHBoxLayout()
        blur_layout.addWidget(QLabel("Blur Strength:"))
        self.blur_slider = QSlider(Qt.Horizontal)
        self.blur_slider.setMinimum(1)
        self.blur_slider.setMaximum(100)
        self.blur_slider.setValue(25)
        self.blur_value_label = QLabel("25")
        self.blur_slider.valueChanged.connect(self._on_blur_changed)
        blur_layout.addWidget(self.blur_slider)
        blur_layout.addWidget(self.blur_value_label)
        effect_layout.addRow(blur_layout)
        
        self.black_bg_check = QCheckBox("Black Background")
        effect_layout.addRow(self.black_bg_check)
        
        effect_group.setLayout(effect_layout)
        layout.addWidget(effect_group)
        
        # Watermark
        watermark_group = QGroupBox("Watermark")
        watermark_layout = QFormLayout()
        
        self.watermark_check = QCheckBox("Add Watermark")
        self.watermark_check.toggled.connect(self._on_watermark_toggled)
        watermark_layout.addRow(self.watermark_check)
        
        watermark_file_layout = QHBoxLayout()
        self.watermark_path = QLineEdit()
        self.watermark_path.setPlaceholderText("Select PNG image")
        self.watermark_path.setEnabled(False)
        watermark_browse = QPushButton("Browse")
        watermark_browse.setEnabled(False)
        watermark_browse.clicked.connect(self._browse_watermark)
        self.watermark_browse_ref = watermark_browse
        watermark_file_layout.addWidget(self.watermark_path)
        watermark_file_layout.addWidget(watermark_browse)
        watermark_layout.addRow("Image:", watermark_file_layout)
        
        self.watermark_pos_combo = QComboBox()
        self.watermark_pos_combo.setEnabled(False)
        self.watermark_pos_combo.addItems(["top-left", "top-right", "bottom-left", "bottom-right"])
        self.watermark_pos_combo.setCurrentText("bottom-right")
        watermark_layout.addRow("Position:", self.watermark_pos_combo)
        
        self.watermark_scale = QDoubleSpinBox()
        self.watermark_scale.setEnabled(False)
        self.watermark_scale.setMinimum(0.05)
        self.watermark_scale.setMaximum(0.5)
        self.watermark_scale.setValue(0.15)
        self.watermark_scale.setSingleStep(0.01)
        watermark_layout.addRow("Scale:", self.watermark_scale)
        
        watermark_group.setLayout(watermark_layout)
        layout.addWidget(watermark_group)
        
        # Trim
        trim_group = QGroupBox("Trim Video")
        trim_layout = QFormLayout()
        
        self.trim_check = QCheckBox("Enable Trim")
        self.trim_check.toggled.connect(self._on_trim_toggled)
        trim_layout.addRow(self.trim_check)
        
        self.trim_start = QDoubleSpinBox()
        self.trim_start.setEnabled(False)
        self.trim_start.setMinimum(0)
        self.trim_start.setMaximum(3600)
        self.trim_start.setValue(0)
        self.trim_start.setSuffix(" s")
        trim_layout.addRow("Start (s):", self.trim_start)
        
        self.trim_end = QDoubleSpinBox()
        self.trim_end.setEnabled(False)
        self.trim_end.setMinimum(0)
        self.trim_end.setMaximum(3600)
        self.trim_end.setValue(0)
        self.trim_end.setSuffix(" s")
        trim_layout.addRow("End (s):", self.trim_end)
        
        trim_group.setLayout(trim_layout)
        layout.addWidget(trim_group)
        
        # Progress
        progress_group = QGroupBox("Progress")
        progress_layout = QVBoxLayout()
        self.progress_bar = QProgressBar()
        progress_layout.addWidget(self.progress_bar)
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMaximumHeight(100)
        progress_layout.addWidget(self.log_text)
        progress_group.setLayout(progress_layout)
        layout.addWidget(progress_group)
        
        # Buttons
        button_layout = QHBoxLayout()
        self.convert_btn = QPushButton("🚀 Convert")
        self.convert_btn.clicked.connect(self._start_conversion)
        button_layout.addWidget(self.convert_btn)
        button_layout.addStretch()
        layout.addLayout(button_layout)
        
        layout.addStretch()
        widget.setLayout(layout)
        return widget
    
    def _create_batch_tab(self) -> QWidget:
        """Create batch processing tab."""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Input directory
        input_group = QGroupBox("Input Directory")
        input_layout = QHBoxLayout()
        self.batch_input_path = QLineEdit()
        self.batch_input_path.setPlaceholderText("Select folder with videos")
        input_browse = QPushButton("Browse")
        input_browse.clicked.connect(self._browse_batch_input)
        input_layout.addWidget(self.batch_input_path)
        input_layout.addWidget(input_browse)
        input_group.setLayout(input_layout)
        layout.addWidget(input_group)
        
        # Output directory
        output_group = QGroupBox("Output Directory")
        output_layout = QHBoxLayout()
        self.batch_output_path = QLineEdit()
        self.batch_output_path.setPlaceholderText("Select output folder")
        output_browse = QPushButton("Browse")
        output_browse.clicked.connect(self._browse_batch_output)
        output_layout.addWidget(self.batch_output_path)
        output_layout.addWidget(output_browse)
        output_group.setLayout(output_layout)
        layout.addWidget(output_group)
        
        # Progress
        progress_group = QGroupBox("Progress")
        progress_layout = QVBoxLayout()
        self.batch_progress_bar = QProgressBar()
        progress_layout.addWidget(self.batch_progress_bar)
        self.batch_log_text = QTextEdit()
        self.batch_log_text.setReadOnly(True)
        progress_layout.addWidget(self.batch_log_text)
        progress_group.setLayout(progress_layout)
        layout.addWidget(progress_group)
        
        # Buttons
        button_layout = QHBoxLayout()
        self.batch_convert_btn = QPushButton("🚀 Start Batch")
        self.batch_convert_btn.clicked.connect(self._start_batch_conversion)
        button_layout.addWidget(self.batch_convert_btn)
        button_layout.addStretch()
        layout.addLayout(button_layout)
        
        layout.addStretch()
        widget.setLayout(layout)
        return widget
    
    def _create_settings_tab(self) -> QWidget:
        """Create settings tab."""
        widget = QWidget()
        layout = QVBoxLayout()
        
        info_text = QTextEdit()
        info_text.setReadOnly(True)
        info_text.setText(
            "🎬 Video Converter Pro\n\n"
            "Features:\n"
            "✅ Convert 16:9 to 9:16\n"
            "✅ Blur or black background\n"
            "✅ Add watermark/logo\n"
            "✅ Trim video\n"
            "✅ Multiple resolutions (720p, 1080p, 4K)\n"
            "✅ Batch processing\n\n"
            "Requirements:\n"
            "• FFmpeg (command line tool)\n\n"
            "Install FFmpeg:\n"
            "Windows: choco install ffmpeg\n"
            "macOS: brew install ffmpeg\n"
            "Linux: sudo apt install ffmpeg"
        )
        layout.addWidget(info_text)
        
        widget.setLayout(layout)
        return widget
    
    def _setup_styles(self):
        """Setup application styles."""
        pass  # Can add custom stylesheet here
    
    def _browse_input(self):
        """Browse for input video."""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select Input Video", "",
            "Video Files (*.mp4 *.avi *.mov *.mkv);;All Files (*)"
        )
        if file_path:
            self.input_path.setText(file_path)
    
    def _browse_output(self):
        """Browse for output location."""
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Save Output Video", "",
            "MP4 Files (*.mp4);;All Files (*)"
        )
        if file_path:
            self.output_path.setText(file_path)
    
    def _browse_watermark(self):
        """Browse for watermark image."""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select Watermark Image", "",
            "PNG Files (*.png);;JPG Files (*.jpg);;All Files (*)"
        )
        if file_path:
            self.watermark_path.setText(file_path)
    
    def _browse_batch_input(self):
        """Browse for batch input directory."""
        dir_path = QFileDialog.getExistingDirectory(
            self, "Select Input Directory"
        )
        if dir_path:
            self.batch_input_path.setText(dir_path)
    
    def _browse_batch_output(self):
        """Browse for batch output directory."""
        dir_path = QFileDialog.getExistingDirectory(
            self, "Select Output Directory"
        )
        if dir_path:
            self.batch_output_path.setText(dir_path)
    
    def _on_resolution_changed(self):
        """Handle resolution change."""
        self.settings.resolution = self.resolution_combo.currentData()
    
    def _on_blur_toggled(self, checked):
        """Handle blur toggle."""
        self.settings.blur_effect = checked
        self.blur_slider.setEnabled(checked)
        self.black_bg_check.setEnabled(not checked)
        if checked:
            self.settings.use_black_background = False
            self.black_bg_check.setChecked(False)
    
    def _on_blur_changed(self, value):
        """Handle blur strength change."""
        self.blur_value_label.setText(str(value))
        self.settings.blur_strength = value
    
    def _on_watermark_toggled(self, checked):
        """Handle watermark toggle."""
        self.watermark_path.setEnabled(checked)
        self.watermark_browse_ref.setEnabled(checked)
        self.watermark_pos_combo.setEnabled(checked)
        self.watermark_scale.setEnabled(checked)
        self.settings.add_watermark = checked
    
    def _on_trim_toggled(self, checked):
        """Handle trim toggle."""
        self.trim_start.setEnabled(checked)
        self.trim_end.setEnabled(checked)
        self.settings.trim_video = checked
    
    def _update_settings(self):
        """Update settings from UI."""
        self.settings.resolution = self.resolution_combo.currentData()
        self.settings.blur_effect = self.blur_check.isChecked()
        self.settings.blur_strength = self.blur_slider.value()
        self.settings.use_black_background = self.black_bg_check.isChecked()
        self.settings.add_watermark = self.watermark_check.isChecked()
        self.settings.watermark_path = self.watermark_path.text()
        self.settings.watermark_position = self.watermark_pos_combo.currentText()
        self.settings.watermark_scale = self.watermark_scale.value()
        self.settings.trim_video = self.trim_check.isChecked()
        self.settings.trim_start = self.trim_start.value()
        self.settings.trim_end = self.trim_end.value() if self.trim_end.value() > 0 else None
    
    def _start_conversion(self):
        """Start video conversion."""
        input_file = self.input_path.text()
        output_file = self.output_path.text()
        
        if not input_file:
            QMessageBox.warning(self, "Error", "Please select input video")
            return
        
        if not output_file:
            QMessageBox.warning(self, "Error", "Please select output path")
            return
        
        if not os.path.exists(input_file):
            QMessageBox.warning(self, "Error", "Input file not found")
            return
        
        # Update settings
        self._update_settings()
        
        # Start conversion
        self.convert_btn.setEnabled(False)
        self.log_text.clear()
        self.progress_bar.setValue(0)
        
        self.current_worker = ConversionWorker(
            self.video_processor, input_file, output_file, self.settings
        )
        self.current_worker.progress.connect(self._on_progress)
        self.current_worker.finished.connect(self._on_conversion_finished)
        self.current_worker.start()
        
        self.log_text.append("🚀 Starting conversion...")
    
    def _start_batch_conversion(self):
        """Start batch conversion."""
        input_dir = self.batch_input_path.text()
        output_dir = self.batch_output_path.text()
        
        if not input_dir:
            QMessageBox.warning(self, "Error", "Please select input directory")
            return
        
        if not output_dir:
            QMessageBox.warning(self, "Error", "Please select output directory")
            return
        
        if not os.path.isdir(input_dir):
            QMessageBox.warning(self, "Error", "Input directory not found")
            return
        
        # Update settings
        self._update_settings()
        
        # Start batch
        self.batch_convert_btn.setEnabled(False)
        self.batch_log_text.clear()
        self.batch_progress_bar.setValue(0)
        
        self.current_worker = BatchWorker(
            self.batch_processor, input_dir, output_dir, self.settings
        )
        self.current_worker.item_progress.connect(self._on_batch_progress)
        self.current_worker.finished.connect(self._on_batch_finished)
        self.current_worker.start()
        
        self.batch_log_text.append("🚀 Starting batch processing...")
    
    def _on_progress(self, seconds):
        """Handle progress update."""
        # Update progress bar (rough estimate)
        if hasattr(self, '_start_time'):
            elapsed = seconds
            # Rough progress calculation
            progress = min(int((elapsed / 60) * 100), 95)
            self.progress_bar.setValue(progress)
            self.log_text.append(f"⏱️  {elapsed:.1f}s")
    
    def _on_conversion_finished(self, success):
        """Handle conversion finished."""
        self.convert_btn.setEnabled(True)
        
        if success:
            self.progress_bar.setValue(100)
            self.log_text.append("✅ Conversion completed!")
            QMessageBox.information(self, "Success", "Video conversion completed!")
        else:
            self.log_text.append("❌ Conversion failed!")
            QMessageBox.critical(self, "Error", "Conversion failed!")
    
    def _on_batch_progress(self, current, total):
        """Handle batch progress."""
        progress = int((current / total) * 100)
        self.batch_progress_bar.setValue(progress)
        self.batch_log_text.append(f"📁 [{current}/{total}] Processing...")
    
    def _on_batch_finished(self, results):
        """Handle batch finished."""
        self.batch_convert_btn.setEnabled(True)
        
        message = (
            f"Batch Processing Complete!\n\n"
            f"Total: {results['total']}\n"
            f"Successful: {results['successful']}\n"
            f"Failed: {results['failed']}"
        )
        
        if results['errors']:
            message += f"\n\nErrors:\n" + "\n".join(results['errors'][:5])
        
        self.batch_log_text.append(message)
        self.batch_progress_bar.setValue(100)
        QMessageBox.information(self, "Batch Complete", message)
