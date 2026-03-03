import os
import csv
import glob
import xml.etree.ElementTree as ET
diretory_path=os.path.join(os.path.dirname(__file__), "Annotations")
#maybe the "supprimer les xml dans un autre fichier "
def createCSVFiles():
    for xml_file in glob.glob(os.path.join(diretory_path, '*.xml')):
        base_name = os.path.splitext(os.path.basename(xml_file))[0]
        csv_file = os.path.join(diretory_path, base_name + '.csv')
        with open(csv_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['id', 'frame','Looking','outside','occluded','xtl','ytl','xbr','ybr'])  
        print(f"Fichier CSV créé : {csv_file}")

def RemplirCSV():
    for xml_file in glob.glob(os.path.join(diretory_path, '*.xml')):
        base_name = os.path.splitext(os.path.basename(xml_file))[0]
        csv_file = os.path.join(diretory_path, base_name + '.csv')
        tree = ET.parse(xml_file)
        root = tree.getroot()
        with open(csv_file, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            for track in root.findall('track'):
                track_id = track.get('id')
                for box in track.findall('box'):
                    frame = box.get('frame')
                    looking_elem = box.find('attribute[@name="Looking"]')
                    if looking_elem is not None:
                        looking = looking_elem.text
                    else:
                        looking = ''  # vide si pas trouvé
                    outside=box.get('outside')
                    occluded=box.get('occluded')   
                    xtl=box.get('xtl') 
                    ytl=box.get('ytl') 
                    xbr=box.get('xbr') 
                    ybr=box.get('ybr')     
                    writer.writerow([track_id, frame, looking,outside,occluded,xtl,ytl,xbr,ybr])

    print(f"Données ajoutées dans : {csv_file}")


def SupprimerXml(dossier):
    fichiers_xml = glob.glob(os.path.join(dossier, "*.xml"))
    for fichier in fichiers_xml:
        os.remove(fichier)
        print(f"{fichier} supprimé")
def main():
    createCSVFiles()
    RemplirCSV()
    SupprimerXml(dossier=diretory_path)

if __name__ == "__main__":
    main()            
