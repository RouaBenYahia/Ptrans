# Video Processing Documentation

## Description
`BackgroundDetection.py` is a Python script that automatically detects periods of activity in videos and generates the corresponding clips.  
`parameters.py` is a Python file that defines the parameters used by the algorithm.  

This step  uses:  
- **OpenCV** for motion detection using background subtraction.  
- **FFmpeg** to decode and extract the relevant frames.  

---

## Prerequisites
- **Python < 3.11**
- Install the required dependencies:
```bash
pip install -r video_processing/requirements.txt
```

* **FFmpeg installation**

  On Linux:

```bash
sudo snap install ffmpeg
```

On Windows:
Download and install FFmpeg from [https://www.ffmpeg.org/download.html](https://www.ffmpeg.org/download.html) and verify the installation in PowerShell:

```powershell
ffmpeg -version
```

---

## Project Structure

```text
video_processing/
│
├─ BackgroundDetection.py   # Main script
├─ parameters.py            # Algorithm parameters
├─ recording_1080p/         # Input videos
└─ output_activity/         # Generated clips
```

---

## Usage

Run the script with an input path (either a video file or a directory containing videos):

```bash
python -m video_processing.BackgroundDetection <input_path> [options]
```

### Arguments

- `input_path` (required): Path to the input directory containing videos or path to a single video file
- `-o`, `--output` (optional): Path to the output directory. If not specified, defaults to `output_vids` in the same directory as the input

### Examples

Process all videos in a directory (output goes to `../output_vids/`):
```bash
python -m video_processing.BackgroundDetection /path/to/videos/
```

Process a single video file (output goes to `/path/to/output_vids/`):
```bash
python -m video_processing.BackgroundDetection /path/to/video.mp4
```

Process videos with a custom output directory:
```bash
python -m video_processing.BackgroundDetection /path/to/videos/ -o /path/to/custom/output/
```

The clips will be generated in `<output_directory>/<video_name>/`.

## Parameters

The algorithm parameters are defined in `parameters.py`. Here are the parameters and their meaning:

| Parameter               | Description                                                                 |
|-------------------------|-----------------------------------------------------------------------------|
| `motion_threshold`      | Minimum motion ratio to consider a frame as active. A value of 0.02 means that at least 2% of the pixels must change to consider the frame active. |
| `min_activity_frames`   | Minimum number of consecutive active frames required to define a period of activity. This avoids detecting very short, isolated movements. |
| `gap`                   | Maximum number of frames between active frames to merge them into a single activity period. Helps to join periods of activity separated by small pauses. |
| `history`               | Number of previous frames used by the MOG2 background subtractor to model the background. |
| `varThresold`           | Threshold on the squared Mahalanobis distance to decide whether a pixel is part of the background in MOG2. Higher values make the algorithm less sensitive to small movements. |
| `resize_to`             | Size to which each frame is resized before processing. Smaller size speeds up computation. |
| `seuil`                 | Threshold value for binarizing the foreground mask (pixels above this value are considered motion). |
| `maxvalue`              | Maximum value used when applying the binary threshold on the mask. Usually set to 255 for white pixels. |



