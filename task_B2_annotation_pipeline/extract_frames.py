import cv2
from pathlib import Path
from tqdm import tqdm

# Configuration
START_FRAME = 0
END_FRAME = 300  # Set to None to process until the end of the video
FRAME_INTERVAL = 10  # Extract every 10th frame

# Paths relative to the script location
VIDEO_PATH = Path("../data/traffic_video.mp4")
OUTPUT_DIR = Path("outputs/frames")

def main():
    """Extracts frames from a video file at a specified interval and saves them as JPEGs."""
    # Resolve absolute path for the video
    video_file = VIDEO_PATH.resolve()
    if not video_file.exists():
        raise FileNotFoundError(f"Video file not found at {video_file}. Please verify the path.")

    # Create output directory if it doesn't exist
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Open video capture
    cap = cv2.VideoCapture(str(video_file))
    if not cap.isOpened():
        raise RuntimeError(f"Failed to open video file {video_file}")

    # Get video properties
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    end_frame = END_FRAME if END_FRAME is not None and END_FRAME < total_frames else total_frames

    print(f"Video Total Frames: {total_frames}")
    print(f"Extracting frames from {START_FRAME} to {end_frame} (every {FRAME_INTERVAL}th frame)...")

    # Set starting frame position
    cap.set(cv2.CAP_PROP_POS_FRAMES, START_FRAME)
    
    extracted_count = 0
    # Loop through frames using tqdm for progress visualization
    for frame_idx in tqdm(range(START_FRAME, end_frame), desc="Extracting frames"):
        ret, frame = cap.read()
        if not ret:
            print("Reached end of video or failed to read frame.")
            break
            
        # Check if the current frame matches the interval criteria
        if (frame_idx - START_FRAME) % FRAME_INTERVAL == 0:
            frame_filename = OUTPUT_DIR / f"frame_{frame_idx:06d}.jpg"
            cv2.imwrite(str(frame_filename), frame)
            extracted_count += 1

    cap.release()
    print(f"Extraction complete! Successfully saved {extracted_count} frames to {OUTPUT_DIR.resolve()}")

if __name__ == "__main__":
    main()
