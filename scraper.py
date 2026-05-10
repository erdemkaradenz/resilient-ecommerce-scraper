import requests
from bs4 import BeautifulSoup
from pydantic import BaseModel, ValidationError, field_validator
from typing import Any
import json
import ollama
from db_manager import save_to_database

# 1. Pydantic Modelimiz (2. Adımdan)
class ProductSchema(BaseModel):
    product_name: str
    price: float

    @field_validator('price', mode='before')
    @classmethod
    def check_price_validity(cls, value: Any) -> Any:
        if value is None:
            raise ValueError("Fiyat alanı null olamaz!")
        if isinstance(value, str):
            value = value.replace('£', '').replace('$', '').replace('Â', '').strip() # Para birimi simgelerini temizle
            if value == "":
                raise ValueError("Fiyat alanı boş olamaz!")
            try:
                return float(value)
            except ValueError:
                raise ValueError(f"Fiyat sayısal değil. Gelen veri: '{value}'")
        return value

# 2. LLM'e Göndermeden Önce HTML'i Temizleme
def clean_html_for_llm(html_content):
    soup = BeautifulSoup(html_content, 'html.parser')
    
    for tag in soup(['script', 'style', 'footer', 'nav', 'header', 'meta', 'link']):
        tag.decompose()
        
    # Sadece body içindeki metni ve en temel yapıyı al
    text_content = soup.get_text(separator=' ', strip=True)
    
    # Çok uzunsa sadece ilk 2000 karakteri al (Ollama'yı yormamak için)
    return text_content[:2000]

# 3. LLM Fallback (Kurtarıcı Yapay Zeka Fonksiyonu)
def extract_with_llm(html_content):
    print("🤖 LLM Devrede: Karmaşık HTML çözümleniyor...")
    cleaned_text = clean_html_for_llm(html_content)
    
    prompt = f"""
    Sen bir veri çıkarma uzmanısın. Aşağıdaki web sayfası metninden ürünün adını ve fiyatını bul.
    SADECE VE SADECE aşağıdaki formatta geçerli bir JSON döndür. Başka hiçbir açıklama, selamlama veya markdown işareti (```json) kullanma.

    Format: {{"product_name": "ürün tam adı", "price": 10.5}}

    Web Sayfası Metni:
    {cleaned_text}
    """

    try:
        # Ollama ile Llama3 (veya mistral) modelini çağırıyoruz
        response = ollama.chat(model='llama3', messages=[
            {
                'role': 'user',
                'content': prompt,
            },
        ])
        
        # LLM'den gelen metni JSON'a çevir
        llm_result = response['message']['content'].strip()
        parsed_data = json.loads(llm_result)
        return parsed_data
        
    except Exception as e:
        print(f"❌ LLM Çıkarma Hatası: {e}")
        return None

# 4. Ana Scraper Fonksiyonu
def scrape_product(url):
    print(f"🌍 Hedef URL'ye gidiliyor: {url}")
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status() # 404, 500 gibi HTTP hatalarını yakalar
        html_content = response.text
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # -----------------------------------------------------
        # SENARYO TESTİ İÇİN BURAYI DEĞİŞTİRECEĞİZ
        # Normal CSS Selector'lar (Site arayüzünün bozulmadığı durum)
        # -----------------------------------------------------
        
        # DOĞRU SELECTOR (Bunu kullanırsan sistem Pydantic'ten başarıyla geçer)
        title_element = soup.find('div', class_='col-sm-6 product_main').find('h1')
        price_element = soup.find('p', class_='price_color')
        
        # HATALI SELECTOR (Site değişmiş gibi simüle etmek için yukarıdaki 2 satırı yoruma al, alttakileri aç)
        #title_element = soup.find('h1', class_='wrong-class') 
        #price_element = soup.find('div', class_='wrong-price')
        
        raw_title = title_element.text if title_element else "Bulunamadı"
        raw_price = price_element.text if price_element else "Fiyat Yok"
        
        scraped_data = {
            "product_name": raw_title,
            "price": raw_price
        }
        
        print(f"🔍 Scraper Çıktısı: {scraped_data}")
        
        # Pydantic ile Doğrulama (Gatekeeper)
        valid_product = ProductSchema(**scraped_data)
        print("✅ Pydantic Onayı: Veri kusursuz! Veritabanına yazılmaya hazır.")
        return valid_product.model_dump()
        
    except ValidationError as e:
        print("\n🚨 DİKKAT: Site yapısı değişmiş veya seçiciler kırılmış!")
        print(f"Pydantic Hatası: {e.errors()[0]['msg']}")
        
        # YAPAY ZEKA KURTARICI DEVREYE GİRİYOR
        llm_data = extract_with_llm(html_content)
        
        if llm_data:
            try:
                # LLM'in uydurmadığından emin olmak için onu da Pydantic'ten geçiriyoruz! (Double Check)
                valid_llm_product = ProductSchema(**llm_data)
                print("🏆 BAŞARI: LLM kırılan siteyi kurtardı ve veriyi doğru çekti!")
                return valid_llm_product.model_dump()
            except ValidationError as llm_err:
                print("❌ LLM de hatalı veri döndürdü.")
        return None

# --- ÇALIŞTIRMA ---
if __name__ == "__main__":
    test_url = "https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html"
    final_data = scrape_product(test_url)
    if final_data:
        save_to_database(product_data=final_data, url=test_url)
    else:
        print("Veri çekilemediği için veritabanına kayıt yapılmadı.")