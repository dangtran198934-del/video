# 🎬 Video Converter Pro

Professional video converter to transform 16:9 widescreen videos into 9:16 vertical format with advanced effects, watermarks, and batch processing capabilities.

## ✨ Features

### 🎯 Core Functionality
- ✅ **Format Conversion**: Convert 16:9 → 9:16 aspect ratio
- ✅ **Blur Effect**: Professional blurred background from original video
- ✅ **Black Background**: Alternative solid black padding
- ✅ **Multiple Resolutions**: 720p, 1080p, 4K support

### 🎨 Advanced Features
- ✅ **Watermark/Logo**: Add PNG watermarks with position control
- ✅ **Video Trimming**: Cut specific sections of videos
- ✅ **Batch Processing**: Convert multiple videos simultaneously
- ✅ **Real-time Preview**: Adjust settings and see effects

### 💻 User Interface
- ✅ **PyQt5 GUI**: Modern, professional interface
- ✅ **Drag & Drop**: Direct video file drag and drop
- ✅ **Dark Mode**: Eye-friendly interface
- ✅ **Progress Tracking**: Real-time conversion progress

## 📋 Requirements

- **Python**: 3.8 or higher
- **FFmpeg**: Command-line tool for video processing
- **PyQt5**: For graphical interface

## 🚀 Installation

### 1. Install Python Dependencies
```bash
pip install -r requirements.txt
```

### 2. Install FFmpeg

**Windows (using Chocolatey):**
```bash
choco install ffmpeg
```

Or download from: https://ffmpeg.org/download.html

**macOS (using Homebrew):**
```bash
brew install ffmpeg
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt install ffmpeg
```

## 🎮 Usage

### Running the Application
```bash
python main.py
```

### Single Video Conversion
1. Go to "Single Video" tab
2. Select input video (drag & drop or browse)
3. Choose output location
4. Select resolution (720p, 1080p, 4K)
5. Enable effects:
   - **Blur**: Adjustable blur strength (1-100)
   - **Black Background**: Solid black padding
   - **Watermark**: Add logo/image
   - **Trim**: Cut video sections
6. Click "🚀 Convert"

### Batch Processing
1. Go to "Batch Processing" tab
2. Select input directory (containing multiple videos)
3. Select output directory
4. Configure settings (same as single video)
5. Click "🚀 Start Batch"

## 📊 Supported Formats

**Input Video Formats:**
- MP4, AVI, MOV, MKV, FLV, WMV, WebM, 3GP

**Output Format:**
- MP4 (H.264 codec)

**Watermark Formats:**
- PNG, JPG, JPEG, GIF

## 🎯 Use Cases

- 📱 **TikTok Videos**: Convert landscape to portrait format
- 📱 **Instagram Reels**: Perfect 9:16 aspect ratio
- 📱 **YouTube Shorts**: Quick vertical video conversion
- 🎬 **Social Media Content**: Batch convert multiple clips
- 💼 **Professional Branding**: Add watermarks to videos

## 🔧 Configuration

### Resolution Presets
- **720p**: 720x1280 pixels
- **1080p**: 1080x1920 pixels (default)
- **4K**: 2160x3840 pixels

### Watermark Positions
- Top-left
- Top-right
- Bottom-left
- Bottom-right

### Blur Strength
- Range: 1-100
- Default: 25
- Higher values = more blur

## 🐛 Troubleshooting

### FFmpeg Not Found
**Error**: "FFmpeg not found"
**Solution**: Install FFmpeg as described above

### Video Not Opening
**Error**: "Cannot open video file"
**Solution**: 
- Check file format is supported
- Ensure file path has no special characters
- Try converting with FFmpeg first

### Conversion Failed
**Error**: "Conversion failed"
**Solution**:
- Check available disk space
- Free up system memory
- Try with shorter video first
- Check file permissions

### PyQt5 Import Error
**Error**: "No module named PyQt5"
**Solution**: Run `pip install -r requirements.txt`

## 📝 Tips & Tricks

1. **Batch Processing**: Convert 100+ videos in one go
2. **Watermark Scale**: Use 0.15 (15%) for subtle branding
3. **Blur Strength**: Start with 25, adjust based on preference
4. **Video Trim**: Cut unnecessary parts to reduce file size
5. **Resolution**: Use 1080p for best quality/file size balance

## 📊 Performance

| Feature | Speed | Quality |
|---------|-------|----------|
| Blur Effect | Medium | Excellent |
| Black BG | Fast | Excellent |
| With Watermark | Medium | Excellent |
| Batch (10 videos) | Slow | Excellent |

**Note**: Conversion speed depends on:
- Input video resolution
- Video duration
- Blur strength
- System CPU performance

## 🎓 Advanced Usage

### Command Line Integration
```bash
# For automation scripts
python main.py --input video.mp4 --output vertical.mp4 --resolution 1080p
```

### Batch Script
```bash
# Convert all MP4s in folder
for file in *.mp4; do
    python main.py --input "$file" --output "vertical_$file"
done
```

## 📄 License

MIT License - Feel free to use and modify

## 🤝 Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Submit a pull request

## 📞 Support

For issues or questions:
- 📧 Check GitHub Issues
- 💬 Create GitHub Discussion
- 🐛 Report bugs with details

## 🎬 Example Workflow

**TikTok Video Creation:**
1. Record landscape video (16:9)
2. Open Video Converter Pro
3. Select blur effect for artistic look
4. Add brand watermark
5. Convert to 1080p
6. Upload to TikTok ✅

## 🌟 Features Roadmap

- [ ] GPU acceleration support
- [ ] Video effects (brightness, contrast)
- [ ] Multiple watermark support
- [ ] Custom aspect ratios
- [ ] Video filters library
- [ ] Presets system

---

**Made with ❤️ for content creators**

Convert your videos with professional quality! 🚀
