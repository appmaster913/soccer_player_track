import cv2
import csv
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import os

# --- SETTINGS ---
video_path = "input1.mp4"
csv_path = "ronaldo_tracking.csv"
output_path = "ronaldo_annotated.mp4"
team_image_path = "real_madrid_logo.png"  # Add your Real Madrid logo image here
font_path = "altone/Altone Trial-Bold.ttf"  # Using your custom font

# Open video
video = cv2.VideoCapture(video_path)
if not video.isOpened():
    print("Error opening video file")
    exit()

# Get video info
fps = int(video.get(cv2.CAP_PROP_FPS))
width = int(video.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(video.get(cv2.CAP_PROP_FRAME_HEIGHT))

# Output writer
fourcc = cv2.VideoWriter_fourcc(*"mp4v")
out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))

# Load tracking data from CSV
tracking_data = {}
with open(csv_path, "r") as f:
    reader = csv.DictReader(f)
    for row in reader:
        frame = int(row["frame"])
        tracking_data[frame] = row

# Load custom font
try:
    custom_font = ImageFont.truetype(font_path, 24)
except:
    print(f"Warning: Could not load font {font_path}, using default font")
    custom_font = ImageFont.load_default()

# Load team image if it exists
team_image = None
if os.path.exists(team_image_path):
    try:
        team_img_pil = Image.open(team_image_path)
        # Resize team image to reasonable size (adjust as needed)
        team_img_pil = team_img_pil.resize((40, 40), Image.Resampling.LANCZOS)
        
        # Convert to RGBA if not already
        if team_img_pil.mode != 'RGBA':
            team_img_pil = team_img_pil.convert('RGBA')
        
        # Create a semi-transparent white background image (adjust opacity here)
        white_bg_opacity = 180  # 0-255, 255 = fully opaque, 0 = fully transparent
        white_bg = Image.new('RGBA', team_img_pil.size, (255, 255, 255, white_bg_opacity))
        
        # Composite the image onto semi-transparent white background
        team_img_pil = Image.alpha_composite(white_bg, team_img_pil)
        
        # Convert to RGB and then to numpy array
        team_img_pil = team_img_pil.convert('RGB')
        team_image = np.array(team_img_pil)
        team_image = cv2.cvtColor(team_image, cv2.COLOR_RGB2BGR)
        print(f"✅ Loaded team image: {team_image_path}")
    except Exception as e:
        print(f"Warning: Could not load team image: {e}")
        team_image = None
else:
    print(f"Team image not found: {team_image_path}")

def draw_text_without_background(frame, text, position, font, text_color=(255, 255, 255)):
    """Draw text without background using PIL"""
    # Convert OpenCV frame to PIL Image
    frame_pil = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(frame_pil)
    
    # Get text bounding box for positioning
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    
    # Draw white text only (no background)
    draw.text((position[0], position[1] - text_height), text, font=font, fill=text_color)
    
    # Convert back to OpenCV format
    frame_cv = cv2.cvtColor(np.array(frame_pil), cv2.COLOR_RGB2BGR)
    return frame_cv, (position[0], position[1] - text_height, position[0] + text_width, position[1])

frame_num = 0
while True:
    ret, frame = video.read()
    if not ret:
        break
    frame_num += 1

    if frame_num in tracking_data:
        row = tracking_data[frame_num]
        status = row["status"]

        if status in ["tracked", "manual"]:
            x, y, w, h = map(int, [row["x"], row["y"], row["w"], row["h"]])

            if x >= 0 and y >= 0 and w > 0 and h > 0:
                # Calculate positions
                text_x = x
                text_y = max(0, y - 4)
                
                # Draw "Ronaldo" text with white text only (no background)
                frame, text_bg = draw_text_without_background(
                    frame, "Ronaldo", (text_x, text_y), 
                    custom_font, text_color=(255, 255, 255)
                )
                
                # Add team image above the text if available
                if team_image is not None:
                    # Calculate text center position
                    text_center_x = text_x + (text_bg[2] - text_bg[0]) // 2
                    
                    # Position image centered above the text
                    img_x = text_center_x - team_image.shape[1] // 2  # Center image horizontally
                    img_y = text_bg[1] - 45  # 45 pixels above text background
                    
                    # Make sure image fits within frame bounds
                    if img_y >= 0 and img_x >= 0 and img_x + team_image.shape[1] <= width:
                        # Create ROI for the image
                        roi = frame[img_y:img_y + team_image.shape[0], img_x:img_x + team_image.shape[1]]
                        
                        # Blend team image with ROI using alpha blending for better integration
                        alpha = 0.9  # Adjust transparency (0.0 = transparent, 1.0 = opaque)
                        
                        if roi.shape[:2] == team_image.shape[:2]:
                            # Alpha blend for smooth integration
                            blended = cv2.addWeighted(roi, 1 - alpha, team_image, alpha, 0)
                            frame[img_y:img_y + team_image.shape[0], img_x:img_x + team_image.shape[1]] = blended
                        else:
                            # Resize team image to match ROI if needed
                            resized_team = cv2.resize(team_image, (roi.shape[1], roi.shape[0]))
                            blended = cv2.addWeighted(roi, 1 - alpha, resized_team, alpha, 0)
                            frame[img_y:img_y + resized_team.shape[0], img_x:img_x + resized_team.shape[1]] = blended

    out.write(frame)
    cv2.imshow("Annotated", frame)
    if cv2.waitKey(1) & 0xFF == 27:  # ESC to quit
        break

video.release()
out.release()
cv2.destroyAllWindows()

print("✅ Annotated video saved as:", output_path)
