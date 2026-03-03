import os
import zipfile
import shutil

zip_path = "videos.zip"
extract_path = "temp_videos"  # dossier temporaire pour dézipper
annotations_path = "Annotations"
final_zip = "videos_filtered.zip"

def unzip_zip(zip_path, extract_path):
    """Dézippe le fichier zip dans le dossier extract_path"""
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(extract_path)
    print(f"{zip_path} dézippé dans {extract_path}")

def remove_test_folder(extract_path):
    """Supprime le dossier 'test' s'il existe"""
    test_path = os.path.join(extract_path, "test")
    if os.path.exists(test_path):
        shutil.rmtree(test_path)
        print("Dossier 'test' supprimé")

def get_annotation_files(annotation_path):
    """Retourne un set avec les noms des fichiers dans Annotations"""
    fichiers_annotations = set(os.listdir(annotation_path))
    print("Fichiers dans Annotations :", fichiers_annotations)
    return fichiers_annotations

def filter_videos(main_path, fichiers_annotations):
    """Supprime les fichiers dans iht et ireste qui ne matchent pas avec les annotations"""
    for sous_dossier in ["iht", "ireste"]:
        dossier_path = os.path.join(main_path, sous_dossier)
        if os.path.exists(dossier_path):
            for fichier in os.listdir(dossier_path):
                # ajouter le préfixe pour matcher
                prefixe = f"annotation_{sous_dossier.upper()}_"
                nom_avec_prefixe = prefixe + fichier
                if nom_avec_prefixe not in fichiers_annotations:
                    os.remove(os.path.join(dossier_path, fichier))
                    print(f"Supprimé {fichier} dans {sous_dossier} (comparé comme {nom_avec_prefixe})")

def zip_filtered(main_path, extract_path, final_zip):
    """Zip le dossier main_path dans final_zip en gardant la structure"""
    with zipfile.ZipFile(final_zip, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(main_path):
            for file in files:
                chemin_complet = os.path.join(root, file)
                chemin_dans_zip = os.path.relpath(chemin_complet, extract_path)
                zipf.write(chemin_complet, chemin_dans_zip)
    print(f"Zip final créé : {final_zip}")

def main():
    unzip_zip(zip_path, extract_path)
    remove_test_folder(extract_path)
    main_path = os.path.join(extract_path, "main")
    fichiers_annotations = get_annotation_files(annotations_path)
    filter_videos(main_path, fichiers_annotations)
    #zip_filtered(main_path, extract_path, final_zip)

if __name__ == "__main__":
    main()