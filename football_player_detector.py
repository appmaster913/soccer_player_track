#!/usr/bin/env python3
"""
Football Player Position Detection System
Detects player positions and adds text glow effects above them
"""

import cv2
import numpy as np
import mediapipe as mp
import argparse
from typing import List, Tuple, Dict

class FootballPlayerDetector:
    def __init__(self):
        """Initialize player detector with MediaPipe pose detection"""
        try:
            # Initialize pose detection for full body
            self.mp_pose = mp.solutions.pose
            self.pose = self.mp_pose.Pose(
                static_image_mode=False,
                model_complexity=2,  # Increased for better accuracy
                smooth_landmarks=True,
                min_detection_confidence=0.6,  # Increased for better stability
                min_tracking_confidence=0.6
            )
            print("✅ MediaPipe pose detection initialized")
        except Exception as e:
            print(f"❌ Error initializing MediaPipe: {e}")
            self.pose = None
            
        # Tracking settings
        self.tracked_players = {}
        self.player_id_counter = 0
        
        # Text positioning settings
        self.text_offset_y = -80  # Pixels above player head
        
        # Smoothing and interpolation settings
        self.position_history = {}  # Store position history for smoothing
        self.smoothing_window = 5   # Number of frames to average for smoothing
        self.interpolation_frames = 3  # Frames to interpolate between detections
        
    def detect_players(self, frame: np.ndarray) -> List[Dict]:
        """Detect players using MediaPipe pose detection"""
        if self.pose is None:
            return []
            
        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Detect pose
        results = self.pose.process(rgb_frame)
        
        players = []
        if results.pose_landmarks:
            # Get key body landmarks
            landmarks = results.pose_landmarks.landmark
            h, w, _ = frame.shape
            
            # Calculate player position from key body points
            key_points = [0, 11, 12, 23, 24]  # nose, shoulders, hips
            valid_points = []
            
            for point_idx in key_points:
                if point_idx < len(landmarks):
                    landmark = landmarks[point_idx]
                    if landmark.visibility > 0.5:
                        x = int(landmark.x * w)
                        y = int(landmark.y * h)
                        valid_points.append((x, y))
            
            if len(valid_points) >= 3:
                # Calculate player bounding box
                x_coords = [p[0] for p in valid_points]
                y_coords = [p[1] for p in valid_points]
                
                x_min, x_max = min(x_coords), max(x_coords)
                y_min, y_max = min(y_coords), max(y_coords)
                
                # Use nose position (landmark 0) for head positioning
                nose_landmark = landmarks[0]
                if nose_landmark.visibility > 0.5:
                    head_x = int(nose_landmark.x * w)
                    head_y = int(nose_landmark.y * h)
                    
                    # Calculate confidence
                    confidence = min(1.0, len(valid_points) / 5.0)
                    
                    players.append({
                        'bbox': (x_min, y_min, x_max - x_min, y_max - y_min),
                        'center': (head_x, head_y),  # Use head position
                        'confidence': confidence
                    })
                    
        return players
        
    def track_players(self, players: List[Dict]) -> List[Dict]:
        """Track players across frames"""
        current_players = set()
        tracked_players = []
        
        for player in players:
            center = player['center']
            
            # Find closest tracked player
            min_distance = float('inf')
            closest_id = None
            
            for player_id, tracked_player in self.tracked_players.items():
                tracked_center = tracked_player['center']
                distance = np.sqrt((center[0] - tracked_center[0])**2 + 
                                 (center[1] - tracked_center[1])**2)
                                 
                if distance < 150 and distance < min_distance:
                    min_distance = distance
                    closest_id = player_id
                    
            if closest_id is not None:
                # Update existing track
                self.tracked_players[closest_id].update({
                    'bbox': player['bbox'],
                    'center': center,
                    'confidence': player['confidence'],
                    'frame_count': self.tracked_players[closest_id].get('frame_count', 0) + 1
                })
                player['track_id'] = closest_id
                current_players.add(closest_id)
            else:
                # Create new track
                new_id = self.player_id_counter
                self.player_id_counter += 1
                self.tracked_players[new_id] = {
                    'bbox': player['bbox'],
                    'center': center,
                    'confidence': player['confidence'],
                    'frame_count': 1
                }
                player['track_id'] = new_id
                current_players.add(new_id)
                
            tracked_players.append(player)
            
        # Remove old tracks
        old_tracks = [player_id for player_id in self.tracked_players.keys() 
                     if player_id not in current_players]
        for player_id in old_tracks:
            del self.tracked_players[player_id]
            
        return tracked_players
        
    def smooth_position(self, player_id: int, current_pos: Tuple[int, int]) -> Tuple[int, int]:
        """Apply smoothing to player position using moving average"""
        if player_id not in self.position_history:
            self.position_history[player_id] = []
            
        # Add current position to history
        self.position_history[player_id].append(current_pos)
        
        # Keep only recent positions for smoothing
        if len(self.position_history[player_id]) > self.smoothing_window:
            self.position_history[player_id].pop(0)
            
        # Calculate smoothed position using moving average
        if len(self.position_history[player_id]) > 1:
            x_coords = [pos[0] for pos in self.position_history[player_id]]
            y_coords = [pos[1] for pos in self.position_history[player_id]]
            
            smoothed_x = int(sum(x_coords) / len(x_coords))
            smoothed_y = int(sum(y_coords) / len(y_coords))
            
            return (smoothed_x, smoothed_y)
        
        return current_pos
        
    def interpolate_position(self, player_id: int, target_pos: Tuple[int, int], 
                           current_frame: int, last_detection_frame: int) -> Tuple[int, int]:
        """Interpolate between last known position and target position"""
        if player_id not in self.position_history or not self.position_history[player_id]:
            return target_pos
            
        # Get last known position
        last_pos = self.position_history[player_id][-1]
        
        # Calculate frames since last detection
        frames_diff = current_frame - last_detection_frame
        
        if frames_diff <= 0:
            return target_pos
            
        # Linear interpolation
        if frames_diff <= self.interpolation_frames:
            # Smooth transition over interpolation frames
            progress = frames_diff / self.interpolation_frames
            
            interpolated_x = int(last_pos[0] + (target_pos[0] - last_pos[0]) * progress)
            interpolated_y = int(last_pos[1] + (target_pos[1] - last_pos[1]) * progress)
            
            return (interpolated_x, interpolated_y)
        
        return target_pos
        
    def get_smooth_player_position(self, player_id: int, current_pos: Tuple[int, int], 
                                 current_frame: int, last_detection_frame: int) -> Tuple[int, int]:
        """Get smoothed and interpolated position for natural text movement"""
        # First apply smoothing
        smoothed_pos = self.smooth_position(player_id, current_pos)
        
        # Then apply interpolation
        final_pos = self.interpolate_position(player_id, smoothed_pos, current_frame, last_detection_frame)
        
        return final_pos
        
    def generate_player_text(self, player_data: Dict) -> str:
        """Generate text for a detected player"""
        track_id = player_data.get('track_id', 0)
        # For multiple players, use different naming schemes
        if track_id < 7:  # Limit to 7 players
            player_names = ["RONALDO", "MESSI", "NEYMAR", "MBAPPE", "HAALAND", "VINICIUS", "BENZEMA"]
            return player_names[track_id]
        else:
            return f"PLAYER {track_id + 1}"
        
    def _draw_text_with_glow(self, frame: np.ndarray, text: str, position: Tuple[int, int], 
                             color: Tuple[int, int, int], font_size: int) -> np.ndarray:
        """Draw text with After Effects Deep Glow plugin + BCC drop shadow effects"""
        x, y = position
        
        # Font settings
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = font_size / 30.0
        thickness = max(3, int(font_size / 12))  # Thicker for better glow effect
        
        # Get text size for centering
        (text_width, text_height), baseline = cv2.getTextSize(text, font, font_scale, thickness)
        
        # Center text horizontally
        x = int(x - text_width // 2)
        
        # === AFTER EFFECTS DEEP GLOW PLUGIN SIMULATION ===
        
        # 1. BCC DROP SHADOW (Professional shadow effect)
        shadow_color = (0, 0, 0)  # Pure black
        shadow_offset = 12
        shadow_blur = 8  # Multiple shadow layers for blur effect
        
        # Create blurred shadow effect
        for i in range(shadow_blur):
            offset_factor = shadow_offset + (i * 0.8)
            shadow_alpha = max(0.1, 0.9 - (i * 0.1))
            
            shadow_color_with_alpha = (
                int(shadow_color[0] * shadow_alpha),
                int(shadow_color[1] * shadow_alpha),
                int(shadow_color[2] * shadow_alpha)
            )
            
            cv2.putText(frame, text, (x + int(offset_factor), y + int(offset_factor)), 
                       font, font_scale, shadow_color_with_alpha, thickness)
        
        # 2. DEEP GLOW - OUTER DIFFUSION (Like Deep Glow plugin)
        # Multiple glow passes with different intensities and spreads
        
        # Pass 1: Ultra-wide outer glow (very soft, large spread)
        for i in range(1, 20):  # 20 layers for ultra-soft diffusion
            offset = int(i * 1.2)
            alpha = max(0.05, 0.6 - (i * 0.03))  # Very soft outer glow
            
            glow_color = (
                int(color[0] * alpha),
                int(color[1] * alpha),
                int(color[2] * alpha)
            )
            
            # 360-degree glow spread
            cv2.putText(frame, text, (x + offset, y + offset), 
                       font, font_scale, glow_color, thickness)
            cv2.putText(frame, text, (x - offset, y - offset), 
                       font, font_scale, glow_color, thickness)
            cv2.putText(frame, text, (x + offset, y - offset), 
                       font, font_scale, glow_color, thickness)
            cv2.putText(frame, text, (x - offset, y + offset), 
                       font, font_scale, glow_color, thickness)
        
        # Pass 2: Medium glow (balanced intensity)
        for i in range(1, 12):  # 12 layers for medium glow
            offset = int(i * 1.0)
            alpha = max(0.15, 0.75 - (i * 0.05))
            
            glow_color = (
                int(color[0] * alpha),
                int(color[1] * alpha),
                int(color[2] * alpha)
            )
            
            # Cross-pattern glow
            cv2.putText(frame, text, (x + offset, y), 
                       font, font_scale, glow_color, thickness)
            cv2.putText(frame, text, (x - offset, y), 
                       font, font_scale, glow_color, thickness)
            cv2.putText(frame, text, (x, y + offset), 
                       font, font_scale, glow_color, thickness)
            cv2.putText(frame, text, (x, y - offset), 
                       font, font_scale, glow_color, thickness)
        
        # Pass 3: Inner glow (high intensity, close to text)
        for i in range(1, 6):  # 6 layers for inner glow
            offset = int(i * 0.6)
            alpha = max(0.4, 0.9 - (i * 0.1))
            
            glow_color = (
                int(color[0] * alpha),
                int(color[1] * alpha),
                int(color[2] * alpha)
            )
            
            cv2.putText(frame, text, (x + offset, y + offset), 
                       font, font_scale, glow_color, thickness)
        
        # 3. HIGHLIGHT LAYER (Like Deep Glow's highlight feature)
        highlight_color = (
            min(255, int(color[0] * 1.3)),  # Brighter than base color
            min(255, int(color[1] * 1.3)),
            min(255, int(color[2] * 1.3))
        )
        
        # Small highlight offset for depth
        highlight_offset = 2
        cv2.putText(frame, text, (x - highlight_offset, y - highlight_offset), 
                   font, font_scale, highlight_color, thickness)
        
        # 4. MAIN TEXT (Solid, crisp)
        cv2.putText(frame, text, (x, y), font, font_scale, color, thickness)
        
        return frame
        
    def _draw_text_with_professional_style(self, frame: np.ndarray, text: str, position: Tuple[int, int], 
                                          font_size: int = 50, player_color: Tuple[int, int, int] = (0, 255, 0)) -> np.ndarray:
        """Draw player text with clean, crisp appearance using player-specific color"""
        x, y = position
        
        # Font settings for bold uppercase
        font = cv2.FONT_HERSHEY_DUPLEX  # Bold, clean font
        font_scale = font_size / 30.0
        thickness = max(3, int(font_size / 15))
        
        # Get text size for centering
        (text_width, text_height), baseline = cv2.getTextSize(text, font, font_scale, thickness)
        
        # Center text horizontally
        x = int(x - text_width // 2)
        
        # Use player-specific color
        text_color = player_color  # BGR format
        
        # === CLEAN TEXT ONLY ===
        
        # Draw main text (solid, crisp, no blur)
        cv2.putText(frame, text, (x, y), font, font_scale, text_color, thickness)
        
        return frame
        
    def _add_text_overlay(self, frame: np.ndarray, players: List[Dict], 
                          text_color: str = 'white', font_size: int = 30, 
                          text_style: str = 'glow') -> np.ndarray:
        """Add text overlay above detected players with different style options"""
        annotated_frame = frame.copy()
        
        for player in players:
            # Generate text for this player
            text = self.generate_player_text(player)
            
            # Calculate text position above player's head
            head_x, head_y = player['center']
            text_x = head_x
            text_y = head_y + self.text_offset_y  # Position above head
            
            # Ensure text doesn't go off-screen at the top
            min_text_y = font_size + 20  # Minimum distance from top
            text_y = max(text_y, min_text_y)
            
            # Get player-specific color
            track_id = player.get('track_id', 0)
            player_color = self.get_player_color(track_id)
            
            # Apply different text styles
            if text_style == 'professional':
                # Use professional style with gradient background and 3D effect
                annotated_frame = self._draw_text_with_professional_style(
                    annotated_frame, text, (text_x, text_y), font_size, player_color
                )
            elif text_style == 'glow':
                # Use Deep Glow + BCC drop shadow effect with player color
                annotated_frame = self._draw_text_with_glow(
                    annotated_frame, text, (text_x, text_y), player_color, font_size
                )
            else:  # simple style
                # Simple text with basic glow using player color
                annotated_frame = self._draw_text_with_glow(
                    annotated_frame, text, (text_x, text_y), player_color, font_size
                )
            
        return annotated_frame
        
    def _draw_detections(self, frame: np.ndarray, players: List[Dict]) -> np.ndarray:
        """Draw player detections on frame - NO VISUAL MARKERS"""
        # Return frame without any visual markers
        return frame.copy()
        
    def create_text_overlay_video(self, input_path: str, output_path: str, 
                                 text_color: str = 'white', font_size: int = 30, 
                                 frame_interval: int = 5, text_style: str = 'glow') -> bool:  # Reduced interval for smoother movement
        """Create a video with text overlay above detected players"""
        try:
            print(f"🎬 Creating text overlay video: {input_path} -> {output_path}")
            
            cap = cv2.VideoCapture(input_path)
            if not cap.isOpened():
                print(f"❌ Error opening video: {input_path}")
                return False
                
            # Get video properties
            fps = cap.get(cv2.CAP_PROP_FPS)
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            
            print(f"📹 Video: {width}x{height}, {fps} FPS, {total_frames} frames")
            print(f"✨ Text overlay: {text_color} text, {font_size}px font")
            print(f"🔄 Processing every {frame_interval} frames for smooth movement")
            
            # Initialize video writer
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            writer = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
            
            frame_idx = 0
            total_players = 0
            last_tracked_players = []  # Keep track of last detected players
            last_detection_frame = 0   # Track when last detection occurred
            
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                    
                # Process every Nth frame for detection (more frequent for smoother movement)
                if frame_idx % frame_interval == 0:
                    # Detect players
                    players = self.detect_players(frame)
                    
                    # Track players
                    tracked_players = self.track_players(players)
                    
                    # Update last tracked players and detection frame
                    if tracked_players:
                        last_tracked_players = tracked_players
                        last_detection_frame = frame_idx
                        total_players += len(tracked_players)
                    
                    # Print progress
                    if frame_idx % (frame_interval * 10) == 0:
                        print(f"📊 Frame {frame_idx}/{total_frames}: {len(tracked_players)} players detected")
                
                # ALWAYS add text overlay using smoothed and interpolated positions
                if last_tracked_players:
                    # Create a copy of players with smoothed positions
                    smoothed_players = []
                    for player in last_tracked_players:
                        player_id = player.get('track_id', 0)
                        current_pos = player['center']
                        
                        # Get smoothed and interpolated position
                        smooth_pos = self.get_smooth_player_position(
                            player_id, current_pos, frame_idx, last_detection_frame
                        )
                        
                        # Create player data with smoothed position
                        smoothed_player = player.copy()
                        smoothed_player['center'] = smooth_pos
                        smoothed_players.append(smoothed_player)
                    
                    # Add text overlay with smoothed positions
                    frame = self._add_text_overlay(
                        frame, smoothed_players, text_color, font_size, text_style
                    )
                
                # Write EVERY frame to maintain video length
                writer.write(frame)
                frame_idx += 1
                
            cap.release()
            writer.release()
            
            print(f"✅ Text overlay video created: {output_path}")
            print(f"🎯 Total players detected: {total_players}")
            print(f"📹 Output video: {frame_idx} frames (same length as input)")
            print(f"✨ Text displayed continuously with smooth movement")
            return True
                
        except Exception as e:
            print(f"❌ Error creating text overlay video: {str(e)}")
            return False

    def get_player_color(self, track_id: int) -> Tuple[int, int, int]:
        """Get unique color for each player"""
        # BGR color format - different colors for each player
        player_colors = [
            (0, 255, 0),    # RONALDO - Bright Green
            (255, 0, 0),    # MESSI - Blue
            (0, 255, 255),  # NEYMAR - Yellow
            (0, 165, 255),  # MBAPPE - Orange
            (255, 0, 255),  # HAALAND - Magenta
            (255, 255, 0),  # VINICIUS - Cyan
            (0, 0, 255),    # BENZEMA - Red
        ]
        
        if track_id < len(player_colors):
            return player_colors[track_id]
        else:
            # Default color for additional players
            return (255, 255, 255)  # White

def main():
    """Main function for command line usage"""
    parser = argparse.ArgumentParser(description='Football Player Position Detection with Text Overlay')
    parser.add_argument('input', help='Input video file')
    parser.add_argument('--output', help='Output video file (optional)')
    parser.add_argument('--text-color', default='white', 
                       choices=['white', 'red', 'blue', 'green', 'yellow', 'orange'],
                       help='Text color for overlay')
    parser.add_argument('--font-size', type=int, default=30, help='Font size for text overlay')
    parser.add_argument('--text-style', default='glow', 
                       choices=['glow', 'professional', 'simple'],
                       help='Text style: glow (Deep Glow effect), professional (gradient+3D), or simple')
    parser.add_argument('--frame-interval', type=int, default=5, help='Process every Nth frame (lower = smoother movement)')
    
    args = parser.parse_args()
    
    # Initialize detector
    detector = FootballPlayerDetector()
    
    # Create video with text overlay
    success = detector.create_text_overlay_video(
        input_path=args.input,
        output_path=args.output or 'output_with_text.mp4',
        text_color=args.text_color,
        font_size=args.font_size,
        frame_interval=args.frame_interval,
        text_style=args.text_style
    )
    
    if success:
        print("🎉 Text overlay video created successfully!")
    else:
        print("❌ Failed to create text overlay video")

if __name__ == "__main__":
    main() 