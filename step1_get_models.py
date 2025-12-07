import requests
from bs4 import BeautifulSoup
import pandas as pd
import time

targets = [
    {"Marka": "Volkswagen", "Url": "https://www.auto-data.net/en/volkswagen-brand-80"},
    {"Marka": "Opel", "Url": "https://www.auto-data.net/en/opel-brand-19"},
    {"Marka": "Honda", "Url": "https://www.auto-data.net/en/honda-brand-127"}
]

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/110.0.0.0 Safari/537.36"
}

all_models_list = []

print("🚀 Model Listesi Oluşturuluyor...\n")

for target in targets:
    brand_name = target['Marka']
    url = target['Url']

    print(f"📡 {brand_name} bağlanılıyor...", end=" ")

    try:
        response = requests.get(url, headers=headers)

        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'lxml')

            models = soup.find_all("a", class_="modeli")
            print(f"✅ {len(models)} model bulundu.")

            for car in models:
                raw_name = car.text.strip()
                clean_name = raw_name.split('\n')[0]

                link = "https://www.auto-data.net" + car['href']

                all_models_list.append({
                    "Marka": brand_name,
                    "Model": clean_name,
                    "Link": link
                })
        
        else:
            print("❌ Hata! Bağlanılamadı.")
    except Exception as e:
        print(f"❌ Kod Hatası: {e}")

    time.sleep(1)

print("-" * 30)
if len(all_models_list) > 0:
    df = pd.DataFrame(all_models_list)
    # İşte burası önemli: Dosya adını 'all_models.csv' yapıyoruz ki sonraki kod bunu bulsun
    df.to_csv("all_models.csv", index=False)
    print(f"🎉 HARİKA! 'all_models.csv' dosyası oluşturuldu. ({len(df)} model)")
else:
    print("😔 Veri çekilemedi.")






        
        