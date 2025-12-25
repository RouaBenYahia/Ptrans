from cvat_sdk import models
def create_cvat_tracks_from_detection(tracks_data, person_label_id, keyframe_interval=30):
    """
       Adapter function to convert detection tracking data into CVAT LabeledTrackRequest format.
    """
    cvat_tracks = []
    for _, frames in tracks_data.items():
        sorted_frames = sorted(frames.keys())
        first_frame = sorted_frames[0]
        last_frame = sorted_frames[-1]
        
        shapes = []
        for frame_idx in sorted_frames:
            # Create a keyframe only at specified intervals
            if frame_idx != first_frame and frame_idx != last_frame and (frame_idx - first_frame) % keyframe_interval != 0:
                continue
            x1, y1, x2, y2 = frames[frame_idx]["bbox"]
            
            # Create TrackedShapeRequest for each frame
            shapes.append(
                models.TrackedShapeRequest(
                    type="rectangle",
                    frame=frame_idx,
                    points=[float(x1), float(y1), float(x2), float(y2)],
                    outside=frame_idx == last_frame,
                    occluded=False,
                )
            )
        
        # Create LabeledTrackRequest for the track
        cvat_tracks.append(
            models.LabeledTrackRequest(
                label_id=person_label_id,
                frame=sorted_frames[0],
                shapes=shapes
            )
        )
    return cvat_tracks