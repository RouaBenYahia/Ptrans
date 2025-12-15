# Video Processing Documentation

## Description
`BackgroundDetection.py` is a Python script that automatically detects periods of activity in videos and generates the corresponding clips.  
`parameters.py` is a Python file that defines the parameters used by the algorithm.  

The project uses:  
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



