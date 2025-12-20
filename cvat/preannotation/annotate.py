# type: ignore

from collections import defaultdict
from typing import Optional
from ultralytics import YOLO

print("Loading YOLO model...")
model_path = "yolo11s.pt"
model = YOLO(model_path)
model.to('cuda')
print("Model loaded.")

def preannotate(video_path, tracker_config: Optional[str] = "bytetrack.yaml"):
    tracks_data = defaultdict(dict)
    frame_count = 0

    tracking_results = model.track(
        source=video_path,
        classes=[0],        # Only Person class
        half=True,          # FP16 inference
        conf=0.25,
        iou=0.45,
        imgsz=640,
        device=0,
        stream=True,
        persist=True,
        tracker=tracker_config,
        verbose=False,
        show=False
    )

    for frame_idx, result in enumerate(tracking_results):
        frame_count += 1
        
        if result.boxes.id is not None:
            for track_id, bbox, conf in zip(
                result.boxes.id.int().cpu().tolist(),
                result.boxes.xyxy.cpu().numpy(),
                result.boxes.conf.cpu().numpy()
            ):
                tracks_data[track_id][frame_idx] = {
                    "bbox": bbox.tolist(),
                    "conf": float(conf)
                }
    return tracks_data, frame_count