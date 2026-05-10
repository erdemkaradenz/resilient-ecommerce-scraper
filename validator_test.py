from pydantic import BaseModel, ValidationError, field_validator, StrictFloat
from typing import Any

# 1. Veri Modelimizi Tanımlıyoruz
class ProductSchema(BaseModel):
    product_name: str
    
    # price alanı için float kullanıyoruz. 
    # Not: Pydantic varsayılan olarak "15.5" gibi stringleri float'a çevirir. 
    # Ama "Stokta Yok", "", veya null (None) gelirse ValidationError fırlatır.
    price: float

    # Ekstra Güvenlik: Boş string veya anlamsız veriler için özel kural (Validator)
    @field_validator('price', mode='before')
    @classmethod
    def check_price_validity(cls, value: Any) -> Any:
        if value is None:
            raise ValueError("Fiyat alanı null (None) olamaz!")
        
        if isinstance(value, str):
            value = value.strip()
            if value == "":
                raise ValueError("Fiyat alanı boş bir metin olamaz!")
            
            # Scraper'dan "Stokta Yok" gibi yazılar gelirse diye kontrol
            try:
                float(value) # Sayıya çevrilebiliyor mu diye test ediyoruz
            except ValueError:
                raise ValueError(f"Fiyat sayısal bir değer olmalı. Gelen hatalı veri: '{value}'")
                
        return value

# ---------------------------------------------------------
# 2. TEST AŞAMASI: BAŞARILI VE BAŞARISIZ SENARYOLAR
# ---------------------------------------------------------

print("--- BAŞARILI SENARYO (DOĞRU VERİ) ---")
# Scraper her şeyi doğru çekti ve fiyatı sayı (float) olarak yolladı
scraped_good_data = {
    "product_name": "Logitech MX Master 3S Mouse",
    "price": 2450.50
}

try:
    # Veriyi modele verip doğruluyoruz
    valid_product = ProductSchema(**scraped_good_data)
    print("✅ Veri başarıyla doğrulandı!")
    print(f"Ürün: {valid_product.product_name} | Fiyat: {valid_product.price}")
    
except ValidationError as e:
    print("❌ Hata:", e)


print("\n--- BAŞARISIZ SENARYO (HATALI VERİ) ---")
# Sitenin tasarımı değişti ve scraper fiyat yerine yanlışlıkla bir HTML class'ı veya "Stokta Yok" çekti.
scraped_bad_data = {
    "product_name": "Logitech MX Master 3S Mouse",
    "price": "Stokta Yok" # Fiyat yerine metin geldi!
}

try:
    # Veriyi modele veriyoruz (Burada sistemin patlamasını ve bizim yakalamamızı bekliyoruz)
    invalid_product = ProductSchema(**scraped_bad_data)
    print("✅ Veri başarıyla doğrulandı!") # Burası asla çalışmayacak
except ValidationError as e:
    print("🚨 PYDANTIC HATASI YAKALANDI!")
    print(f"Hata Detayı:\n{e.errors()[0]['msg']}")
    
    print("\n[BİLGİ] Sistem çökmedi. Hata planlı bir şekilde yakalandı.")
    print("[BİLGİ] Şimdi 3. Adım olan 'LLM Fallback (Kurtarıcı)' devreye girecek ve Llama'ya ham HTML gönderilecek...")