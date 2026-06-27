import os
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def generate_synthetic_data():
    print("🔄 Sentetik IoT veri seti üretimi başlıyor...")
    
    # 1. PARAMETRELER ( 2 hafta ve 5 dakikalık aralıklar)
    start_date = datetime(2026, 5, 1, 0, 0, 0)
    end_date = datetime(2026, 5, 15, 0, 0, 0) # tam 14 gün (2 hafta)
    delta = timedelta(minutes=5)

    # Zaman damgalarını (timestamps) oluştur
    timestamps = []
    current = start_date
    while current < end_date:
        timestamps.append(current)
        current += delta

    # 2. CİHAZ VE LOKASYON BİLGİLERİ
    devices = [
        # Toplantı Odası (Meeting_Room_1)
        {"id": "sensor_01", "property": "Temperature", "unit": "Celsius", "location": "Meeting_Room_1"},
        {"id": "sensor_02", "property": "Humidity", "unit": "Percent", "location": "Meeting_Room_1"},
        {"id": "sensor_03", "property": "Motion", "unit": "Boolean", "location": "Meeting_Room_1"},
        {"id": "sensor_04", "property": "Illuminance", "unit": "Lux", "location": "Meeting_Room_1"},
        {"id": "actuator_01", "property": "ThermostatState", "unit": "StatusString", "location": "Meeting_Room_1"},
        
        # Açık Ofis (Open_Office_1)
        {"id": "sensor_05", "property": "Temperature", "unit": "Celsius", "location": "Open_Office_1"},
        {"id": "sensor_06", "property": "Humidity", "unit": "Percent", "location": "Open_Office_1"},
        {"id": "sensor_07", "property": "Motion", "unit": "Boolean", "location": "Open_Office_1"},
        {"id": "sensor_08", "property": "Illuminance", "unit": "Lux", "location": "Open_Office_1"},
        {"id": "actuator_02", "property": "FanState", "unit": "StatusString", "location": "Open_Office_1"},
        
        # Mutfak (Kitchen_1)
        {"id": "sensor_09", "property": "Temperature", "unit": "Celsius", "location": "Kitchen_1"},
        {"id": "sensor_10", "property": "Motion", "unit": "Boolean", "location": "Kitchen_1"},
        {"id": "actuator_03", "property": "AlarmState", "unit": "StatusString", "location": "Kitchen_1"},
        
        # Yönetici Odası (Manager_Office)
        {"id": "sensor_12", "property": "Temperature", "unit": "Celsius", "location": "Manager_Office"},
        {"id": "sensor_13", "property": "Motion", "unit": "Boolean", "location": "Manager_Office"},
        {"id": "actuator_04", "property": "KlimaState", "unit": "StatusString", "location": "Manager_Office"}
    ]

    data = []
    np.random.seed(42) # Her çalışmada aynı tutarlı veriyi üretmek için

    # 3. VERİ ÜRETİM DÖNGÜSÜ
    for ts in timestamps:
        # Ofis mantığı: Saat 08:00 - 18:00 arası mesai saatidir (Ofis doludur)
        is_working_hour = 8 <= ts.hour <= 18
        # Hafta sonu kontrolü (Cumartesi=5, Pazar=6) -> Hafta sonu ofis genel olarak boştur
        is_weekend = ts.weekday() >= 5
        
        # Ofisin gerçekten aktif olma durumu
        is_active = is_working_hour and not is_weekend

        for dev in devices:
            val = None
            status = "ON" # Cihazların şebekeye bağlı ve açık olduğunu varsayıyoruz
            
            # Sensör tipine göre mantıklı matematiksel dalgalanmalar oluşturma
            if dev["property"] == "Temperature":
                base_temp = 23.0 if is_active else 19.5
                val = round(base_temp + np.random.uniform(-1.2, 1.2), 2)
                
            elif dev["property"] == "Humidity":
                base_hum = 45.0 if is_active else 50.0
                val = round(base_hum + np.random.uniform(-4.0, 4.0), 2)
                
            elif dev["property"] == "Motion":
                # Mesai saatinde hareket ihtimali %75, gece veya hafta sonu %2
                prob = 0.75 if is_active else 0.02
                val = int(np.random.choice([1, 0], p=[prob, 1-prob]))
                
            elif dev["property"] == "Illuminance":
                
                if 7 <= ts.hour <= 19:
                    val = round(450.0 + np.random.uniform(-30, 30), 2)
                else:
                    val = 0.0
                    
            elif dev["property"] in ["ThermostatState", "FanState", "KlimaState", "AlarmState"]:
              
                val = "ACTIVE" if (is_active and np.random.rand() > 0.2) else "IDLE"
            
            # Kriterlerdeki tüm alanları tek tek sözlüğe ekle
            data.append({
                "timestamp": ts.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "sensor_id": dev["id"],
                "observedProperty": dev["property"],
                "value": val,
                "unit": dev["unit"],
                "location": dev["location"],
                "device_status": status
            })

    # 4. DOSYAYI KAYDETME
    df = pd.DataFrame(data)
    
    # Proje ana dizininde (scripts klasörünün bir üstünde) veri setini kaydetmek için yol ayarı
    output_path = os.path.join(os.path.dirname(__file__), '..', 'akilli_ofis_veriseti.csv')
    df.to_csv(output_path, index=False)
    
    print(f" Başarılı! Toplam {len(df)} satır veri üretildi.")
    print(f" Dosya konumu: {os.path.abspath(output_path)}")

if __name__ == "__main__":
    generate_synthetic_data()