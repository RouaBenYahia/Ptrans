import os
from dotenv import load_dotenv
import sys
from cvat_sdk import make_client
import os
import zipfile
import requests 



load_dotenv()
CVAT_URL = os.getenv("CVAT_URL")
CVAT_USERNAME = os.getenv("CVAT_USERNAME")
CVAT_PASSWORD = os.getenv("CVAT_PASSWORD")
project_name= os.getenv("PROJECT_NAME")
diretory_path=os.path.join(os.path.dirname(__file__), "Annotations")

client=make_client(host=CVAT_URL, credentials=(CVAT_USERNAME, CVAT_PASSWORD))

def validate_environment():
    """Validate that all required environment variables are set."""
    required_vars = ["CVAT_URL", "CVAT_USERNAME", "CVAT_PASSWORD"]
    missing_vars = [var for var in required_vars if not os.getenv(var)]

    if missing_vars:
        print(f"Error: Missing required environment variables: {', '.join(missing_vars)}")
        print("Please create a .env file with the required variables.")
        print("See .env.example for reference.")
        sys.exit(1)


def get_Project():
   
    projects=client.projects.list()
    for project in projects:
        if project.name==project_name:
            return project   
    return None   

def get_Tasks(project):
    if not project:
        print("Ce projet n'existe pas")
        return []
    tasks_completed=[]
    compteur=0
    for task in project.get_tasks():
        if task.status=="completed":
            print(task.id)
            compteur=compteur+1
            tasks_completed.append((task.id,task.name))
    print("le nombre de tasks completed est",compteur)        
    return tasks_completed

def sanitize_filename(name):
    #pour le cleaning du nom du fichier
    return "".join(c if c.isalnum() or c in "-_ " else "_" for c in name)

def getAnnotations(project):
    tasks=get_Tasks(project)
    for task_id,task_name in tasks:
        safe_name = sanitize_filename(task_name)
        task=client.tasks.retrieve(task_id)
        task.export_dataset(format_name="CVAT for video 1.1",filename=f"{diretory_path}\\annotation_{safe_name}.zip",include_images=False)
        print(f"Tâche {task_name} exportée")

def unzip_and_rename_xml(folder_path):
    for file_name in os.listdir(folder_path):
        if file_name.lower().endswith(".zip"):
            zip_path = os.path.join(folder_path, file_name)
            base_name = os.path.splitext(file_name)[0]  
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
               
                for member in zip_ref.namelist():
                    if member.endswith("annotations.xml"):
                        target_path = os.path.join(folder_path, f"{base_name}.xml")
                        with zip_ref.open(member) as source, open(target_path, "wb") as target:
                            target.write(source.read())
                        print(f"Créé : {target_path}")

            os.remove(zip_path)
            print(f"Supprimé le ZIP : {file_name}")       
def main():
    if not os.path.exists(diretory_path):
        os.makedirs(diretory_path)
        print(f"Dossier créé : {diretory_path}")
    else:
        print(f"Dossier existe déjà : {diretory_path}")
        
    validate_environment()
    project=get_Project()
    getAnnotations(project)
    unzip_and_rename_xml(folder_path=diretory_path)         

    
if __name__ == "__main__":
    main()
        




