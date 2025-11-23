import cv2
import time
import numpy as np


#je vais faire une fonction pour decouper la frame en 6 et calculer la moyenne de chaque partie 
def repartir_et_calcul_moyenne(frame,nb_lignes:int=3,nb_colonnes:int=2):
    if len(frame.shape) == 3: 
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    height, weight = frame.shape 
    partie_height=height//nb_lignes
    partie_weight=weight//nb_colonnes
    moyennes=[]
    for i in range(nb_lignes):
        for j in range(nb_colonnes):
            partie=frame[i*partie_height:(i+1)*partie_height,j*partie_weight:(j+1*partie_weight)]
            #Imprecision dans le découpage de la frame. Une sous partie devrait aller de i*partie_height/width à (i+1)* partie_height/width - 1

            moyenne=np.mean(partie)
            moyennes.append(moyenne)
    #print("les moyennes de cette frame ",frame,"sont",moyennes)
    #c'est plus facile de retourner un array numpy que simpliment moyennes(list) car on peut faire des operations mathematiques et tout
    return np.array(moyennes)  

def difference_frames(video:str,video_sortie:str,frame_reference,scale:int=0.125,threshold:int=25):
    capture=cv2.VideoCapture(video)
    if not capture.isOpened():
        print("le fichier n' a pas pu s ouvrir")
        exit()
    height= int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT))
    width=int(capture.get(cv2.CAP_PROP_FRAME_WIDTH))
    fps=int(capture.get(cv2.CAP_PROP_FPS))
    frame_count=int(capture.get(cv2.CAP_PROP_FRAME_COUNT))
    print("le hieght est",height)
    print("le width est",width)
    print("le fps est",fps)
    print("en total,on a",frame_count)

   
    
    #redimensiooner la frame reference
    frame_reference_small = cv2.resize(frame_reference, (0, 0), fx=scale, fy=scale)
    #calculer les moyennes de chaque partie de la frame reference et la mettre en gris 
    ref_means = repartir_et_calcul_moyenne(frame_reference_small)

   #definir la sortie de le fonction
    out = cv2.VideoWriter(
        video_sortie,
        cv2.VideoWriter_fourcc(*'mp4v'),
        fps,  
        (width, height)
    )


    print("On commence l'analyse des frames")
    
    frame_index = 0
    #on commence depuis le debut 
    capture.set(cv2.CAP_PROP_POS_FRAMES, 0)
    while True:
        ret, frame = capture.read()
        if not ret:
            break
        frame_small = cv2.resize(frame, (0, 0), fx=scale, fy=scale)
        means = repartir_et_calcul_moyenne(frame_small)
        diff = np.abs(means - ref_means)

        # Si la différence dépasse le seuil , on garde la frame
        if np.any(diff > threshold):
            out.write(frame)

        frame_index =frame_index + 1

    capture.release()

    out.release()




def framereference(video:str,frame_index):
    capture=cv2.VideoCapture(video)
    if not capture.isOpened():
        print("le fichier n' a pas pu s ouvrir")
        exit()
    capture.set(cv2.CAP_PROP_POS_FRAMES,frame_index)
    ret,frame_reference=capture.read()
    if not ret:
        print("impossible ya habibi")
        exit()
    return frame_reference   




def main():
    start_time = time.time()
    liste_videos=['video_2025-10-20_09-40-06.mp4', 'video_2025-10-20_10-00-06.mp4', 'video_2025-10-20_10-20-07.mp4', 
                  'video_2025-10-20_10-40-08.mp4', 'video_2025-10-20_11-00-08.mp4', 'video_2025-10-20_11-20-09.mp4', 
                  'video_2025-10-20_11-40-09.mp4','video_2025-10-20_12-00-10.mp4', 'video_2025-10-20_12-20-11.mp4', 
                  'video_2025-10-20_12-40-11.mp4', 'video_2025-10-20_13-00-12.mp4', 'video_2025-10-21_09-40-34.mp4', 
                  'video_2025-10-21_10-00-37.mp4', 'video_2025-10-21_10-20-37.mp4', 'video_2025-10-21_10-40-38.mp4', 
                  'video_2025-10-21_11-00-39.mp4', 'video_2025-10-21_11-20-39.mp4', 'video_2025-10-21_11-40-40.mp4', 
                  'video_2025-10-21_12-00-41.mp4', 'video_2025-10-22_09-49-34.mp4', 'video_2025-10-22_10-09-35.mp4', 
                  'video_2025-10-22_10-29-36.mp4', 'video_2025-10-22_10-49-36.mp4', 'video_2025-10-22_11-09-37.mp4', 
                  'video_2025-10-22_11-29-38.mp4', 'video_2025-10-22_11-49-38.mp4', 'video_2025-10-22_12-09-39.mp4', 
                  'video_2025-10-22_12-29-39.mp4', 'video_2025-10-22_12-49-40.mp4', 'video_2025-10-22_13-09-41.mp4', 
                  'video_2025-10-22_13-29-41.mp4', 'video_2025-10-22_13-49-42.mp4', 'video_2025-10-22_14-09-42.mp4', 
                  'video_2025-10-22_14-29-43.mp4', 'video_2025-10-22_14-49-44.mp4', 'video_2025-10-22_15-09-44.mp4']
    
    video_path="video_2025-10-20_09-40-06.mp4"
    video_sortie="only_diff_frames.mp4"
    frame_index=8310
    frame_refrence=framereference(video_path,frame_index)
    difference_frames(video_path,video_sortie,frame_refrence,scale=0.125,threshold=26)
    """
    #juste pour savoir les caracteristisuqes de la video de sortie , widht,height,fps
    first_cap = cv2.VideoCapture(liste_videos[0])
    width = int(first_cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(first_cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = int(first_cap.get(cv2.CAP_PROP_FPS))
    first_cap.release()
    
    video_sortie = "only_diff_frames_total.mp4"
    out = cv2.VideoWriter(video_sortie, cv2.VideoWriter_fourcc(*'mp4v'), fps, (width, height))
    
    # Boucle sur toutes les vidéos
    for video_path in liste_videos:
        print(f" Traitement de {video_path}...")
        difference_frames(video_path, out, frame_reference, scale=0.125, threshold=27)
    
    out.release()"""
    
    end_time = time.time()
    print("le temps passe en secondes est ",end_time-start_time)
    


if __name__ == "__main__":
    main()

"""
#height=500  
    #frame_resized=cv2.resize(frame,(int(width*height/height),height))
    #pour visualiser mieux la frame , remplacer par fram_resized

    cv2.imshow("frame a la minute 04:37",frame_reference)
    cv2.waitKey(0)
    cv2.destroyAllWindows()"""
   



#w mbaaed nkharej asemi tous les videos au moins nhothom fi liste w nchouf anehou ahsen threesold w enpushi kiladaa
#w mbaaed nchouf fazet expand() hedhy lezmeni nefhemha kbal manorked 
#nkoum bekry 5h hakeka w nkamel montecarlo nsalaah w nefhem belhak
