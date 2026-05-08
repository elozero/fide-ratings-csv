import requests
import zipfile
import io
import xml.etree.ElementTree as ET
import csv

def download_and_convert(url, output_filename):
    print(f"Downloading {url}...")
    
    # 1. Download ZIP file
    response = requests.get(url)
    if response.status_code != 200:
        print(f"Error downloading: {response.status_code}")
        return

    # 2. Extract ZIP in memory
    with zipfile.ZipFile(io.BytesIO(response.content)) as z:
        # Find the first .xml file in the archive
        xml_file_name = [name for name in z.namelist() if name.endswith('.xml')][0]
        with z.open(xml_file_name) as xml_file:
            print(f"Processing {xml_file_name}...")
            tree = ET.parse(xml_file)
            root = tree.getroot()

            # 3. Convert XML to CSV
            players = root.findall('player')
            if not players:
                print("No player data found.")
                return

            # Extract headers from the first player element
            headers = [child.tag for child in players[0]]

            with open(output_filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(headers)
                
                for player in players:
                    row = [player.find(tag).text if player.find(tag) is not None else "" for tag in headers]
                    writer.writerow(row)

    print(f"Done! Saved as: {output_filename}\n")

# Automate for all three lists
tasks = [
    ("https://ratings.fide.com/download/standard_rating_list_xml.zip", "fide_standard.csv"),
    ("https://ratings.fide.com/download/rapid_rating_list_xml.zip", "fide_rapid.csv"),
    ("https://ratings.fide.com/download/blitz_rating_list_xml.zip", "fide_blitz.csv")
]

for url, filename in tasks:
    download_and_convert(url, filename)

