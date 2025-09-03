import utils.transport
import utils.session
import cv2
import os

def cut_video(input_path, output_path, start_time=0, end_time=20):
    """
    Cut video from start_time to end_time (in seconds)
    
    Args:
        input_path: Path to input video file
        output_path: Path to output video file
        start_time: Start time in seconds (default: 0)
        end_time: End time in seconds (default: 20)
    """
    
    # Open input video
    cap = cv2.VideoCapture(input_path)
    if not cap.isOpened():
        print(f"❌ Error: Could not open video file: {input_path}")
        return False
    
    # Get video properties
    fps = int(cap.get(cv2.CAP_PROP_FPS))
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    
    print(f"📹 Video Info:")
    print(f"   FPS: {fps}")
    print(f"   Resolution: {width}x{height}")
    print(f"   Duration: {end_time - start_time} seconds")
    
    # Calculate frame numbers
    start_frame = int(start_time * fps)
    end_frame = int(end_time * fps)
    total_frames = end_frame - start_frame
    
    # Setup video writer
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
    
    # Set start position
    cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame)
    
    frame_count = 0
    print(f"✂️  Cutting video from {start_time}s to {end_time}s...")
    
    while frame_count < total_frames:
        ret, frame = cap.read()
        if not ret:
            break
            
        # Write frame to output
        out.write(frame)
        frame_count += 1
        
        # Show progress
        if frame_count % fps == 0:  # Every second
            progress = (frame_count / total_frames) * 100
            print(f"   Progress: {progress:.1f}% ({frame_count}/{total_frames} frames)")
    
    # Cleanup
    cap.release()
    out.release()
    
    print(f"✅ Video cut successfully!")
    print(f"   Output saved to: {output_path}")
    print(f"   Frames processed: {frame_count}")
    
    return True

def main():
    # --- SETTINGS ---
    input_video = "ronaldomatch.mp4"          # Change this to your input video
    output_video = "output_cut.mp4"    # Output filename
    start_seconds = 0                   # Start time (0 seconds)
    end_seconds = 20                    # End time (20 seconds)
    
    # Check if input file exists
    if not os.path.exists(input_video):
        print(f"❌ Error: Input video not found: {input_video}")
        print("   Please change 'input_video' to your actual video file path")
        return
    
    # Cut the video
    success = cut_video(input_video, output_video, start_seconds, end_seconds)
    
    if success:
        print(f"\n🎉 Video cutting completed!")
        print(f"   Input: {input_video}")
        print(f"   Output: {output_video}")
        print(f"   Duration: {end_seconds - start_seconds} seconds")
    else:
        print("❌ Video cutting failed!")

if __name__ == "__main__":
    main() 