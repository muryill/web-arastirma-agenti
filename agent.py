"""
Web Arastirma Agenti
Groq API + Tavily API (ayda 1000 ucretsiz arama, sadece email)
"""

import os
import sys
import json
import time
import re
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

import requests
from groq import Groq

GROQ_MODEL  = "llama-3.3-70b-versatile"
MAX_SOURCES = 5
TIMEOUT     = 10


# ── TOOL 1: Tavily ile Arama ──────────────────────────────────
def web_search(query: str, max_results: int = MAX_SOURCES) -> list[dict]:
    print(f"   🔍 Aranıyor: {query}")
    try:
        resp = requests.post(
            "https://api.tavily.com/search",
            json={
                "api_key":        os.environ.get("TAVILY_API_KEY"),
                "query":          query,
                "max_results":    max_results,
                "include_answer": True,
            },
            timeout=TIMEOUT,
        )
        data = resp.json()
        results = []
        for item in data.get("results", []):
            results.append({
                "title":   item.get("title", ""),
                "url":     item.get("url", ""),
                "snippet": item.get("content", "")[:600],
            })
        print(f"   ✅ {len(results)} sonuc bulundu.")
        return results
    except Exception as e:
        print(f"   ⚠️  Hata: {e}")
        return []


# ── TOOL 2: Kaynak Analiz ─────────────────────────────────────
def analyze_source(client: Groq, topic: str, source: dict) -> str:
    text = source.get("snippet", "")
    if not text:
        return "Icerik alinamadi."
    resp = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {"role": "system", "content": "Verilen metinden konuyla ilgili en onemli bilgileri Turkce olarak cikar. Kisaca yaz."},
            {"role": "user",   "content": f"Konu: {topic}\n\nMetin:\n{text}\n\nEn onemli 3-5 bilgiyi cikar."}
        ],
        temperature=0.2, max_tokens=400,
    )
    return resp.choices[0].message.content.strip()


# ── TOOL 3: Rapor Uret ────────────────────────────────────────
def generate_report(client: Groq, topic: str, analyses: list[dict]) -> str:
    sources_text = "\n".join(
        f"Kaynak {i+1} - {a['title']}:\n{a['analysis']}"
        for i, a in enumerate(analyses)
    )
    resp = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {"role": "system", "content": "Sen uzman bir arastirmaci ve teknik yazarsin. Kapsamli, akici Turkce arastirma raporu yaz."},
            {"role": "user",   "content": f"Konu: {topic}\n\nKaynak bilgileri:\n{sources_text}\n\nMarkdown formatinda yaz:\n# {topic} - Arastirma Raporu\n\n## Ozet\n\n## Temel Bulgular\n\n## Detayli Analiz\n\n## Sonuc"}
        ],
        temperature=0.4, max_tokens=2048,
    )
    return resp.choices[0].message.content.strip()


# ── Ana Agent ─────────────────────────────────────────────────
def run_agent(topic: str):
    print(f"\n{'='*55}")
    print(f"  🤖 WEB ARASTIRMA AGENTI")
    print(f"  Konu: {topic}")
    print(f"{'='*55}\n")

    client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

    # ADIM 1: Sorgular
    print("📋 ADIM 1: Arama sorgulari olusturuluyor...")
    try:
        q_resp = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "system", "content": 'Verilen konu icin 3 farkli Ingilizce arama sorgusu olustur. Sadece JSON listesi: ["sorgu1", "sorgu2", "sorgu3"]'},
                {"role": "user",   "content": f"Konu: {topic}"}
            ],
            temperature=0.3, max_tokens=150,
        )
        raw     = q_resp.choices[0].message.content.strip().replace("```json","").replace("```","").strip()
        queries = json.loads(raw)
    except Exception:
        queries = [topic, f"{topic} explained", f"{topic} 2024"]

    print(f"   Sorgular: {queries}\n")

    # ADIM 2: Arama
    print("🔎 ADIM 2: Web'de aranıyor...")
    all_results, seen = [], set()
    for q in queries:
        for r in web_search(q):
            if r["url"] not in seen:
                seen.add(r["url"])
                all_results.append(r)
        time.sleep(0.3)

    if not all_results:
        print("❌ Sonuc bulunamadi.")
        return

    all_results = all_results[:MAX_SOURCES]
    print(f"\n   Toplam {len(all_results)} kaynak bulundu.\n")

    # ADIM 3: Analiz
    print("📖 ADIM 3: Kaynaklar analiz ediliyor...")
    analyses = []
    for i, source in enumerate(all_results, 1):
        print(f"   [{i}/{len(all_results)}] {source['title'][:60]}...")
        analysis = analyze_source(client, topic, source)
        analyses.append({"title": source["title"], "url": source["url"], "analysis": analysis})
        time.sleep(0.3)

    # ADIM 4: Rapor
    print("\n📝 ADIM 4: Rapor hazirlaniyor...")
    report  = generate_report(client, topic, analyses)
    report += "\n\n---\n### Kaynaklar\n"
    for i, a in enumerate(analyses, 1):
        if a["url"]:
            report += f"\n{i}. [{a['title'][:70]}]({a['url']})"

    safe  = re.sub(r"[^\w\s-]", "", topic).strip().replace(" ", "_")[:40]
    fname = f"rapor_{safe}_{datetime.now().strftime('%Y%m%d_%H%M')}.md"
    with open(fname, "w", encoding="utf-8") as f:
        f.write(f"*Olusturulma: {datetime.now().strftime('%d.%m.%Y %H:%M')}*\n\n{report}")

    print(f"\n{'='*55}")
    print(f"  ✅ Tamamlandi!  💾 {fname}")
    print(f"{'='*55}\n")
    print(report)


def main():
    if not os.environ.get("GROQ_API_KEY"):
        print("❌ GROQ_API_KEY bulunamadi!")
        sys.exit(1)
    if not os.environ.get("TAVILY_API_KEY"):
        print("❌ TAVILY_API_KEY bulunamadi!")
        print("   https://tavily.com adresinden ucretsiz key al (ayda 1000 arama)")
        print("   .env dosyasina ekle: TAVILY_API_KEY=tvly-...")
        sys.exit(1)

    topic = " ".join(sys.argv[1:]) if len(sys.argv) >= 2 else input("Konu: ").strip()
    if not topic:
        sys.exit(1)
    run_agent(topic)


if __name__ == "__main__":
    main()
