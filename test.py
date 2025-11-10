import cv2
import numpy as np
import time
from tqdm import tqdm


def difference_frame(video_path:str,dossier_sortie:str,motion_threshold=0.02,min_activity_frames=3,gap=1800,history:int=300,varThresold:int=50):
    #on fait un downsampling pour accelerer 
    resize_to = (80, 45)       
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    #appliquer l'algorithme 
    fgbg = cv2.createBackgroundSubtractorMOG2(history=history, varThreshold=varThresold,detectShadows=False)

    activity_periods = []
    motion_frames=[]
    is_active = False
    start_time = None
    frame_idx = 0
    active_frames = 0
    # on crée le progress bar pour mieux suivre l'évolution
    pbar = tqdm(total=total_frames, desc="Processing video")
    #on fait notre boucle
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
        _, fgmask = cv2.threshold(fgmask, 200, 255, cv2.THRESH_BINARY)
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


    filled_frames = []          # liste de listes de frames pour chaque période continue
    current_frames = [motion_frames[0]]
    for i in range(1,len(motion_frames)):
        prev=current_frames[-1]
        curr=motion_frames[i]
        if curr-prev<=gap:
            current_frames .extend(list(range(prev+1, curr+1)))
        elif curr-prev>= gap:
            filled_frames.append(current_frames)
            current_frames = [curr]
        else:
            # écart intermédiaire → continuer la même période
            current_frames.append(curr)   
    filled_frames.append(current_frames)

    print(filled_frames)

    # Réouvrir la vidéo originale pour extraire les frames
    cap = cv2.VideoCapture(video_path)

    # Parcourir chaque période dans filled_frames
    for vid_idx, period in enumerate(filled_frames):
        if not period:
            continue

        # Nom de sortie pour chaque vidéo
        out_path = f"{dossier_sortie}output_activity_{vid_idx+1}.mp4"
        out_vid = cv2.VideoWriter(out_path, cv2.CAP_OPENCV_MJPEG, fps, (frame_width, frame_height))

        # On parcourt les indices de frames de cette période
        for frame_num in period:
            cap.set(cv2.CAP_PROP_POS_FRAMES, frame_num)
            ret, frame = cap.read()
            if not ret:
                continue
            out_vid.write(frame)

        out_vid.release()
        print(f"Vidéo {vid_idx+1} créée : {out_path}")

    cap.release()
    

def main():
    
    start_time=time.time()  
    video_path = "video_2025-10-20_09-40-06.mp4"
    output_path = "output_activity.mp4"
    sortie = "videos_sorties/"
    end_time=time.time()
    difference_frame(video_path=video_path,dossier_sortie=sortie)
    print("le code a duré",end_time-start_time)



if __name__ == "__main__":
    main()





#activity_periods: liste de tuples(start_time,end_time) des periodes d'activites detectees
# motion_frames : la liste ou je stocke les frames     