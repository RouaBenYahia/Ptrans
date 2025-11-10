import os

# Chemin vers ton dossier contenant les vidéos
dossier_videos = "videos\\Ptrans\\recording_1080p"

# Lister tous les fichiers du dossier
tous_les_fichiers = os.listdir(dossier_videos)

# Filtrer uniquement les fichiers .mp4
fichiers_mp4 = [f for f in tous_les_fichiers if f.lower().endswith(".mp4")]

print("Fichiers MP4 trouvés :")
print(fichiers_mp4)
