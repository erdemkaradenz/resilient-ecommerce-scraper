# 🕸️ Resilient E-Commerce Scraper with AI Fallback & Automated DB Pipeline

[![Python](https://img.shields.io/badge/Python-3.10-blue.svg)](https://www.python.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-blue.svg)](https://www.postgresql.org/)
[![Docker](https://img.shields.io/badge/Docker-Enabled-blue.svg)](https://www.docker.com/)
[![CI/CD](https://img.shields.io/badge/GitHub_Actions-Passing-success.svg)]()

*(Türkçe açıklama aşağıdadır / Turkish description is below)*

## 📖 About The Project (English)
Traditional web scrapers are fragile; they break immediately when a website's UI (HTML/CSS) changes. This project aims to solve that problem by building a **"Self-Healing" Web Scraper Architecture**. 

Instead of failing on UI updates, this scraper uses **Pydantic** as a strict gatekeeper. If the CSS selectors fail and grab the wrong data (e.g., "Out of Stock" instead of a price), Pydantic catches it, prevents a database crash, and triggers an **LLM Fallback Mechanism (Ollama / Llama3)**. The LLM reads the raw HTML, intelligently extracts the correct data, and continues the pipeline flawlessly.

Furthermore, it includes a Dockerized PostgreSQL environment with `pg_cron` and Stored Procedures that run automatically every night at 00:00 to track daily price drops (discounts) without any manual intervention.

### 🚀 Key Features
* **Self-Healing Architecture:** Uses local LLMs (Ollama) as a fallback mechanism when standard BeautifulSoup CSS selectors fail.
* **Strict Data Validation:** Implements `Pydantic` models to ensure 100% data integrity before hitting the database.
* **Automated DB Pipeline:** Uses PostgreSQL `pg_cron` extension to run a nightly Stored Procedure that calculates >20% price drops and moves them to a VIP discount table.
* **CI/CD Integration:** Includes GitHub Actions workflows to automatically run `pytest` validation scenarios on every push.

### 🛠️ Technologies Used
* **Data Extraction & Validation:** Python, Requests, BeautifulSoup4, Pydantic
* **AI Integration:** Ollama (Llama3 / Mistral)
* **Database & Automation:** PostgreSQL 15, pg_cron, PL/pgSQL (Stored Procedures), psycopg2
* **DevOps & CI/CD:** Docker, Docker Compose, GitHub Actions, Pytest

---
---

## 📖 Proje Hakkında (Türkçe)
Geleneksel web kazıma (scraping) botları oldukça kırılgandır; web sitesinin arayüzü (HTML/CSS) değiştiği an çökerler. Bu proje, bu sorunu çözmek amacıyla **"Kendi Kendini İyileştirebilen" (Self-Healing) bir Web Scraper Mimarisi** sunmaktadır.

Arayüz güncellemelerinde çökmek yerine, bu sistem **Pydantic** kütüphanesini katı bir güvenlik kapısı olarak kullanır. Eğer CSS seçiciler patlar ve yanlış bir veri çekerse (örn: fiyat yerine "Stokta Yok" yazısı), Pydantic bunu yakalar, veritabanının çökmesini engeller ve **LLM Fallback (Ollama)** mekanizmasını tetikler. Yapay zeka, sayfanın ham HTML'ini bir insan gibi okur, doğru veriyi bulur ve süreci kusursuzca devam ettirir.

Ayrıca proje, Docker üzerinde koşan bir PostgreSQL veritabanı içerir. Veritabanı içine yazılmış Stored Procedure'ler (Saklı Yordamlar) ve `pg_cron` eklentisi sayesinde, sistem her gece 00:00'da otomatik olarak çalışır ve fiyatı %20'den fazla düşen ürünleri tespit edip indirim tablosuna kaydeder.

### 🚀 Temel Özellikler
* **Kendi Kendini İyileştiren Mimari:** Standart seçiciler kırıldığında yerel yapay zeka (Ollama) modellerini kurtarıcı (fallback) olarak kullanır.
* **Katı Veri Doğrulama:** Veritabanına hatalı veri gitmesini önlemek için Pydantic ile "Gatekeeper" mantığı kurulmuştur.
* **Otomatize Veritabanı:** `pg_cron` kullanılarak dışarıdan hiçbir tetiklemeye ihtiyaç duymadan kendi indirim analizini yapan akıllı PostgreSQL altyapısı.
* **CI/CD Entegrasyonu:** Her kod gönderiminde (push), yazılan testleri (pytest) otomatik çalıştıran GitHub Actions boru hattı.

### ⚙️ Kurulum ve Çalıştırma (Installation)

**1. Veritabanını Ayağa Kaldırın (Docker)**
```bash
docker-compose up -d --build
```

**2. Sanal Ortamı Kurun ve Aktifleştirin**
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac için
venv\Scripts\activate     # Windows için
```

**3. Bağımlılıkları Yükleyin**
```bash
pip install -r requirements.txt
```

**4. Scraper'ı Çalıştırın**
```bash
python scraper.py
```

**5. Testleri Çalıştırın**
```bash
pytest -v
```