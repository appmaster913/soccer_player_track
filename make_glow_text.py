import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

# --- SETTINGS ---
video_path = "ronaldo_annotated.mp4"
output_path = "output.mp4"
font_path = "altone/Altone Trial-Bold.ttf"   # <<< put your TTF/OTF font file here

text = "Legendary Moments:"
font_size = 75

# Colors
text_color = (0, 255, 0)        # main text = bright green
glow_color = (0, 255, 0)        # glow color
real_shadow_color = (0, 0, 0, 100)  # black semi-transparent shadow

# Glow parameters
blur_ksize = (201, 201)
spread_size = 50
start_opacity = 0.7
end_opacity = 0.1
glow_offset = (0, 0)        # glow sits directly behind text

# Real shadow parameters
real_shadow_offset = (3, 3)  # (x, y) shift of real shadow
real_shadow_blur = 7           # blur radius for shadow

# --- VIDEO ---
cap = cv2.VideoCapture(video_path)
fps = int(cap.get(cv2.CAP_PROP_FPS))
fourcc = cv2.VideoWriter_fourcc(*'mp4v')
out = cv2.VideoWriter(output_path, fourcc, fps,
                      (int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))))

# Load custom font
font = ImageFont.truetype(font_path, font_size)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    h, w = frame.shape[:2]

    # --- TEXT POSITION ---
    mask_pil = Image.new("L", (w, h), 0)  # grayscale
    draw = ImageDraw.Draw(mask_pil)

    # Measure text size
    bbox = draw.textbbox((0, 0), text, font=font)  # (left, top, right, bottom)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]
    text_x = (w - text_w) // 2
    text_y = text_h + 40

    # --- GLOW SHADOW ---
    glow_x = text_x + glow_offset[0]
    glow_y = text_y + glow_offset[1]
    draw.text((glow_x, glow_y), text, font=font, fill=255)

    # Convert PIL mask → numpy
    mask = np.array(mask_pil, dtype=np.uint8)

    # Spread + blur
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (spread_size, spread_size))
    spread = cv2.dilate(mask, kernel, iterations=1)
    glow = cv2.GaussianBlur(spread, blur_ksize, 0).astype(np.float32)

    # Normalize + opacity falloff
    glow_norm = glow / 255.0
    glow_alpha = end_opacity + (start_opacity - end_opacity) * glow_norm

    # Convert to colored glow
    glow_bgr = np.zeros_like(frame, dtype=np.float32)
    for i, c in enumerate(glow_color):
        glow_bgr[:, :, i] = glow_alpha * c

    # Blend glow
    frame_float = frame.astype(np.float32)
    frame = np.clip(frame_float * (1 - glow_alpha[..., None]) + glow_bgr, 0, 255).astype(np.uint8)

    # --- REAL SHADOW (black offset) ---
    shadow_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    shadow_draw = ImageDraw.Draw(shadow_layer)
    shadow_draw.text((text_x + real_shadow_offset[0],
                      text_y + real_shadow_offset[1]),
                     text, font=font, fill=real_shadow_color)

    # Blur shadow
    shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(radius=real_shadow_blur))

    # Composite shadow onto frame
    frame_pil = Image.fromarray(frame).convert("RGBA")
    frame_pil = Image.alpha_composite(frame_pil, shadow_layer)

    # --- DRAW MAIN TEXT (bright green) ---
    draw_color = ImageDraw.Draw(frame_pil)
    draw_color.text((text_x, text_y), text, font=font, fill=text_color)

    frame = np.array(frame_pil.convert("RGB"))

    # Save & preview
    out.write(frame)
    cv2.imshow("preview", frame)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
out.release()
cv2.destroyAllWindows()
