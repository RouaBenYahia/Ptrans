import cv2
import numpy as np
import time
import pandas as pd
from tqdm import tqdm
import subprocess
from parametres import *
import os
import math
from parametres import *


# Sudo snap install ffmpeg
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
    frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    cap.release()
    return fps, total_frames,frame_width, frame_height


def detectActivityPeriod(video_path,motion_threshold=motion_threshold,min_activity_frames=min_activity_frames,history=history,varThresold=varThresold, resize_to = resize_to,seuil=seuil,maxvalue=maxvalue):
    cap=cv2.VideoCapture(video_path)
    activity_periods = []
    motion_frames=[]
    is_active = False
    start_time = None
    frame_idx = 0
    active_frames = 0
    fps,total_frames,_,_=CaracteristiquesVideo(video_path)   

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

        #on fait le downspaling 
        frame_small = cv2.resize(frame, resize_to, interpolation=cv2.INTER_AREA)
        #on utilise une couleur grise pour ne pas avoir 3 dimensions 
        gray = cv2.cvtColor(frame_small, cv2.COLOR_BGR2GRAY)

        #on applique la soustraction du background
        fgmask = fgbg.apply(gray)

        # on nettoie le mask et on mesure la motion

        _, fgmask = cv2.threshold(fgmask, seuil,maxvalue, cv2.THRESH_BINARY)
        motion_ratio = np.sum(fgmask > 0) / fgmask.size

        #on detecte les parties ou il y a une activité 
        if motion_ratio > motion_threshold:
            active_frames += 1
            if not is_active and active_frames >= min_activity_frames:
                is_active = True
                start_time = frame_idx / fps
            if is_active:
                # ajouter à motion_frames l'index de la frame
                motion_frames.append(frame_idx)
        else:
            if is_active and active_frames >= min_activity_frames:
                end_time = frame_idx / fps
                activity_periods.append((start_time, end_time))
                is_active = False
            active_frames = 0

        frame_idx += 1

    # pour le end de la video
    if is_active:
        activity_periods.append((start_time, frame_idx / fps))

    # on libere 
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
    current_frames = [motion_frames[0]]
    for i in range(1,len(motion_frames)):
        prev=current_frames[-1]
        curr=motion_frames[i]
        if curr-prev<=gap:
            current_frames.extend(list(range(prev+1, curr+1)))
        elif curr-prev>= gap:
            filled_frames.append(current_frames)
            current_frames = [curr]
        else:
            # écart intermédiaire → continuer la même période

            #Cet état ne peut jamais être atteint étant donné qu'il est déjà inclue dans les cas de figure précédent.
            #Il peut donc être retiré.
            current_frames.append(curr)   
    filled_frames.append(current_frames)

    print(filled_frames)
    return filled_frames


def productionVideos(video_path:str,dossier_sortie:str):
    fps,total_frame, frame_width,frame_height=CaracteristiquesVideo(video_path)
    filled_frames=RemplirFrames(video_path,gap=1800)

    # Parcourir chaque période dans filled_frames
    for vid_idx, period in enumerate(filled_frames):
        if not period:
            continue

        # Period begin and end in second approximated
        period_begin = math.floor(period[0]/fps) - 1
        period_end = math.floor(period[-1]/fps) + 2

        # Nom de sortie pour chaque vidéo
        out_path = f"{dossier_sortie}{period_begin//60}:{period_begin%60}-{period_end//60}:{period_end%60}.mp4"

        # Création de la vidéo coupé  
        cut_ffmpeg(video_path,
                    str(period_begin),
                    str(period_end),
                    out_path)

        print(f"Vidéo {vid_idx+1} créée : {out_path}")




def main():
    dossier_videos = os.path.join(os.getcwd(),"Difference_frames/recording_1080p/")
    output_path = os.path.join(os.getcwd(),"Difference_frames/output_activity/")

    tous_les_fichiers = os.listdir(dossier_videos)
    liste_videos = [dossier_videos + f for f in tous_les_fichiers if f.lower().endswith(".mp4")]
    
    start_time=time.time() 
    productionVideos(video_path=liste_videos[0],dossier_sortie=output_path)
    end_time=time.time()

    print("Le code a duré",end_time-start_time)



if __name__ == "__main__":
    main()
