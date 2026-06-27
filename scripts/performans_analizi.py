import os
import time
import requests
import matplotlib.pyplot as plt

BASE_URL = "http://127.0.0.1:5000/api/servis"

def performans_ve_grafik_uret():
    print(" === ENTEGRASYON VE PERFORMANS GRAFİK ANALİZİ BAŞLADI === \n")
    
    # Test Senaryoları
    test_senaryolari = [
        {"isim": "Basit Filtreleme\n(Oda Durumu)", "url": f"{BASE_URL}/oda-durumu?oda=Meeting_Room_1"},
        {"isim": "SPARQL Aggregation\n(Analitik Rapor)", "url": f"{BASE_URL}/analitik"},
        {"isim": "Kombinasyonel Reasoning\n(Akıllı Kararlar)", "url": f"{BASE_URL}/akilli-kararlar"}
    ]
    
    servis_isimleri = []
    süreler = []
    
    print("-" * 75)
    print(f"{'TEST EDİLEN SERVİS UÇ NOKTASI':<45} | {'TEPKİ SÜRESİ (ms)':<15}")
    print("-" * 75)
    
    for senaryo in test_senaryolari:
        baslangic = time.time()
        try:
            res = requests.get(senaryo["url"])
            durum_kodu = res.status_code
        except Exception:
            print(" Sunucu kapalı! Önce 'semantic_isleyici.py' çalıştırılmalı.")
            return
            
        bitis = time.time()
        gecen_sure_ms = round((bitis - baslangic) * 1000, 2)
        
        print(f"{senaryo['isim'].replace('\n', ' '):<45} | {gecen_sure_ms:<15} ms")
        
       
        servis_isimleri.append(senaryo["isim"])
        süreler.append(gecen_sure_ms)
        
    print("-" * 75)
    
    #  MATPLOTLIB İLE GRAFİK ÇİZİMİ
    print("\n Görsel grafik oluşturuluyor...")
    plt.figure(figsize=(8, 5))
    
    # Sütun grafiği oluşturma 
    renkler = ['#3498db', '#2ecc71', '#e74c3c']
    bars = plt.bar(servis_isimleri, süreler, color=renkler, width=0.5, edgecolor='black')
    
    # Grafik başlıkları ve düzenlemeleri
    plt.title("Semantik IoT Servisi Sorgu Yanıt Süreleri (Performance Analysis)", fontsize=12, fontweight='bold', pad=15)
    plt.xlabel("Test Edilen Semantik Servis Uç Noktaları", fontsize=10, labelpad=10)
    plt.ylabel("Tepki Süresi (Milisaniye - ms)", fontsize=10)
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    
    # Sütunların üzerine milisaniye değerlerini yazma
    for bar in bars:
        yval = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2.0, yval + (max(süreler)*0.02), f"{yval} ms", ha='center', va='bottom', fontweight='bold')
    
    
    plt.tight_layout()
    

    base_dir = os.path.dirname(os.path.abspath(__file__))
    grafik_yolu = os.path.join(base_dir, '..', 'ontoloji', 'performans_grafigi.png')
    plt.savefig(grafik_yolu, dpi=300) # Yüksek çözünürlükte kaydet
    plt.close()
    
    print(f" Harika! Grafik başarıyla üretildi ve rapora eklenmeye hazır hale getirildi.")
    print(f" Grafik Konumu: {os.path.abspath(grafik_yolu)}")

if __name__ == "__main__":
    performans_ve_grafik_uret()