import subprocess
import os
import time
import shutil
import argparse
from datetime import datetime

# Define the failsafe threshold as a constant:  This is the minimum percentage of sd storage to keep 
FAILSAFE_STORAGE_PERCENT = 10.0

def check_disk_space(path):
    """Checks the percentage of free disk space at the given path."""
    try:
        total, used, free = shutil.disk_usage(os.path.realpath(path))
        free_percent = (free / total) * 100
        return free_percent
    except FileNotFoundError:
        # If the directory doesn't exist yet, we can assume we have space.
        # The recording function will create it.
        return 100.0

def record_video_chunk(args):
    """
    Records a single video chunk using parameters from the args object.
    """
    # Ensure the output directory exists
    os.makedirs(args.output_dir, exist_ok=True)
    
    # Convert duration from minutes to milliseconds
    duration_ms = int(args.interval * 60 * 1000)
    
    # Generate a unique filename with a timestamp
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    filename = f"video_{timestamp}.mp4"
    filepath = os.path.join(args.output_dir, filename)
    
    # Construct the rpicam-vid command from the arguments
    command = [
        "rpicam-vid",
        "-t", str(duration_ms),
        "--codec", "h264",
        "--width", str(args.width),
        "--height", str(args.height),
        "--framerate", str(args.fps),
        "--bitrate", str(args.bitrate),
        "-o", filepath
    ]
    
    print(f"--- Starting new recording ---")
    print(f"Saving to: {filepath}")
    print(f"Duration: {args.interval} minutes")
    
    try:
        subprocess.run(command, check=True)
        print(f"Successfully saved: {filename}")
    except subprocess.CalledProcessError as e:
        print(f"ERROR: Recording failed. 'rpicam-vid' exited with code {e.returncode}")
    except FileNotFoundError:
        print("ERROR: 'rpicam-vid' command not found. Is libcamera installed and in your PATH?")
    except Exception as e:
        print(f"An unexpected error occurred during recording: {e}")

def main():
    """
    Main function to parse arguments and run the continuous recording loop.
    """
    parser = argparse.ArgumentParser(description="Continuously record video in chunks with a disk space failsafe.")
    
    # Add all configurable parameters as command-line arguments
    parser.add_argument('--bitrate', type=int, default=3000000, help="Target video bitrate in bits per second (e.g., 1500000 for 1.5Mbps).")
    parser.add_argument('--width', type=int, default=1280, help="Video width in pixels.")
    parser.add_argument('--height', type=int, default=720, help="Video height in pixels.")
    parser.add_argument('--fps', type=int, default=30, help="Video frames per second.")
    parser.add_argument('--interval', type=float, default=30, help="Recording interval for each chunk in minutes.")
    parser.add_argument('--output_dir', type=str, required=True, help="Absolute path to the directory where videos will be saved.")
    
    args = parser.parse_args()
    
    print("Starting continuous recording script...")
    print(f"Configuration: {args.width}x{args.height} @ {args.fps}fps, {args.bitrate/1000000:.1f}Mbps")
    print(f"Saving {args.interval}-minute chunks to: {args.output_dir}")
    print(f"Failsafe: Script will stop if free disk space is <= {FAILSAFE_STORAGE_PERCENT}%")
    
    try:
        while True:
            # --- Failsafe Check ---
            free_space_percent = check_disk_space(args.output_dir)
            print(f"Current free disk space: {free_space_percent:.2f}%")
            
            if free_space_percent <= FAILSAFE_STORAGE_PERCENT:
                print(f"FAILSAFE TRIGGERED: Remaining disk space ({free_space_percent:.2f}%) is at or below the {FAILSAFE_STORAGE_PERCENT}% threshold. Stopping script.")
                break # Exit the while loop gracefully
            
            record_video_chunk(args)
            
    except KeyboardInterrupt:
        print("\nScript stopped by user.")

if __name__ == "__main__":
    main()