import pandas as pd
import requests
from bs4 import BeautifulSoup
import time
import random
import re
import os

# --- AYARLAR ---
input_file = "all_models.csv"
output_file = "ultimate_cars_data_v.csv" 

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/110.0.0.0 Safari/537.36"
}

# 1. Listeyi Yükle
if not os.path.exists(input_file):
    print(f"🚨 HATA: '{input_file}' yok!")
    exit()

df_models = pd.read_csv(input_file)
print(f" BASLIYOR: {len(df_models)} Model Taranacak.\n")

all_cars_data = []

# --- DÖNGÜ ---
for index, row in df_models.iterrows():
    brand = row['Marka']
    model_name = row['Model']
    model_url = row['Link']
    
    print(f"[{index+1}/{len(df_models)}] {brand} - {model_name} taraniyor...", end=" ")
    
    try:
        response = requests.get(model_url, headers=headers, timeout=15)
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'lxml')
            generations = soup.find_all("a", class_="position")
            
            if generations:
                for gen in generations:
                    gen_link = "https://www.auto-data.net" + gen['href']
                    gen_name = gen.text.strip()
                    
                    try:
                        res_gen = requests.get(gen_link, headers=headers, timeout=10)
                        soup_gen = BeautifulSoup(res_gen.content, 'lxml')
                        table = soup_gen.find("table", class_="carlist")
                        
                        if table:
                            engines = table.find_all("a")
                            
                            for eng in engines:
                                eng_link = "https://www.auto-data.net" + eng['href']
                                eng_name = eng.text.strip()
                                
                                try:
                                    res_eng = requests.get(eng_link, headers=headers, timeout=10)
                                    if res_eng.status_code == 200:
                                        soup_eng = BeautifulSoup(res_eng.content, 'lxml')
                                        rows = soup_eng.find_all("tr")
                                        
                                        car_data = {
                                            "Marka": brand, "Model": model_name, 
                                            "Kasa": gen_name, "Motor": eng_name,
                                            "Link": eng_link
                                        }
                                        
                                        for r in rows:
                                            text = r.text.strip().lower()
                                            val_cell = r.find("td")
                                            val = val_cell.text.strip() if val_cell else ""
                                            
                                            # --- YAKIT VERİLERİ (GÜNCELLENDİ) ---
                                            
                                            # 1. Ortalama (Combined)
                                            if "l/100 km" in text and "combined" in text:
                                                nums = re.findall(r"[-+]?\d*\.\d+|\d+", val)
                                                if nums: car_data["Tuketim_Ortalama"] = float(nums[0])

                                            # 2. Şehir Dışı (Extra Urban) - Önce buna bakıyoruz!
                                            elif "l/100 km" in text and "extra urban" in text:
                                                nums = re.findall(r"[-+]?\d*\.\d+|\d+", val)
                                                if nums: car_data["Tuketim_Sehir_Disi"] = float(nums[0])

                                            # 3. Şehir İçi (Urban) - "Extra" kelimesi olmayacak
                                            elif "l/100 km" in text and "urban" in text:
                                                nums = re.findall(r"[-+]?\d*\.\d+|\d+", val)
                                                if nums: car_data["Tuketim_Sehir_Ici"] = float(nums[0])

                                            # --- DİĞER VERİLER ---
                                            elif "fuel type" in text: car_data["Yakit_Tipi"] = val
                                            elif "power" in text and "hp" in text:
                                                nums = re.findall(r"\d+", val)
                                                if nums and "Guc_HP" not in car_data: car_data["Guc_HP"] = int(nums[0])
                                            elif "acceleration" in text and "0 - 100" in text:
                                                nums = re.findall(r"[-+]?\d*\.\d+|\d+", val)
                                                if nums: car_data["Hizlanma_0_100"] = float(nums[0])
                                            elif "maximum speed" in text:
                                                nums = re.findall(r"\d+", val)
                                                if nums: car_data["Max_Hiz"] = int(nums[0])
                                            elif "fuel tank capacity" in text:
                                                nums = re.findall(r"\d+", val)
                                                if nums: car_data["Depo"] = int(nums[0])
                                            elif "start of production" in text:
                                                nums = re.findall(r"\d{4}", val)
                                                if nums: car_data["Yil"] = int(nums[0])

                                        # En azından bir tüketim verisi varsa kaydet
                                        if "Tuketim_Ortalama" in car_data:
                                            all_cars_data.append(car_data)
                                            print(".", end="", flush=True)
                                            
                                except: pass
                    except: pass
                print(" ✅")
            else: print(" ⚠️ Nesil Yok")
        else: print(" ❌ Baglanti Yok")
    except Exception as e: print(f" ❌ Hata: {e}")

    # Checkpoint
    if (index + 1) % 5 == 0:
        pd.DataFrame(all_cars_data).to_csv(output_file, index=False)
        print(f"\n💾 Kayit: {len(all_cars_data)} arac cepte.\n")
    
    time.sleep(1)

# Final
if len(all_cars_data) > 0:
    pd.DataFrame(all_cars_data).to_csv(output_file, index=False)
    print(f"\n BITTI! {len(all_cars_data)} satir veri '{output_file}' dosyasina indirildi.")    
                                    