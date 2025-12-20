from pathlib import Path
import cv2
import numpy as np
from tqdm import tqdm
import subprocess
import math
import argparse
from video_processing.parametres import motion_threshold, min_activity_frames, history, varThresold, resize_to, seuil, maxvalue, gap
from common.utils import find_mp4_files


# sudo snap install ffmpeg
def cut_ffmpeg(input:str, start, end, output:str):
    cmd = [
        "ffmpeg",
        "-ss", start,
        "-to", end,
        "-i", input,
        "-c", "copy",
        output
    ]
    subprocess.run(cmd)

def CaracteristiquesVideo(video_path):
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"Erreur : impossible d'ouvrir la vidéo {video_path}")
   
    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    cap.release()
    return fps, total_frames


def detectActivityPeriod(video_path, motion_threshold=motion_threshold,
                         min_activity_frames=min_activity_frames,
                         history=history,varThresold=varThresold, 
                         resize_to = resize_to,seuil=seuil,maxvalue=maxvalue):
    cap=cv2.VideoCapture(video_path)
    activity_periods = []
    motion_frames=[]
    is_active = False
    start_time = None
    frame_idx = 0
    active_frames = 0
    fps,total_frames=CaracteristiquesVideo(video_path)   

    # On crée le progress bar pour mieux suivre l'évolution
    pbar = tqdm(total=total_frames, desc="Processing video")
    # Appliquer l'algorithme 
    fgbg = cv2.createBackgroundSubtractorMOG2(history=history, varThreshold=varThresold,detectShadows=False)
    # On fait notre boucle
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        pbar.update(1)

        # On fait le downspaling 
        frame_small = cv2.resize(frame, resize_to, interpolation=cv2.INTER_AREA)
        # On utilise une couleur grise pour ne pas avoir 3 dimensions 
        gray = cv2.cvtColor(frame_small, cv2.COLOR_BGR2GRAY)

        # On applique la soustraction du background
        fgmask = fgbg.apply(gray)

        # On nettoie le mask et on mesure la motion

        _, fgmask = cv2.threshold(fgmask, seuil,maxvalue, cv2.THRESH_BINARY)
        motion_ratio = np.sum(fgmask > 0) / fgmask.size

        # On detecte les parties ou il y a une activité 
        if motion_ratio > motion_threshold:
            active_frames += 1
            if not is_active and active_frames >= min_activity_frames:
                is_active = True
                start_time = frame_idx / fps
            if is_active:
                # Ajouter à motion_frames l'index de la frame
                motion_frames.append(frame_idx)
        else:
            if is_active and active_frames >= min_activity_frames:
                end_time = frame_idx / fps
                activity_periods.append((start_time, end_time))
                is_active = False
            active_frames = 0

        frame_idx += 1

    # Pour la fin de la video
    if is_active:
        activity_periods.append((start_time, frame_idx / fps))

    # On libère la vidéo 
    cap.release()
    pbar.close()

    print("Detected coarse activity periods (seconds):")
    for start, end in activity_periods:
        print(f"{start:.2f}s - {end:.2f}s")


    print("la liste est ",motion_frames)
    return motion_frames
  

    
def RemplirFrames (video_path,gap=gap):
    filled_frames = []    
    motion_frames=detectActivityPeriod(video_path,motion_threshold=motion_threshold,min_activity_frames=min_activity_frames,history=history,varThresold=varThresold, resize_to = resize_to,seuil=seuil,maxvalue=maxvalue)
    
    if not motion_frames: 
        return filled_frames

    current_frames = [motion_frames[0]]
    for i in range(1,len(motion_frames)):
        prev=current_frames[-1]
        curr=motion_frames[i]
        if curr-prev<=gap:
            current_frames.extend(list(range(prev+1, curr+1)))
        elif curr-prev > gap:
            filled_frames.append(current_frames)
            current_frames = [curr] 
    filled_frames.append(current_frames)

    return filled_frames


def productionVideos(video_path:str,dossier_sortie:str):
    fps,_=CaracteristiquesVideo(video_path)
    filled_frames=RemplirFrames(video_path,gap)

    # Parcourir chaque période dans filled_frames
    for vid_idx, period in enumerate(filled_frames):
        if not period:
            continue

        # Le début et la fin de la période choisis de manière à bien encadrer l'action
        period_begin = math.floor(period[0]/fps) - 1
        period_begin = period_begin if period_begin >= 0 else 0
        period_end = math.floor(period[-1]/fps) + 2

        # Nom de sortie pour chaque vidéo
        adapt_time_display = lambda t: "" if t > 9 else "0" 
        out_path = f"{dossier_sortie}/{period_begin//60}:{adapt_time_display(period_begin%60)}{period_begin%60}-{period_end//60}:{adapt_time_display(period_end%60)}{period_end%60}.mp4"

        # Création de la vidéo coupé  
        cut_ffmpeg(video_path,
                    str(period_begin),
                    str(period_end),
                    out_path)

        print(f"Vidéo {vid_idx+1} créée : {out_path}")




def main():
    parser = argparse.ArgumentParser(
        description='Detect activity periods in videos and extract clips.'
    )
    parser.add_argument(
        'input_path',
        type=str,
        help='Path to the input directory containing videos or path to a single video file'
    )
    parser.add_argument(
        '-o', '--output',
        type=str,
        default=None,
        help='Path to the output directory (default: output_vids in the same directory as input)'
    )

    args = parser.parse_args()

    # Determine input path
    input_path = Path(args.input_path).resolve()

    # Determine output path
    if args.output:
        general_output_path = Path(args.output).resolve()
    else:
        # Default: output_vids directory in the same parent directory as input
        if input_path.is_file():
            general_output_path = input_path.parent / "output_vids"
        else:
            general_output_path = input_path.parent / "output_vids"

    # Create output directory if it doesn't exist
    general_output_path.mkdir(parents=True, exist_ok=True)

    # Get list of videos
    if input_path.is_file():
        # Single video file
        liste_videos = [input_path]
        dossier_videos = input_path.parent
    elif input_path.is_dir():
        # Directory of videos
        liste_videos = find_mp4_files(input_path)
        dossier_videos = input_path
    else:
        print(f"Error: {input_path} is neither a file nor a directory")
        return

    # Process each video
    for vid in tqdm(liste_videos):
        output_path = general_output_path / vid.stem
        output_path.mkdir(parents=True, exist_ok=True)
        video_path = dossier_videos / vid.name if input_path.is_dir() else vid
        productionVideos(video_path=str(video_path), dossier_sortie=str(output_path))



if __name__ == "__main__":
    main()
