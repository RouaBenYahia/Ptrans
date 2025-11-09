import cv2
import time
import numpy as np
capture=cv2.VideoCapture("video_2025-10-20_09-40-06.mp4")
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

#le moment 04:37 il y a personne , et on a 30 fps
#8310 
print("je suis ici avant de lire la frame de reference")
capture.set(cv2.CAP_PROP_POS_FRAMES,8310)
ret,frame_reference=capture.read()
if not ret:
    print("impossible ya habibi")
    exit()
#la mettre en gris  
print("je suis ici avant de la mettre en gris")   
gray=cv2.cvtColor(frame_reference,cv2.COLOR_BGR2GRAY)
#height=500  
#frame_resized=cv2.resize(frame,(int(width*height/height),height))
#pour visualiser mieux la frame , remplacer par fram_resized

"""cv2.imshow("frame a la minute 04:37",frame_reference)
cv2.waitKey(0)
cv2.destroyAllWindows()"""
#je redimensionne la frame reference 
scale=0.125
frame_reference_small = cv2.resize(frame_reference, (0, 0), fx=scale, fy=scale)


#je vais faire une fonction pour decouper la frame en 6 et calculer la moyenne de chaque partie 
def repartir_et_calcul_moyenne(frame):
    if len(frame.shape) == 3: 
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    height, weight = frame.shape 
    partie_height=height//3
    partie_weight=weight//2
    moyennes=[]
    for i in range(3):
        for j in range(2):
            partie=frame[i*partie_height:(i+1)*partie_height,j*partie_weight:(j+1*partie_weight)]
            moyenne=np.mean(partie)
            moyennes.append(moyenne)
    print("les moyennes de cette frame ",frame,"sont",moyennes)
    #c'est plus facile de retourner un array numpy que simpliment moyennes(list) car on peut faire des operations mathematiques et tout
    return np.array(moyennes)  




#on prend chaque seconde= chaque frame pour simplifier le calcul, deja ça ne sert à rien 
#tous les frames sont en gris maintenant 

ref_means = repartir_et_calcul_moyenne(frame_reference_small)

threshold = 45
out = cv2.VideoWriter(
    'only_diff_frames.mp4',
    cv2.VideoWriter_fourcc(*'mp4v'),
    fps,  # on garde le FPS d’origine
    (width, height)
)


print("On commence l'analyse des frames")
start_time = time.time()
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

end_time = time.time()
print("le tmeps passe en secondes est ",end_time-start_time)
#le tmeps passe en secondes est  433.36449432373047