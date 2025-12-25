# CVAT Project Provisioning

This tool provisions a CVAT project with tasks automatically from a folder of video files.

## Features

- Creates a CVAT project named "Ptrans_flow_detection_2025"
- Configures labels and attributes for person detection
- Automatically creates tasks from MP4 video files
- Idempotent: safe to run multiple times (won't create duplicates)
- Recursively searches folders for video files

## Project Configuration

The script creates a project with:
- **Project name**: Ptrans_flow_detection_2025
- **Label**: Person (rectangle)
  - **Attribute**: Looking (radio)
    - Values: Yes, No, Unknown

## Prerequisites

- Python 3.11 or higher
- Access to a CVAT instance
- CVAT account credentials

## Usage

1. Install dependencies:
    ```bash
    pip install -r cvat/cvat_provision/requirements.txt
    ```

2. Configure environment variables according to `.env.example`

3. Run the script from the root project directory using the `-m` tag:
    ```bash
    python -m cvat.cvat_provision.provision_project /path/to/video/folder
    ```

### Options

- `--preannotate`: Enable YOLO-based preannotation. This runs object tracking on videos and automatically uploads the detected tracks to CVAT as preannotations.

  Example with preannotation:
  ```bash
  python -m cvat.cvat_provision.provision_project /path/to/video/folder --preannotate
  ```

- `--chunk-size`: Set the number of frames per job in CVAT tasks (default: 300). This determines how many frames are grouped together in each annotation job, which affects the workflow and loading performance in CVAT.

  Example with custom chunk size:
  ```bash
  python -m cvat.cvat_provision.provision_project /path/to/video/folder --chunk-size 500
  ```

  Example combining both options:
  ```bash
  python -m cvat.cvat_provision.provision_project /path/to/video/folder --preannotate --chunk-size 500
  ```

### Preannotation

The `--preannotate` flag enables automatic object detection and tracking:
- Runs YOLO object tracking on each video
- Detects and tracks persons in the video
- Uploads the tracks as preannotations to CVAT
- Works with both new and existing tasks
- Saves manual annotation time by providing initial bounding boxes


## API Documentation

For more information about the CVAT SDK:
- CVAT SDK Documentation: https://docs.cvat.ai/docs/api_sdk/sdk/
- CVAT API Reference: https://docs.cvat.ai/docs/api_sdk/
