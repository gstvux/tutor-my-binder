import urllib.request
import json

def download_and_map():
    print("Baixando Bulk Data do Scryfall (isso pode levar um minuto)...")
    url = "https://api.scryfall.com/bulk-data/default-cards"
    req = urllib.request.urlopen(url)
    bulk_meta = json.loads(req.read())
    download_uri = bulk_meta['download_uri']
    
    # Download the actual data
    print(f"Baixando dados de {download_uri}...")
    req2 = urllib.request.urlopen(download_uri)
    cards = json.loads(req2.read())
    
    # Create mapping
    mapping = {}
    for card in cards:
        name = card.get('name')
        set_code = card.get('set')
        if name and set_code:
            mapping[f"{name.lower()}_{set_code.lower()}"] = card.get('id')
            
    print(f"Mapeamento concluído! {len(mapping)} cartas carregadas na memória.")
    return mapping
