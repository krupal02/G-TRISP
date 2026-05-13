# Vehicle Tracking and Trajectory Extraction Pipeline

This repository contains the solution for **Task B1**, which implements a vehicle detection, tracking, and trajectory extraction pipeline for the G-TRISP project using the provided traffic video.

## Features

- **Detection**: Uses the state-of- শতাব্দীর art pretrained **YOLOv8** (`yolov8n.pt`) model to accurately identify vehicles.
- **Tracking**: Implements **ByteTrack**, a robust multi-object tracking algorithm seamlessly integrated into Ultralytics, enabling consistent ID assignment across video frames.
- **Trajectory Extraction**: Calculates and stores bounding boxes, vehicle class, confidence score, and center coordinate (centroid) representing the trajectory of each vehicle.
- **Visualization**: Generates an annotated video with bounding boxes, distinct tracker ID colors, and historical trajectory tails for each vehicle, as well as a single static image plotting all trajectories over the background frame.

## Setup & Requirements

1. **Python Environment**: Ensure you are using Python 3.8+.
2. **Dependencies**: Install the required Python libraries using the `requirements.txt` file.

```bash
pip install -r requirements.txt
```

## Running the Pipeline

The pipeline is entirely contained within `track.py`. You can adjust parameters, such as the frames you wish to process, directly at the top of the file.

### Configuration

Open `track.py` and modify the following global variables at the top of the script if necessary:
- `START_FRAME`: Frame number where processing will start (default: `0`).
- `END_FRAME`: Frame number where processing will stop (default: `300`). Set to a large number or `None` to process the entire video.
- `VIDEO_PATH`: Path to the input traffic video. (default: `../data/traffic_video.mp4`)

### Execution

Run the processing script using:

```bash
python track.py
```

## Outputs Format

All generated artifacts are saved to the `outputs/` directory inside `task_B1_vehicle_tracking`.

1. **`outputs/annotated_video.mp4`**
   - An annotated MP4 video highlighting detected vehicles.
   - Includes bounding boxes, dynamic ID tails (trajectories), persistent Tracker IDs, vehicle class, and confidence score on each frame.

2. **`outputs/trajectory.csv`**
   - A structured CSV detailing each vehicle's parameters frame by frame.
   - **Columns**: `frame_number`, `track_id`, `vehicle_class`, `bbox_x1`, `bbox_y1`, `bbox_x2`, `bbox_y2`, `centroid_x`, `centroid_y`, `confidence`.

3. **`outputs/trajectory_plot.png`**
   - A static Matplotlib-generated image overlaying the recorded tracks of all IDs over the first processed frame.
