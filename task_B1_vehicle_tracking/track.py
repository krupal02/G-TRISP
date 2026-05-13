import cv2
import numpy as np
import pandas as pd
from ultralytics import YOLO
from pathlib import Path
from tqdm import tqdm
import matplotlib.pyplot as plt

# Configuration
START_FRAME = 0
END_FRAME = 300  # Adjust as needed
VIDEO_PATH = Path("../data/traffic_video.mp4")
OUTPUT_DIR = Path("outputs")
MODEL_NAME = "yolov8n.pt"

# COCO Class IDs for vehicles: bicycle(1), car(2), motorcycle(3), bus(5), truck(7)
VEHICLE_CLASSES = [1, 2, 3, 5, 7]

def generate_colors(num_colors):
    """Generate a list of distinct colors."""
    np.random.seed(42)
    return np.random.randint(0, 255, size=(num_colors, 3), dtype="uint8")

def main():
    # Ensure output directory exists
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    # Resolve paths to absolute to avoid issues
    video_file = VIDEO_PATH.resolve()
    
    if not video_file.exists():
        raise FileNotFoundError(f"Video file not found at {video_file}. Please check the path.")

    # Load YOLO model
    print(f"Loading YOLO model: {MODEL_NAME}")
    model = YOLO(MODEL_NAME)
    
    # Open video
    cap = cv2.VideoCapture(str(video_file))
    if not cap.isOpened():
        raise RuntimeError(f"Failed to open video file {video_file}")
    
    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    # Adjust END_FRAME if necessary
    end_frame = END_FRAME if END_FRAME is not None and END_FRAME < total_frames else total_frames
    
    print(f"Video Info: {width}x{height} @ {fps}fps, Total Frames: {total_frames}")
    print(f"Processing frames {START_FRAME} to {end_frame}...")
    
    # Video Writer
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out_video_path = OUTPUT_DIR / "annotated_video.mp4"
    out = cv2.VideoWriter(str(out_video_path), fourcc, fps, (width, height))
    
    # Pre-generate colors for track IDs
    colors = generate_colors(10000)
    
    trajectory_data = []
    
    # For trajectory visualization
    trajectories = {}
    bg_frame = None

    cap.set(cv2.CAP_PROP_POS_FRAMES, START_FRAME)
    
    # Set up progress bar
    num_frames_to_process = end_frame - START_FRAME
    
    for frame_idx in tqdm(range(START_FRAME, end_frame), desc="Processing Frames"):
        ret, frame = cap.read()
        if not ret:
            print("Failed to read frame or end of video reached prematurely.")
            break
            
        if bg_frame is None:
            bg_frame = frame.copy() # Save first frame for trajectory plotting
            
        # Run detection & tracking with ByteTrack
        results = model.track(
            frame, 
            persist=True, 
            classes=VEHICLE_CLASSES, 
            verbose=False, 
            tracker="bytetrack.yaml"
        )
        
        annotated_frame = frame.copy()
        
        # Check if boxes and track IDs exist
        if results[0].boxes is not None and results[0].boxes.id is not None:
            boxes = results[0].boxes.xyxy.cpu().numpy()
            track_ids = results[0].boxes.id.int().cpu().tolist()
            class_ids = results[0].boxes.cls.int().cpu().tolist()
            confidences = results[0].boxes.conf.cpu().numpy()
            
            for box, track_id, class_id, conf in zip(boxes, track_ids, class_ids, confidences):
                x1, y1, x2, y2 = map(int, box)
                cx = int((x1 + x2) / 2)
                cy = int((y1 + y2) / 2)
                
                class_name = model.names[class_id]
                
                # Append to trajectory data
                trajectory_data.append({
                    "frame_number": frame_idx,
                    "track_id": track_id,
                    "vehicle_class": class_name,
                    "bbox_x1": x1,
                    "bbox_y1": y1,
                    "bbox_x2": x2,
                    "bbox_y2": y2,
                    "centroid_x": cx,
                    "centroid_y": cy,
                    "confidence": float(conf)
                })
                
                # Update trajectory points for plotting
                if track_id not in trajectories:
                    trajectories[track_id] = []
                trajectories[track_id].append((cx, cy))
                
                # Draw bounding box and label
                color = [int(c) for c in colors[track_id % len(colors)]]
                cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), color, 2)
                
                label = f"ID: {track_id} {class_name} {conf:.2f}"
                (w, h), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
                cv2.rectangle(annotated_frame, (x1, y1 - 20), (x1 + w, y1), color, -1)
                cv2.putText(annotated_frame, label, (x1, y1 - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
                
                # Draw trajectory tail on video
                tail_points = trajectories[track_id][-30:] # Draw last 30 points
                for i in range(1, len(tail_points)):
                    cv2.line(annotated_frame, tail_points[i-1], tail_points[i], color, 2)
                
        out.write(annotated_frame)
        
    cap.release()
    out.release()
    
    print(f"Annotated video saved to {out_video_path}")
    
    # Save CSV
    df = pd.DataFrame(trajectory_data)
    csv_path = OUTPUT_DIR / "trajectory.csv"
    df.to_csv(csv_path, index=False)
    print(f"Trajectory data saved to {csv_path}")
    
    # Plot Trajectories
    print("Generating trajectory plot...")
    plt.figure(figsize=(12, 8))
    
    # Convert BGR to RGB for matplotlib plotting
    if bg_frame is not None:
        bg_rgb = cv2.cvtColor(bg_frame, cv2.COLOR_BGR2RGB)
        plt.imshow(bg_rgb)
    
    for track_id, points in trajectories.items():
        if len(points) > 1:
            x_coords = [p[0] for p in points]
            y_coords = [p[1] for p in points]
            
            # Use same color as bounding box (converted to float in [0, 1] for matplotlib)
            color = [c/255.0 for c in colors[track_id % len(colors)]]
            color_rgb = (color[2], color[1], color[0]) # BGR to RGB
            
            plt.plot(x_coords, y_coords, color=color_rgb, linewidth=2, alpha=0.7)
            
    plt.title("Vehicle Trajectories")
    plt.axis("off")
    plot_path = OUTPUT_DIR / "trajectory_plot.png"
    plt.savefig(plot_path, bbox_inches='tight', dpi=300)
    plt.close()
    print(f"Trajectory plot saved to {plot_path}")
    
    print("Processing complete!")

if __name__ == "__main__":
    main()
