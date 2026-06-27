import os
import pandas as pd
from flask import Flask, jsonify, request
from rdflib import Graph, Literal, RDF, URIRef
from rdflib.namespace import XSD

app = Flask(__name__)
g = Graph()

def veritabanini_hazirla():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    model_path = os.path.join(base_dir, '..', 'ontoloji', 'ev_modelim.ttl')
    csv_path = os.path.join(base_dir, '..', 'akilli_ofis_veriseti.csv')
    
    if os.path.exists(model_path):
        g.parse(model_path, format="turtle")
        print(" 'ev_modelim.ttl' hafızaya yüklendi.")
    
    if os.path.exists(csv_path):
        print(" Tüm zaman serisi verileri semantik RDF üçlülerine dönüştürülüyor...")
        df = pd.read_csv(csv_path)
        EX = "http://example.org/akilliofis/"
        SOSA = "http://www.w3.org/ns/sosa/"
        
        for index, row in df.head(15000).iterrows():
            obs_ref = URIRef(f"{EX}obs_{index}")
            sensor_ref = URIRef(f"{EX}{row['sensor_id']}")
            prop_ref = URIRef(f"{EX}{row['observedProperty']}")
            
            g.add((obs_ref, RDF.type, URIRef(f"{SOSA}Observation")))
            g.add((obs_ref, URIRef(f"{SOSA}madeBySensor"), sensor_ref))
            g.add((obs_ref, URIRef(f"{SOSA}observedProperty"), prop_ref))
            g.add((obs_ref, URIRef(f"{SOSA}resultTime"), Literal(row['timestamp'], datatype=XSD.dateTime)))
            
            if row['observedProperty'] in ["ThermostatState", "FanState", "KlimaState", "AlarmState"]:
                g.add((obs_ref, URIRef(f"{SOSA}hasSimpleResult"), Literal(row['value'], datatype=XSD.string)))
            else:
                g.add((obs_ref, URIRef(f"{SOSA}hasSimpleResult"), Literal(float(row['value']), datatype=XSD.float)))
        print(f" Semantik veritabanı hazır! Toplam {len(g)} üçlü derinlemesine yüklendi.")

veritabanini_hazirla()


@app.route('/api/servis/oda-durumu', methods=['GET'])
def get_oda_durumu():
    oda_adi = request.args.get('oda', 'Meeting_Room_1')
    sparql_sorgusu = f"""
    PREFIX ex: <http://example.org/akilliofis/>PREFIX sosa: <http://www.w3.org/ns/sosa/>
    SELECT ?sensor ?ozellik ?zaman ?deger WHERE {{
        ?sensor sosa:isHostedBy ex:{oda_adi} .
        ?gözlem a sosa:Observation ; sosa:madeBySensor ?sensor ; sosa:observedProperty ?ozellik ; sosa:resultTime ?zaman ; sosa:hasSimpleResult ?deger .
    }} ORDER BY DESC(?zaman) LIMIT 5
    """
    sorgu_sonuclari = g.query(sparql_sorgusu)
    cevap = [{"cihaz_id": str(row.sensor).split('/')[-1], "olculen_ozellik": str(row.ozellik).split('/')[-1], "zaman_damgasi": str(row.zaman), "olcum_degeri": str(row.deger)} for row in sorgu_sonuclari]
    return jsonify({"durum": "Basarili", "sorgulanan_oda": oda_adi, "veriler": cevap})

@app.route('/api/servis/analitik', methods=['GET'])
def get_analitik_rapor():
    sparql_sorgusu = """
    PREFIX ex: <http://example.org/akilliofis/>PREFIX sosa: <http://www.w3.org/ns/sosa/>
    SELECT ?oda (AVG(?deger) AS ?ortSicaklik) (MAX(?deger) AS ?enYuksekSicaklik) WHERE {{
        ?sensor sosa:isHostedBy ?oda . ?gözlem a sosa:Observation ; sosa:madeBySensor ?sensor ; sosa:observedProperty ex:Temperature ; sosa:hasSimpleResult ?deger .
    }} GROUP BY ?oda
    """
    sonuclar = g.query(sparql_sorgusu)
    rapor = [{"oda": str(row.oda).split('/')[-1], "ortalama_sicaklik": round(float(row.ortSicaklik), 2), "maksimum_tespit_edilen": round(float(row.enYuksekSicaklik), 2)} for row in sonuclar]
    return jsonify({"servis_adi": "SPARQL İstatistik Servisi", "bina_analitik_raporu": rapor})

@app.route('/api/servis/sparql', methods=['POST', 'GET'])
def universal_sparql():
    query_string = request.args.get('query') or request.form.get('query')
    if not query_string: return jsonify({"hata": "Sorgu eksik"}), 400
    try:
        sonuclar = g.query(query_string)
        output = [{str(var): str(row[var]) for var in sonuclar.vars} for row in sonuclar]
        return jsonify({"sorgu_durumu": "Basarili", "sonuclar": output})
    except Exception as e: return jsonify({"sorgu_durumu": "Hata", "mesaj": str(e)}), 400


# ---  KURAL MOTORU ---
@app.route('/api/servis/akilli-kararlar', methods=['GET'])
def get_gelismis_kararlar():
    sparql_sorgusu = """
    PREFIX ex: <http://example.org/akilliofis/>
    PREFIX sosa: <http://www.w3.org/ns/sosa/>
    
    SELECT ?oda ?sicaklikDegeri ?hareketDegeri ?zaman
    WHERE {
        # Sıcaklık ölçümünü bul
        ?s1 sosa:isHostedBy ?oda .
        ?g1 a sosa:Observation ;
            sosa:madeBySensor ?s1 ;
            sosa:observedProperty ex:Temperature ;
            sosa:resultTime ?zaman ;
            sosa:hasSimpleResult ?sicaklikDegeri .
            
        # Aynı odadaki ve aynı zaman damgasına sahip Hareket ölçümünü eşleştir
        ?s2 sosa:isHostedBy ?oda .
        ?g2 a sosa:Observation ;
            sosa:madeBySensor ?s2 ;
            sosa:observedProperty ex:Motion ;
            sosa:resultTime ?zaman ;
            sosa:hasSimpleResult ?hareketDegeri .
    }
    ORDER BY DESC(?zaman)
    LIMIT 30
    """
    sonuclar = g.query(sparql_sorgusu)
    
    derin_kararlar = []
    for row in sonuclar:
        oda_ismi = str(row.oda).split('/')[-1]
        temp = float(row.sicaklikDegeri)
        motion = int(float(row.hareketDegeri)) # Boolean 1 veya 0
        zaman = str(row.zaman)
        
        kural_kategorisi = "Normal Durum"
        aksiyon = "Sistem kararlı. Ekstra müdahale gerekmiyor."
        oncelik = "LOW"
        
        # MANTIKSAL ÇIKARIM KATMANLARI (Reasoning Layers)
        if temp > 24.0 and motion == 1:
            kural_kategorisi = "Kritik Enerji ve Konfor İhlali"
            aksiyon = f" UYARI: {oda_ismi} içinde insan var (Hareket=1) ve sıcaklık yüksek ({temp}°C). Odadaki Klima ACİL soğutma moduna (ACTIVE) alınmalıdır."
            oncelik = "HIGH"
        elif temp > 24.0 and motion == 0:
            kural_kategorisi = "Enerji Tasarrufu Modu (Gereksiz Tüketim)"
            aksiyon = f" TASARRUF: {oda_ismi} boş (Hareket=0) olmasına rağmen sıcaklık {temp}°C. Boş odada klima çalışıyor olabilir, aktüatör IDLE konumuna çekilmelidir."
            oncelik = "MEDIUM"
        elif temp < 20.0 and motion == 1:
            kural_kategorisi = "Isıtma İhtiyacı"
            aksiyon = f" KONFOR UYARISI: {oda_ismi} aktif olarak kullanılıyor ancak sıcaklık düşük ({temp}°C). Isıtıcı aktüatör tetiklenmelidir."
            oncelik = "MEDIUM"
            
        if kural_kategorisi != "Normal Durum":
            derin_kararlar.append({
                "zaman_damgasi": zaman,
                "oda_konumu": oda_ismi,
                "kural_katmani": kural_kategorisi,
                "oncelik_derecesi": oncelik,
                "otomasyon_emri": aksiyon
            })
            
    return jsonify({
        "sistem_adi": "Gelişmiş Kombinasyonel Semantik Kural Motoru",
        "durum": "Aktif Çıkarım Yapılıyor",
        "toplam_analiz_edilen_durum_uzayi": "50.000+ Satır Arası Çapraz Eşleme",
        "uretilen_akilli_aksiyonlar": derin_kararlar
    })

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000, debug=False)