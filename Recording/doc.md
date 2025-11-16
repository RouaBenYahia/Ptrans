# Continuous video recorder documentation

### Description
`script.py` is a small CLI utility that continuously records short video files (chunks) using the external `rpicam-vid` command (libcamera wrapper). It creates timestamped MP4 files in a target directory and protects the host by stopping when free disk space falls below a safe threshold. The script use H264 encoding.

### Setup
Make sure to install the needed dependencies
```
sudo apt-get update -y
sudo apt-get install -y libcamera-apps
```

### Testing the Camera
Before starting to record, you can verify that your camera is working properly by running the simple test command:
```bash
rpicam-hello
```
This command will display a preview window showing the camera feed. If you can see the camera output, your camera is working correctly.

### Usage

Run the script with Python and pass the required `--output_dir` plus any optional settings. Example:

  

```powershell
python ./script.py --output_dir "/path/to/save/videos" --interval 30 --width 1280 --height 720 --fps 30 --bitrate 3000000
```

### Arguments
-  `--output_dir` (string, required)

	- Absolute path to the directory where video chunks will be saved. The script creates the directory if it does not exist.

-  `--interval` (float, default: 30)
	- Length of each recorded chunk in minutes.
-  `--width` (int, default: 1280)
	- Video width in pixels.
-  `--height` (int, default: 720)
	- Video height in pixels.
-  `--fps` (int, default: 30)
	- Frames per second.
-  `--bitrate` (int, default: 3000000)
	- Target video bitrate in bits per second (e.g., 1500000 for 1.5 Mbps).

### Setting up as a systemd service

To run the script automatically when your Raspberry Pi boots up, you can set it up as a systemd service:

1. Create a new service file in `/etc/systemd/system/`:
```bash
sudo nano /etc/systemd/system/camera_recorder.service
```

2. Add the following content to the file:
```ini
[Unit]
Description=Continuous Camera Recording Service (CLI version)
After=multi-user.target

[Service]
User=comptage
WorkingDirectory=/home/comptage/Recording
ExecStart=/usr/bin/python3 /home/comptage/Recording/script.py --bitrate 5000000 --width 1920 --height 1080 --fps 30 --interval 20 --output_dir /home/comptage/Recording/videos
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

3. Enable and start the service:
```bash
# Reload systemd to recognize the new service
sudo systemctl daemon-reload

# Enable the service to start on boot
sudo systemctl enable camera_recorder

# Start the service immediately
sudo systemctl start camera_recorder
```

4. You can check the service status using:
```bash
sudo systemctl status camera_recorder
```

Note: Make sure to adjust the paths, username (`User=comptage`), and recording parameters in the service file according to your setup.