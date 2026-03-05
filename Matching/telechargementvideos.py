import requests

url = "https://uncloud.univ-nantes.fr/public.php/dav/files/kjHrHkNXTicdx5g/Processed%20file/Main%20videos/?accept=zip"
output_path = "videos.zip"

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/142.0.7444.60 Safari/537.36"
}

response = requests.get(url, headers=headers, stream=True)

if response.status_code == 200:
    with open(output_path, "wb") as f:
        for chunk in response.iter_content(chunk_size=8192):
            if chunk:
                f.write(chunk)
    print("Téléchargement terminé :", output_path)
else:
    print(" Échec du téléchargement, status code :", response.status_code)