#!/usr/bin/env python3
# type: ignore
import argparse
import os
import sys
from pathlib import Path
from typing import  Optional

from cvat_sdk import make_client, models 
from cvat_sdk.core.proxies.projects import Project 
from cvat_sdk.core.proxies.tasks import Task, ResourceType 
from dotenv import load_dotenv
from tqdm import tqdm

from cvat.cvat_provision.utils import create_cvat_tracks_from_detection
from common.utils import find_mp4_files
from cvat.preannotation.annotate import preannotate


# Load environment variables from .env file
load_dotenv()


# Configuration from environment variables
CVAT_URL = os.getenv("CVAT_URL")
CVAT_USERNAME = os.getenv("CVAT_USERNAME")
CVAT_PASSWORD = os.getenv("CVAT_PASSWORD")
PROJECT_NAME = os.getenv("PROJECT_NAME", "Ptrans_flow_detection_2025")


def validate_environment():
    """Validate that all required environment variables are set."""
    required_vars = ["CVAT_URL", "CVAT_USERNAME", "CVAT_PASSWORD"]
    missing_vars = [var for var in required_vars if not os.getenv(var)]

    if missing_vars:
        print(f"Error: Missing required environment variables: {', '.join(missing_vars)}")
        print("Please create a .env file with the required variables.")
        print("See .env.example for reference.")
        sys.exit(1)


def get_or_create_project(client) -> Project:
    """
    Get existing project or create a new one if it doesn't exist.
    """
    # Search for existing project
    projects = client.projects.list()
    existing_project = None

    for project in projects:
        if project.name == PROJECT_NAME:
            existing_project = project
            break

    if existing_project:
        print(f"✓ Project '{PROJECT_NAME}' already exists (ID: {existing_project.id})")
        return existing_project

    # Create new project with labels and attributes
    print(f"Creating new project '{PROJECT_NAME}'...")

    # Define project specification
    project_spec = {
        "name": PROJECT_NAME,
        "labels": [
            {
                "name": "Person",
                "type": "rectangle",
                "attributes": [
                    {
                        "name": "Looking",
                        "mutable": True,
                        "input_type": "radio",
                        "default_value": "No",
                        "values": ["Yes", "No", "Unknown"]
                    }
                ]
            }
        ]
    }

    project = client.projects.create(spec=project_spec)
    print(f"✓ Project '{PROJECT_NAME}' created successfully (ID: {project.id})")

    return project


def task_exists(project: Project, task_name: str) -> Optional[Task]:
    """
    Check if a task with the given name already exists in the project.
    """
    tasks = project.get_tasks()

    for task in tasks:
        if task.name == task_name:
            return task

    return None


def get_person_label_id(client, project: Project) -> Optional[int]:
    """
    Get the label ID for the 'Person' label from the project.

    Args:
        client: CVAT client object
        project: CVAT project object

    Returns:
        Label ID for Person class, or None if not found
    """
    # Fetch labels using the API (returns tuple of (data, response))
    labels_data, _ = client.api_client.labels_api.list(project_id=project.id)

    # Iterate through the results
    for label in labels_data.results:
        if label.name.lower() == "person":
            return label.id

    return None


def upload_preannotations(task: Task, video_path: Path, person_label_id: int):
    """
    Run YOLO tracking on a video and upload preannotations to a CVAT task.

    Args:
        task: CVAT task object
        video_path: Path to the video file
        person_label_id: Label ID for Person class
    """
    print(f"    Running YOLO tracking on {video_path.name}...")

    try:
        # Run YOLO tracking
        tracks_data, frame_count = preannotate(str(video_path))

        if not tracks_data:
            print(f"    ⚠ No tracks detected in video")
            return

        print(f"    ✓ Tracking complete: {len(tracks_data)} tracks across {frame_count} frames")

        # Convert to CVAT format
        print(f"    Converting tracks to CVAT format...")
        cvat_tracks = create_cvat_tracks_from_detection(tracks_data, person_label_id)

        # Upload annotations
        print(f"    Uploading {len(cvat_tracks)} tracks to CVAT...")
        task.update_annotations(
            models.PatchedLabeledDataRequest(
                tracks=cvat_tracks
            )
        )

        print(f"    ✓ Preannotations uploaded successfully")

    except Exception as e:
        print(f"    ✗ Preannotation failed: {e}")
        import traceback
        traceback.print_exc()


def create_task_for_video(client, project: Project, video_path: Path, base_folder: Path, enable_preannotation: bool = False, chunk_size: int = 300):
    """
    Create a CVAT task for a video file if it doesn't already exist.
    Optionally run preannotation on the video.

    Args:
        client: CVAT client object
        project: CVAT project object
        video_path: Path to the video file
        base_folder: Base folder for computing relative paths
        enable_preannotation: Whether to run YOLO preannotation on the video
        chunk_size: Number of frames per job (default: 300)
    """
    # Create task name from relative path
    relative_path = video_path.relative_to(base_folder)
    task_name = "polytech/" + str(relative_path).replace(os.sep, "_").replace(".mp4", "").replace(".MP4", "")

    # Check if task already exists
    existing_task = task_exists(project, task_name)

    if existing_task:
        print(f"  ✓ Task '{task_name}' already exists (ID: {existing_task.id})")

        # Run preannotation on existing task if enabled
        if enable_preannotation:
            # Get person label ID from project
            person_label_id = get_person_label_id(client, project)
            if person_label_id is None:
                print(f"  ✗ Error: 'Person' label not found in project. Skipping preannotation.")
            else:
                print(f"  Running preannotation on existing task (Person label ID: {person_label_id})...")
                upload_preannotations(existing_task, video_path, person_label_id)

        return existing_task

    # Create new task
    print(f"  Creating task '{task_name}' from {relative_path}...")

    task_spec = {
        "name": task_name,
        "project_id": project.id,
        "segment_size": chunk_size,
    }

    task = client.tasks.create_from_data(
        spec=task_spec,
        resource_type=ResourceType.LOCAL,
        resources=[str(video_path.absolute())],
    )

    print(f"  ✓ Task '{task_name}' created successfully (ID: {task.id})")

    # Run preannotation if enabled
    if enable_preannotation:
        # Get person label ID from project
        person_label_id = get_person_label_id(client, project)
        if person_label_id is None:
            print(f"  ✗ Error: 'Person' label not found in project. Skipping preannotation.")
        else:
            print(f"  Running preannotation on new task (Person label ID: {person_label_id})...")
            upload_preannotations(task, video_path, person_label_id)

    return task


def provision_cvat(video_folder: Path, enable_preannotation: bool = False, chunk_size: int = 300):
    """
    Main provisioning function.

    Args:
        video_folder: Path to folder containing MP4 video files
        enable_preannotation: Whether to run YOLO preannotation on videos
        chunk_size: Number of frames per job (default: 300)
    """
    print(f"\n{'='*60}")
    print(f"CVAT Provisioning Script")
    print(f"{'='*60}\n")

    if enable_preannotation:
        print(f"Preannotation: ENABLED (YOLO tracking will run on all videos)\n")
    else:
        print(f"Preannotation: DISABLED (use --preannotate to enable)\n")

    # Validate environment
    validate_environment()

    # Check if folder exists
    if not video_folder.exists():
        print(f"Error: Folder '{video_folder}' does not exist")
        sys.exit(1)

    if not video_folder.is_dir():
        print(f"Error: '{video_folder}' is not a directory")
        sys.exit(1)

    # Find all MP4 files
    print(f"Searching for MP4 files in '{video_folder}'...")
    mp4_files = find_mp4_files(video_folder)

    if not mp4_files:
        print(f"Warning: No MP4 files found in '{video_folder}'")
        sys.exit(0)

    print(f"Found {len(mp4_files)} MP4 file(s)\n")

    # Connect to CVAT
    print(f"Connecting to CVAT at {CVAT_URL}...")
    with make_client(host=CVAT_URL, credentials=(CVAT_USERNAME, CVAT_PASSWORD)) as client: #type: ignore
        print("✓ Connected successfully\n")

        # Get or create project
        project = get_or_create_project(client)
        print()

        # Create tasks for each video
        print(f"Processing {len(mp4_files)} video file(s)...\n")
        created_count = 0
        existing_count = 0

        for video_path in tqdm(mp4_files):
            result = create_task_for_video(client, project, video_path, video_folder, enable_preannotation, chunk_size)
            if result:
                # Check if it was just created or already existed
                if task_exists(project, result.name):
                    existing_count += 1

        print(f"\n{'='*60}")
        print(f"Provisioning Complete!")
        print(f"{'='*60}")
        print(f"Project: {PROJECT_NAME} (ID: {project.id})")
        print(f"Total video files processed: {len(mp4_files)}")
        if enable_preannotation:
            print(f"Preannotation: ENABLED")
        print(f"CVAT URL: {CVAT_URL}")
        print(f"{'='*60}\n")


def main():
    parser = argparse.ArgumentParser(
        description="Provision CVAT project and tasks from video files",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    parser.add_argument(
        "video_folder",
        type=Path,
        help="Path to folder containing MP4 video files (will search recursively)"
    )

    parser.add_argument(
        "--preannotate",
        action="store_true",
        help="Enable YOLO preannotation (runs object tracking on videos and uploads to CVAT)"
    )

    parser.add_argument(
        "--chunk-size",
        type=int,
        default=300,
        help="Number of frames per job (default: 300)"
    )

    args = parser.parse_args()

    try:
        provision_cvat(args.video_folder, enable_preannotation=args.preannotate, chunk_size=args.chunk_size)
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
