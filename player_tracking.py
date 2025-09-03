import cv2
import csv

# --- SETTINGS ---
video_path = "input.mp4"
output_csv = "ronaldo_tracking.csv"

# Open video
video = cv2.VideoCapture(video_path)
if not video.isOpened():
    print("Error opening video file")
    exit()

# Create CSV file and writer
csv_file = open(output_csv, "w", newline="")
csv_writer = csv.writer(csv_file)
csv_writer.writerow(["frame", "x", "y", "w", "h", "status"])  # status: tracked/lost/manual

# Read first frame
ret, frame = video.read()
if not ret:
    print("Error reading first frame")
    exit()

print("🎯 Instructions:")
print("   - Press SPACE to select ROI when Ronaldo appears")
print("   - Press 'a' to step forward when paused")
print("   - Press SPACE during tracking to reselect ROI if mistracking")
print("   - Press ESC to quit")
print("   - First select ROI to start tracking")
print("   - System will warn if possible mistracking detected")

# Create tracker (CSRT recommended for sports tracking)
tracker = cv2.TrackerCSRT_create()
tracker_initialized = False

frame_num = 0
pause = True  # Start paused until ROI is selected
last_bbox = None  # Store previous bounding box for mistracking detection

while True:
    if not pause and tracker_initialized:
        ret, frame = video.read()
        if not ret:
            break
        frame_num += 1

        success, bbox = tracker.update(frame)

        if success:
            # Draw bounding box
            (x, y, w, h) = [int(v) for v in bbox]
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
            status = "tracked"
            
            # Check if player goes off-screen
            height, width = frame.shape[:2]
            if x < 0 or y < 0 or x + w > width or y + h > height:
                # Player off-screen - stop tracking immediately
                cv2.putText(frame, "Player off-screen - Press 'a' to step, SPACE to reset ROI",
                            (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
                pause = True
                status = "off_screen"
                x = y = w = h = -1  # invalid values
                csv_writer.writerow([frame_num, x, y, w, h, status])
                continue
            
            # Check for potential mistracking (bounding box size changes dramatically)
            if last_bbox is not None:
                last_x, last_y, last_w, last_h = last_bbox
                size_change = abs((w * h) - (last_w * last_h)) / (last_w * last_h)
                position_change = ((x - last_x) ** 2 + (y - last_y) ** 2) ** 0.5
                
                # If size changes too much or position jumps too far, suggest retracking
                if size_change > 0.5 or position_change > 100:  # Adjustable thresholds
                    cv2.putText(frame, "Possible mistracking - Press SPACE to reselect ROI",
                                (20, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
            
            # Store current bbox for next frame comparison
            last_bbox = (x, y, w, h)
        else:
            # Tracking lost - stop immediately
            cv2.putText(frame, "Tracking Lost - Press 'a' to step, SPACE to reset ROI",
                        (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
            pause = True
            status = "lost"
            x = y = w = h = -1  # invalid values

        # Save position to CSV
        csv_writer.writerow([frame_num, x, y, w, h, status])

    # Show current frame
    cv2.imshow("Tracking", frame)
    
    # Handle key input
    if pause:
        key = cv2.waitKey(0) & 0xFF  # Wait indefinitely when paused
    else:
        key = cv2.waitKey(30) & 0xFF  # Auto-advance when tracking
        
        # Allow SPACE key during tracking to manually reselect ROI
        if key == ord(" "):
            print("🔄 Manual ROI reselection requested...")
            bbox = cv2.selectROI("Tracking", frame, fromCenter=False, showCrosshair=True)
            tracker = cv2.TrackerCSRT_create()
            tracker.init(frame, bbox)
            tracker_initialized = True
            last_bbox = None  # Reset last_bbox for new tracking
            print(f"✅ New ROI selected at frame {frame_num} - continuing tracking...")
            csv_writer.writerow([frame_num, bbox[0], bbox[1], bbox[2], bbox[3], "manual"])
            continue

    if key == 27:  # ESC to quit
        break
    elif key == ord(" "):  # SPACE = select/reset ROI
        bbox = cv2.selectROI("Tracking", frame, fromCenter=False, showCrosshair=True)
        tracker = cv2.TrackerCSRT_create()
        tracker.init(frame, bbox)
        tracker_initialized = True
        pause = False
        last_bbox = None  # Reset last_bbox for new tracking
        print(f"✅ ROI selected at frame {frame_num} - starting tracking...")
        csv_writer.writerow([frame_num, bbox[0], bbox[1], bbox[2], bbox[3], "manual"])
    elif key == ord("a"):  # 'a' = step forward one frame
        ret, frame = video.read()
        if not ret:
            break
        frame_num += 1
        print(f"Stepped to frame {frame_num}")
        
        if not tracker_initialized:
            cv2.putText(frame, f"Frame {frame_num} - Press SPACE to select ROI when Ronaldo appears",
                        (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        else:
            cv2.putText(frame, f"Frame {frame_num} - Press SPACE to reset ROI",
                        (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
        
        csv_writer.writerow([frame_num, -1, -1, -1, -1, "step"])

csv_file.close()
video.release()
cv2.destroyAllWindows()
