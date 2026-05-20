# Web Arastirma Agenti

Konu ver, web'i tarasin, Markdown rapor uretisin. Gercek bir AI agent mimarisi:
arama, analiz ve rapor uretme adimlarini otomatik gerceklestiriyor.

## Nasil Calisir

```
Konu Girisi
    |
    v
Groq: 3 Farkli Arama Sorgusu Olustur
    |
    v
Tavily API: Her Sorgu icin Web Aramasi
    |
    v
Groq: Her Kaynagi Analiz Et
    |
    v
Groq: Tum Analizleri Birlestir -> Markdown Rapor
    |
    v
rapor_<konu>_<tarih>.md olarak kaydet
```

## Kurulum

```bash
git clone https://github.com/muryill/web-arastirma-agenti.git
cd web-arastirma-agenti

python3 -m pip install -r requirements.txt

cp .env.example .env
# .env dosyasina API key'leri gir
```

## API Key'leri

Her ikisi de tamamen ucretsiz:

| Servis | Ucretsiz Limit | Link |
|--------|---------------|------|
| Groq   | Cok cömert    | https://console.groq.com |
| Tavily | Ayda 1000 arama | https://tavily.com |

.env dosyasi:
```
GROQ_API_KEY=gsk_...
TAVILY_API_KEY=tvly-...
```

## Kullanim

```bash
# Direkt konu ver
python3 agent.py "yapay zeka ve gelecek"
python3 agent.py "Python FastAPI kullanimi"
python3 agent.py "elektrikli araclar 2024"

# Interaktif mod
python3 agent.py
```

## Ornek Cikti

```
=======================================================
  WEB ARASTIRMA AGENTI
  Konu: yapay zeka ve gelecek
=======================================================

ADIM 1: Arama sorgulari olusturuluyor...
   Sorgular: ['artificial intelligence future', ...]

ADIM 2: Web'de aranıyor...
   Aranıyor: artificial intelligence future
   5 sonuc bulundu.

ADIM 3: Kaynaklar analiz ediliyor...
   [1/5] McKinsey Global Institute - AI Report...
   [2/5] World Economic Forum...

ADIM 4: Rapor hazirlaniyor...

  Tamamlandi!
  Kaydedildi: rapor_yapay_zeka_20241215_1430.md
=======================================================

# Yapay Zeka ve Gelecek - Arastirma Raporu

## Ozet
...

## Temel Bulgular
...
```

## Teknik Detaylar

- LLM: llama-3.3-70b-versatile (Groq)
- Arama: Tavily API (AI arastirma icin optimize edilmis)
- Cikti: Markdown formatinda rapor dosyasi
- Konusma: Her kaynak ayri ayri analiz edilip birlestirilir

## Proje Yapisi

```
web-arastirma-agenti/
├── agent.py           # Ana agent
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Gelistirme Fikirleri

- [ ] Streamlit ile web arayuzu
- [ ] PDF rapor ciktisi
- [ ] Zamanlanmis arastirma (cron ile gunluk rapor)
- [ ] Coklu dil destegi

## Lisans

MIT License
