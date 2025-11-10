import cv2

# Chemin de la vidéo à tester
video_path = 'video_2025-10-20_09-40-06.mp4'

# Ouvrir la vidéo
cap = cv2.VideoCapture(video_path)
if not cap.isOpened():
    print("Impossible d'ouvrir la vidéo")
    exit()

# Paramètres de la vidéo de sortie (même taille et FPS que l'originale)
width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
fps = int(cap.get(cv2.CAP_PROP_FPS))

# Vidéo finale
video_sortie = 'diff_video.mp4'
out = cv2.VideoWriter(video_sortie,
                      cv2.VideoWriter_fourcc(*'mp4v'),
                      fps,
                      (width, height))

# Créer le background subtractor
fgbg = cv2.createBackgroundSubtractorMOG2(history=500, varThreshold=25, detectShadows=True)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # Appliquer le background subtractor
    fgmask = fgbg.apply(frame)

    # Si il y a un mouvement significatif, écrire la frame originale
    if cv2.countNonZero(fgmask) > 500:  # Ajuste ce seuil selon la vidéo
        out.write(frame)

    # Afficher la frame originale avec mouvement pour visualiser
    cv2.imshow('Mouvement détecté', frame)

    # Touche Échap pour quitter
    if cv2.waitKey(30) & 0xFF == 27:
        break

# Libérer les ressources
cap.release()
out.release()
cv2.destroyAllWindows()
print(f"✅ Traitement terminé, vidéo sauvegardée dans {video_sortie}")

