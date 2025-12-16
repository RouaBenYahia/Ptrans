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
pip install opencv-python tqdm numpy
````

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
Video_processing/
│
├─ BackgroundDetection.py   # Main script
├─ parameters.py            # Algorithm parameters
├─ recording_1080p/         # Input videos
└─ output_activity/         # Generated clips
```

---

## Usage

1. Place the videos in `Video_processing/recording_1080p/`.
2. Run the main script:

```bash
python BackgroundDetection.py
```

3. The clips will be generated in `Video_processing/output_activity/<video_name>/`.

## Parameters Explanation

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



