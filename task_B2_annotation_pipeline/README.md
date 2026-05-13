# Offline Annotation Pipeline for Traffic Video Data

This repository contains the complete workflow and toolset for offline/local data annotation of traffic video frames for the G-TRISP project at SVNIT Surat.

## Pipeline Architecture

```text
+-----------------------+
|  traffic_video.mp4    |
+-----------------------+
            │
            ▼  (extract_frames.py)
+-----------------------+
|  Extracted JPEGs      |  --> outputs/frames/*.jpg
+-----------------------+
            │
            ▼  (Import to Label Studio Localhost)
+-----------------------+
| Label Studio Offline  |  --> Apply label_config.xml
+-----------------------+
            │
            ▼  (Manual Bounding Box Annotation & Export)
+-----------------------+
|   raw_export.json     |  --> outputs/raw_export.json
+-----------------------+
            │
            ▼  (convert_annotations.py)
+-----------------------+-----------------------+
|      YOLO Format      |      COCO Format      |
|  outputs/yolo/*.txt   | outputs/coco/*.json   |
+-----------------------+-----------------------+
```

## Part 1: Label Studio Offline Setup

Label Studio is an open-source data labeling tool. Since traffic videos can be heavy and require precise frame-level boundaries, we set it up to run entirely locally/offline without external network calls.

### Installation & Launch

1. **Install dependencies**:
   Ensure your virtual environment is active, then install Label Studio via pip:
   ```bash
   pip install -r requirements.txt
   ```
   *(Or run `pip install label-studio` directly)*

2. **Launch locally**:
   Start the application locally on your machine:
   ```bash
   label-studio start
   ```
   This will automatically open your default browser to `http://localhost:8080`.

### Creating a Project & Importing Data

1. Click **Create Project** in the Label Studio interface. Name it `G-TRISP Traffic Annotation`.
2. Go to the **Data Import** tab. Instead of uploading a heavy raw video file, upload the JPEG frames generated inside `outputs/frames/`.
3. Go to the **Labeling Setup** tab. Select **Custom Template** and paste the content of `label_config.xml` provided in this directory. Click **Save**.

---

## Part 2: Extracting Frames (`extract_frames.py`)

Label Studio performs far better and with lower latency when annotating static image frames compared to seeking inside compressed MP4 videos.

Run the extraction script to read `../data/traffic_video.mp4` and extract frames at regular intervals:

```bash
python extract_frames.py
```

### Configuration
Inside `extract_frames.py`, you can easily customize:
- `START_FRAME` : Frame offset to start extraction (default: `0`).
- `END_FRAME` : Boundary to stop extraction (default: `300`). Set to `None` for full video.
- `FRAME_INTERVAL` : Subsampling rate (default: `10` extracts every 10th frame).

Outputs are written directly to `outputs/frames/`.

---

## Part 3: Labeling & Exporting

1. Open a task (frame) in Label Studio.
2. Select the corresponding vehicle class from the defined set:
   - **Vehicles**: `car`, `truck`, `bus`, `motorcycle`, `bicycle`, `auto_rickshaw`, `tempo`
   - **Contextual Objects**: `pedestrian`, `traffic_sign`, `traffic_light`
3. Draw tight bounding boxes around targets.
4. Once completed, click **Export** from the project dashboard.
5. Choose **JSON** format and save the downloaded file as `outputs/raw_export.json`.

*(Note: A pre-annotated demonstration file `outputs/raw_export.json` has been supplied to demonstrate downstream conversion capabilities immediately).*

---

## Part 4: Output Conversion (`convert_annotations.py`)

Machine learning models require specialized boundary formats. Run the conversion script to parse the raw Label Studio JSON export into standard downstream formats:

```bash
python convert_annotations.py
```

### Formats Generated

1. **YOLO Format (`outputs/yolo/`)**:
   - `classes.txt`: Ordered list mapping class indices to string names.
   - `*.txt`: One text file per image containing space-separated rows: `<class_index> <center_x> <center_y> <width> <height>`. All bounding box coordinates are normalized floats from `0.0` to `1.0`.

2. **COCO Format (`outputs/coco/`)**:
   - `annotations.json`: A unified standard COCO format JSON detailing `"images"`, mapped `"categories"`, and absolute pixel `"annotations"` mapping bounding boxes as `[x_min, y_min, width, height]`.

### Summary Breakdown Output
Running the script outputs an immediate audit report summarizing total processed frames, aggregated target counts, and category-level distribution.
