import requests
import time

class ScryfallAPI:
    BASE_URL = "https://api.scryfall.com"

    @classmethod
    def get_card_image(cls, card_name, edition=None):
        """Busca a URL da imagem da carta na Scryfall."""
        params = {"exact": card_name}
        if edition:
            params["set"] = edition # Scryfall usa códigos de set (ex: 'lea' para Alpha)

        try:
            # Respeitando a política de taxa de limite da Scryfall (50-100ms entre requests)
            time.sleep(0.1)
            response = requests.get(f"{cls.BASE_URL}/cards/named", params=params)
            
            if response.status_code == 200:
                data = response.json()
                # Tenta pegar a imagem normal, se não existir (cards face-dupla), pega do card_faces
                if "image_uris" in data:
                    return data["image_uris"]["normal"]
                elif "card_faces" in data:
                    return data["card_faces"][0]["image_uris"]["normal"]
            
            # Se não achar com edição, tenta busca genérica só pelo nome
            if edition:
                return cls.get_card_image(card_name)
                
            return None
        except Exception as e:
            print(f"Erro ao buscar imagem no Scryfall: {e}")
            return None
