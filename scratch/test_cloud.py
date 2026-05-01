import cloudscraper
from bs4 import BeautifulSoup
import re

scraper = cloudscraper.create_scraper()
card = "Dreadhorde Arcanist"
url = f"https://www.ligamagic.com.br/?view=cards/card&card={card.replace(' ', '+')}"

print(f"Testando com: {card}")
print(f"URL: {url}")

response = scraper.get(url, timeout=15)
print(f"Status: {response.status_code}")

soup = BeautifulSoup(response.text, 'html.parser')
containers = soup.find_all("div", class_="container-price-mkp")

if not containers:
    print("❌ Nenhum container de preço encontrado.")
    # Vamos ver se estamos na página certa
    title = soup.find("title")
    print(f"Título da página: {title.get_text() if title else 'N/A'}")
    # Salva para inspeção
    with open("debug_cloud.html", "w") as f:
        f.write(response.text)
else:
    print(f"✅ Encontrados {len(containers)} containers de preço.")
    for container in containers:
        indicator = container.find("div", class_=lambda x: x and "extras_" in x)
        type_name = "Normal" if "extras_n" in str(indicator) else "Foil"
        price_el = container.find("div", class_="min")
        if price_el:
            price_text = price_el.find("div", class_="price").get_text()
            print(f"   - {type_name}: {price_text}")
