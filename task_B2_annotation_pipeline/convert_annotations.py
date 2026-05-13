import json
from pathlib import Path
from collections import Counter

# Define class mapping exactly as requested to ensure consistent index associations
CLASSES = [
    "car", "truck", "bus", "motorcycle", "bicycle", 
    "auto_rickshaw", "tempo", "pedestrian", "traffic_sign", "traffic_light"
]
CLASS_TO_IDX = {cls_name: idx for idx, cls_name in enumerate(CLASSES)}

# Relative paths using pathlib
INPUT_JSON = Path("outputs/raw_export.json")
YOLO_DIR = Path("outputs/yolo")
COCO_DIR = Path("outputs/coco")

def convert_label_studio_export():
    """Converts Label Studio JSON export into YOLO and COCO standard formats."""
    if not INPUT_JSON.exists():
        raise FileNotFoundError(f"Input JSON export not found at {INPUT_JSON.resolve()}")

    # Ensure targeted output directories exist
    YOLO_DIR.mkdir(parents=True, exist_ok=True)
    COCO_DIR.mkdir(parents=True, exist_ok=True)

    # Create the classes.txt file for YOLO output format
    classes_file = YOLO_DIR / "classes.txt"
    with open(classes_file, "w") as f:
        f.write("\n".join(CLASSES))

    # Read the raw JSON export from Label Studio
    with open(INPUT_JSON, "r") as f:
        data = json.load(f)

    total_images = 0
    total_bboxes = 0
    class_counts = Counter()

    # Initialize standard COCO dataset structure
    coco_output = {
        "images": [],
        "annotations": [],
        "categories": [{"id": idx, "name": cls_name} for idx, cls_name in enumerate(CLASSES)]
    }

    ann_id_counter = 1

    # Iterate through annotated tasks
    for task in data:
        image_path_str = task.get("data", {}).get("image", "")
        if not image_path_str:
            continue
            
        # Robustly parse clean filename from various potential Label Studio URI path structures
        if "=" in image_path_str:
            base_filename = image_path_str.split("=")[-1].split("/")[-1]
        else:
            base_filename = Path(image_path_str).name

        total_images += 1
        image_id = task.get("id", total_images)

        annotations = task.get("annotations", [])
        if not annotations:
            continue

        # Extract results from the first annotation task iteration
        results = annotations[0].get("result", [])
        
        yolo_lines = []
        
        # Derive dimensions (Fallback defaults to FHD if not explicitly stated in item payload)
        img_width = 1920
        img_height = 1080
        if results:
            img_width = results[0].get("original_width", 1920)
            img_height = results[0].get("original_height", 1080)

        # Register Image item inside COCO JSON structure
        coco_output["images"].append({
            "id": image_id,
            "file_name": base_filename,
            "width": img_width,
            "height": img_height
        })

        for res in results:
            # We target strictly Bounding Box annotations
            if res.get("type") != "rectanglelabels":
                continue

            val = res.get("value", {})
            labels = val.get("rectanglelabels", [])
            if not labels:
                continue

            label_name = labels[0]
            if label_name not in CLASS_TO_IDX:
                continue

            cls_idx = CLASS_TO_IDX[label_name]
            class_counts[label_name] += 1
            total_bboxes += 1

            # Label Studio stores bounding boxes using percentage floats [0.0, 100.0]
            x_pct = val.get("x", 0)
            y_pct = val.get("y", 0)
            w_pct = val.get("width", 0)
            h_pct = val.get("height", 0)

            # Convert parameters to standard YOLO normalized floats [0.0, 1.0]
            w_norm = w_pct / 100.0
            h_norm = h_pct / 100.0
            x_top_left_norm = x_pct / 100.0
            y_top_left_norm = y_pct / 100.0

            center_x = x_top_left_norm + (w_norm / 2.0)
            center_y = y_top_left_norm + (h_norm / 2.0)

            yolo_lines.append(f"{cls_idx} {center_x:.6f} {center_y:.6f} {w_norm:.6f} {h_norm:.6f}")

            # Convert parameters to standard COCO absolute integer/float boundaries [x_min, y_min, w, h]
            x_abs = x_top_left_norm * img_width
            y_abs = y_top_left_norm * img_height
            w_abs = w_norm * img_width
            h_abs = h_norm * img_height

            coco_output["annotations"].append({
                "id": ann_id_counter,
                "image_id": image_id,
                "category_id": cls_idx,
                "bbox": [round(x_abs, 2), round(y_abs, 2), round(w_abs, 2), round(h_abs, 2)],
                "area": round(w_abs * h_abs, 2),
                "iscrowd": 0
            })
            ann_id_counter += 1

        # Output explicit YOLO annotation TXT matching identical root image stem
        txt_filename = Path(base_filename).stem + ".txt"
        yolo_file_path = YOLO_DIR / txt_filename
        with open(yolo_file_path, "w") as f:
            f.write("\n".join(yolo_lines))

    # Output consolidated COCO format annotations JSON
    coco_file_path = COCO_DIR / "annotations.json"
    with open(coco_file_path, "w") as f:
        json.dump(coco_output, f, indent=2)

    # Output execution breakdown trace
    print("\n" + "="*40)
    print("      ANNOTATION CONVERSION SUMMARY      ")
    print("="*40)
    print(f"Total Images Annotated : {total_images}")
    print(f"Total Bounding Boxes   : {total_bboxes}")
    print("\nClass-wise Breakdown:")
    print("-" * 30)
    for cls_name in CLASSES:
        count = class_counts.get(cls_name, 0)
        print(f"  {cls_name:<15} : {count}")
    print("="*40)
    print(f"YOLO format saved to : {YOLO_DIR.resolve()}")
    print(f"COCO format saved to : {coco_file_path.resolve()}")

if __name__ == "__main__":
    convert_label_studio_export()
