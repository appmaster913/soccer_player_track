# 🎨 Neon Text Glow Effect System

A professional-grade neon text glow system that creates stunning text overlays matching the "THE SKILL:" style from your detailed prompt specifications. Perfect for 9:16 video resolution (YouTube Shorts, mobile content) with professional neon effects.

## ✨ Features

### 🎯 **Core Effects (As Per Prompt)**
- **Neon Glow**: Soft, diffused halo with configurable radius (10-15 pixels)
- **Drop Shadow**: Subtle depth with configurable offset (5-7 pixels) and blur
- **Background Overlay**: Semi-transparent contrast enhancement
- **Font System**: Multiple fallback options (Impact, Roboto-Bold, Arial Black, Bebas Neue)
- **Mobile Optimized**: Perfect for 9:16 video resolution

### 🎨 **Text Specifications**
- **Default Text**: "THE SKILL:" (fully customizable)
- **Font Size**: 60-80 pixels (default: 70px)
- **Font Color**: Bright green (#00FF00) with light green glow (#CCFF99)
- **Position**: Center-top (y = h/4) for video content below
- **Shadow**: Dark gray (#333333) with 50% opacity

### 🔧 **Technical Implementation**
- **Layering**: Blurred text beneath main text for authentic neon effect
- **Blending**: Screen/add blend modes for enhanced radiance
- **Resolution**: Optimized for 1080x1920 (9:16) mobile viewing
- **Performance**: Efficient PIL/OpenCV hybrid processing

## 🚀 Quick Start

### **Option 1: Python Script (Recommended)**
```python
from neon_text_glow import NeonTextGlow

# Initialize system
neon_system = NeonTextGlow("cut_demo_ronaldo.mp4")

# Create default "THE SKILL:" effect
result = neon_system.create_neon_text(
    text="THE SKILL:",
    font_size=70,
    font_color="#00FF00",  # Bright green
    glow_color="#CCFF99",  # Light green glow
    position="center-top"
)
```

### **Option 2: CLI Interface**
```bash
# Default "THE SKILL:" effect
python neon_text_glow_cli.py cut_demo_ronaldo.mp4 --preset skill

# Custom text with blue glow
python neon_text_glow_cli.py cut_demo_ronaldo.mp4 --text "GOAL!" --font-color "#0080FF" --glow-color "#80B3FF"

# Red text with custom position
python neon_text_glow_cli.py cut_demo_ronaldo.mp4 --text "CHAMPION" --font-color "#FF0000" --position center
```

### **Option 3: Test Script**
```bash
# Run comprehensive tests
python test_neon_text_glow.py
```

## 📋 CLI Options

### **Basic Usage**
```bash
python neon_text_glow_cli.py <video_path> [options]
```

### **Text Customization**
```bash
--text "THE SKILL:"          # Text content
--font-size 70               # Font size in pixels
--font-color "#00FF00"       # Main text color (hex)
--glow-color "#CCFF99"       # Glow color (hex)
--shadow-color "#333333"     # Shadow color (hex)
```

### **Position & Effects**
```bash
--position center-top         # Text position (center-top, center, custom)
--glow-radius 12             # Glow blur radius (10-15 recommended)
--glow-intensity 0.8         # Glow opacity (0.0-1.0)
--shadow-offset 6 6          # Shadow offset in pixels
```

### **Background & Advanced**
```bash
--background-alpha 0.3       # Background overlay alpha
--background-color "#333333" # Background color (hex)
--preset skill               # Use predefined presets
```

### **Presets Available**
- **`skill`**: "THE SKILL:" with green glow (default)
- **`goal`**: "GOAL!" with green glow, center position
- **`champion`**: "CHAMPION" with gold glow
- **`custom`**: Fully customizable settings

## 🎨 Examples

### **1. Default "THE SKILL:" Effect**
```bash
python neon_text_glow_cli.py cut_demo_ronaldo.mp4 --preset skill
```
- Text: "THE SKILL:"
- Font: Bold, 70px
- Color: Bright green (#00FF00)
- Glow: Light green (#CCFF99)
- Position: Center-top
- Shadow: Dark gray, 6px offset

### **2. Blue Variation**
```bash
python neon_text_glow_cli.py cut_demo_ronaldo.mp4 \
  --text "THE SKILL:" \
  --font-color "#0080FF" \
  --glow-color "#80B3FF"
```

### **3. Red Champion Text**
```bash
python neon_text_glow_cli.py cut_demo_ronaldo.mp4 \
  --text "CHAMPION" \
  --font-color "#FF0000" \
  --glow-color "#FF8080" \
  --position center
```

### **4. Custom Glow Settings**
```bash
python neon_text_glow_cli.py cut_demo_ronaldo.mp4 \
  --glow-radius 18 \
  --glow-intensity 0.95 \
  --shadow-offset 8 8 \
  --background-alpha 0.4
```

## 🔧 Technical Details

### **Font Loading Priority**
1. System fonts (Arial, Roboto-Bold, Impact, Bebas Neue)
2. Altone folder fonts
3. Default PIL font (fallback)

### **Effect Layering Order**
1. **Background Overlay**: Semi-transparent contrast enhancement
2. **Drop Shadow**: Blurred text with offset
3. **Neon Glow**: Blurred text beneath main text
4. **Main Text**: Sharp, crisp text on top

### **Color Specifications**
- **Main Text**: Solid hex colors (#00FF00, #FF0000, etc.)
- **Glow**: Lighter variations of main color
- **Shadow**: Dark colors (#333333, #000000)
- **Background**: Semi-transparent overlays

### **Position Calculations**
- **Center-top**: y = height/4 (upper-middle)
- **Center**: y = height/2 (exact center)
- **Custom**: y = height/3 (lower-middle)

## 📱 Mobile Optimization

### **9:16 Resolution Ready**
- Optimized for 1080x1920 video
- Text sizing scales appropriately
- Glow effects visible on small screens
- Shadow effects enhance readability

### **Performance Considerations**
- Efficient PIL processing for text effects
- OpenCV for video handling
- Memory-optimized image processing
- Fast rendering for real-time applications

## 🎯 Use Cases

### **Content Creation**
- YouTube Shorts and TikTok videos
- Instagram Reels and Stories
- Mobile-first video content
- Social media highlights

### **Professional Applications**
- Sports highlights and analysis
- Gaming content and streams
- Educational videos
- Marketing and promotional content

### **Text Variations**
- **"THE SKILL:"** - Skill demonstrations
- **"GOAL!"** - Achievement highlights
- **"CHAMPION"** - Victory celebrations
- **Custom text** - Any message or branding

## 🚨 Troubleshooting

### **Common Issues**

#### **Font Not Loading**
```bash
# Check available fonts
python neon_text_glow_cli.py cut_demo_ronaldo.mp4 --font-size 70
```
- System will automatically fall back to available fonts
- Check altone folder for custom fonts

#### **Glow Too Strong/Weak**
```bash
# Adjust glow intensity
--glow-radius 8              # Weaker glow
--glow-radius 18             # Stronger glow
--glow-intensity 0.6         # Lower opacity
--glow-intensity 0.95        # Higher opacity
```

#### **Text Position Issues**
```bash
# Use different position presets
--position center-top         # Upper-middle
--position center             # Exact center
--position custom             # Lower-middle
```

### **Performance Tips**
- Use appropriate font sizes (60-80px for 9:16)
- Adjust glow radius based on video resolution
- Test on target device for mobile optimization

## 📁 File Structure

```
neon_text_glow.py           # Main Python class
neon_text_glow_cli.py       # CLI interface
test_neon_text_glow.py      # Test and demo script
NEON_TEXT_GLOW_README.md    # This documentation
requirements.txt             # Dependencies
```

## 🔗 Dependencies

```txt
opencv-python>=4.5.0
Pillow>=8.0.0
numpy>=1.19.0
```

## 📄 License

This system is designed for creating professional neon text effects based on detailed prompt specifications. Use responsibly and ensure compliance with content creation guidelines.

## 🎨 Credits

- **Design**: Based on detailed prompt specifications for "THE SKILL:" style text
- **Implementation**: Professional neon glow effects with mobile optimization
- **Fonts**: Multiple fallback system with system and custom font support
- **Effects**: Authentic neon glow, drop shadow, and background overlay

---

**Ready to create stunning neon text effects?** 🚀

Start with the default "THE SKILL:" effect and customize to your needs! 