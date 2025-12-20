from pathlib import Path
from typing import List, Optional


def find_video_files(
    folder_path: Path,
    extensions: Optional[List[str]] = None,
    case_insensitive: bool = True
) -> List[Path]:
    # Default to MP4 if no extensions provided
    if extensions is None:
        extensions = ['mp4']

    # Normalize extensions (remove leading dots, convert to lowercase)
    normalized_extensions = [ext.lstrip('.').lower() for ext in extensions]

    # Build glob patterns
    patterns = []
    for ext in normalized_extensions:
        patterns.append(f"*.{ext}")
        if case_insensitive:
            patterns.append(f"*.{ext.upper()}")

    # Collect all matching files
    all_files = []
    for pattern in patterns:
        all_files.extend(folder_path.rglob(pattern))

    # Remove duplicates and sort
    return sorted(set(all_files))


def find_mp4_files(folder_path: Path) -> List[Path]:
    return find_video_files(folder_path, extensions=['mp4'])
