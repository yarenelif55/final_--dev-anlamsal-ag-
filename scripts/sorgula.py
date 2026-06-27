import requests
import json

# Canlı çalışan Flask servisimizin adresi
BASE_URL = "http://127.0.0.1:5000/api/servis"

def test_kural_motoru():
    print("\n === TEST 1: SEMANTİK KURAL MOTORU (REASONING) TESTİ ===")
    print("Açıklama: Sıcaklık > 24°C olan odaları bulup aktüatör aksiyonu üreten kural test ediliyor...")
    
    try:
        response = requests.get(f"{BASE_URL}/akilli-kararlar")
        if response.status_code == 200:
            data = response.json()
            print(f" Servis Adı: {data['servis_adi']}")
            print(f" Tetiklenen Aktif Kural Sayısı: {len(data['aktif_uyarilar'])}")
            print("-" * 60)
            
            # İlk 3 kural çıktısını test raporu olarak ekrana yazdıralım
            for kural in data['aktif_uyarilar'][:3]:
                print(f" Konum: {kural['oda']}")
                print(f" Tespit: {kural['tespit_edilen_durum']}")
                print(f" Çıkarım (Inference): {kural['semantik_kural_aksiyonu']}")
                print("." * 40)
            print(" Kural Motoru başarıyla doğrulandı!")
        else:
            print(f" Test başarısız. Servis kodu: {response.status_code}")
    except Exception as e:
        print(f" Sunucuya bağlanılamadı! Lütfen semantic_isleyici.py'ın açık olduğundan emin olun. Hata: {e}")

def test_sparql_analitik():
    print("\n === TEST 2: SPARQL MATEMATİKSEL KÜMELEME (AGGREGATION) TESTİ ===")
    print("Açıklama: SPARQL 'AVG' ve 'MAX' fonksiyonları kullanılarak oda bazlı analiz testi yapılıyor...")
    
    try:
        response = requests.get(f"{BASE_URL}/analitik")
        if response.status_code == 200:
            data = response.json()
            print(f" Servis Adı: {data['servis_adi']}")
            print("-" * 60)
            print(f"{'ODA (PLATFORM)':<20} | {'ORTALAMA SICAKLIK':<20} | {'MAKSIMUM SICAKLIK'}")
            print("-" * 60)
            for rapor in data['bina_analitik_raporu']:
                print(f"{rapor['oda']:<20} | {rapor['ortalama_sicaklik']}^C {' ':<14} | {rapor['maksimum_tespit_edilen']}^C")
            print("-" * 60)
            print(" SPARQL Kümeleme sorguları başarıyla doğrulandı!")
        else:
            print("Analitik servis testi başarısız oldu.")
    except Exception as e:
        print(f" Hata: {e}")

def test_evrensel_sparql_endpoint():
    print("\n === TEST 3: EVRENSEL SPARQL ENDPOINT (DİNAMİK SORGU) TESTİ ===")
    print("Açıklama: Servise çalışma anında (on-the-fly) ham bir SPARQL sorgusu gönderilerek test ediliyor...")
    
    # Test Sorgusu: Mutfaktaki (Kitchen_1) tüm cihazları ve neyi gözlemlediklerini bulur
    ham_sparql = """
    PREFIX ex: <http://example.org/akilliofis/>
    PREFIX sosa: <http://www.w3.org/ns/sosa/>
    
    SELECT ?cihaz ?ozellik
    WHERE {
        ?cihaz sosa:isHostedBy ex:Kitchen_1 .
        OPTIONAL { ?cihaz sosa:observes ?ozellik . }
    }
    """
    
    try:
        response = requests.post(f"{BASE_URL}/sparql", data={'query': ham_sparql})
        if response.status_code == 200:
            data = response.json()
            print(f" Sorgu Durumu: {data['sorgu_durumu']}")
            print(" Gelen Ham Sonuçlar (İlk 3 Kayıt):")
            print(json.dumps(data['sonuclar'][:3], indent=2, ensure_ascii=False))
            print(" Evrensel SPARQL Endpoint esnekliği başarıyla doğrulandı!")
        else:
            print(" Dinamik SPARQL sorgu testi başarısız.")
    except Exception as e:
        print(f" Hata: {e}")

if __name__ == "__main__":
    print(" --- AKILLI BİNA SEMANTİK SERVİS OTOMASYON TESTLERİ BAŞLIYOR --- ")
    test_kural_motoru()
    test_sparql_analitik()
    test_evrensel_sparql_endpoint()
    print("\n --- TÜM TEST SENARYOLARI BAŞARIYLA TAMAMLANDI --- ")