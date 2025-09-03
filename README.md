# Video Processing & Player Tracking Project

A comprehensive Python-based video processing toolkit featuring video cutting, player tracking, text annotation, and glowing text effects. This project is designed for sports video analysis and creative video editing.

## 🎯 Features

### 1. **Video Cutting Tool** (`cut_video.py`)
- Cut videos to specific time segments
- Maintains original video quality and FPS
- Progress tracking during processing
- Easy-to-use command-line interface

### 2. **Player Tracking System** (`player_tracking.py`)
- Real-time player tracking using OpenCV
- Manual ROI selection for precise tracking
- Mistracking detection and warnings
- CSV export of tracking coordinates
- Frame-by-frame manual control

### 3. **Player Tracking with Text Annotation** (`player_tracking_text.py`)
- Combines tracking data with visual annotations
- Adds player names and team logos
- Creates professional-looking annotated videos
- Supports custom fonts and branding

### 4. **Glowing Text Effects** (`make_glow_text.py`)
- Advanced text rendering with glow effects
- Custom font support (TTF/OTF)
- Configurable glow parameters and colors
- Real-time preview during processing
- Professional video overlay creation

## 🚀 Installation

1. **Clone or download the project files**
2. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
3. **Ensure you have the required font files in the `altone/` directory**

## 📋 Requirements

- Python 3.8+
- OpenCV 4.8+
- NumPy 1.26+
- Pillow 10.0+
- FFmpeg (for video processing)

## 🎬 Usage Examples

### Video Cutting
```bash
python cut_video.py
```
**Settings to modify:**
- `input_video`: Your source video file
- `output_video`: Desired output filename
- `start_seconds`: Start time in seconds
- `end_seconds`: End time in seconds

### Player Tracking
```bash
python player_tracking.py
```
**Controls:**
- **SPACE**: Select/reset ROI (Region of Interest)
- **A**: Step forward one frame
- **ESC**: Quit application

### Text Annotation
```bash
python player_tracking_text.py
```
**Features:**
- Automatically loads tracking data from CSV
- Adds player names and team logos
- Customizable text positioning and styling

### Glowing Text Effects
```bash
python make_glow_text.py
```
**Customization options:**
- Text content and font size
- Glow colors and intensity
- Shadow effects and positioning
- Real-time preview

## ⚙️ Configuration

### Font Settings
- Place your TTF/OTF font files in the `altone/` directory
- Update `font_path` in the respective scripts

### Video Settings
- Supported formats: MP4, AVI, MOV
- Recommended resolution: 720p or higher
- Ensure sufficient disk space for output files

### Tracking Parameters
- Adjust mistracking detection thresholds
- Modify ROI selection sensitivity
- Customize CSV output format

## 📁 Project Structure

```
video_test_ffmpeg/
├── cut_video.py              # Video cutting utility
├── player_tracking.py        # Player tracking system
├── player_tracking_text.py   # Text annotation tool
├── make_glow_text.py        # Glowing text effects
├── requirements.txt          # Python dependencies
├── altone/                  # Font files directory
├── output/                  # Generated output files
└── video_sample/            # Sample video files
```

## 🔧 Customization

### Adding New Fonts
1. Place TTF/OTF files in the `altone/` directory
2. Update the `font_path` variable in your script
3. Adjust `font_size` as needed

### Modifying Glow Effects
- `blur_ksize`: Controls glow blur intensity
- `spread_size`: Adjusts glow spread
- `start_opacity`/`end_opacity`: Control transparency
- `glow_color`: Change glow color (BGR format)

### Tracking Improvements
- Adjust mistracking detection thresholds
- Modify ROI selection parameters
- Customize CSV output format
- Add new tracking algorithms

## 📊 Output Formats

- **Videos**: MP4 format with original quality
- **Tracking Data**: CSV files with frame-by-frame coordinates
- **Annotated Videos**: Professional overlays with player information
- **Text Effects**: High-quality video overlays

## 🎥 Sample Videos

The project includes sample videos for testing:
- `ronaldomatch.mp4` - Football match footage
- `demo.mp4` - General demo video
- Various other sample files in `video_sample/` directory

## 🚨 Troubleshooting

### Common Issues

1. **Video not opening:**
   - Check file path and format
   - Ensure codec compatibility
   - Verify file permissions

2. **Tracking accuracy:**
   - Use high-quality video input
   - Adjust ROI selection carefully
   - Monitor mistracking warnings

3. **Font loading errors:**
   - Verify font file exists
   - Check font file format (TTF/OTF)
   - Ensure proper file permissions

### Performance Tips

- Use SSD storage for faster processing
- Close other applications during video processing
- Adjust video resolution if performance is slow
- Use appropriate tracking algorithms for your use case

## 🤝 Contributing

Feel free to enhance the project by:
- Adding new video effects
- Improving tracking algorithms
- Optimizing performance
- Adding new output formats
- Enhancing the user interface

## 📝 License

This project is open source and available under the MIT License.

## 🙏 Acknowledgments

- OpenCV community for computer vision tools
- Pillow developers for image processing capabilities
- FFmpeg team for video processing libraries

---

**Happy Video Processing! 🎬⚽** 