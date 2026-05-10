import pytest
from pydantic import ValidationError
from scraper import ProductSchema # 3. Adımda yazdığımız şemayı içeri aktarıyoruz

# 1. TEST: Doğru verilerle sistemin çalışıp çalışmadığını test ediyoruz
def test_valid_product():
    valid_data = {
        "product_name": "Test Kitabı",
        "price": "£51.77" # £ işaretini kendi temizlemeli
    }
    
    product = ProductSchema(**valid_data)
    
    assert product.product_name == "Test Kitabı"
    assert product.price == 51.77 # Sayıya çevrilmiş olmalı

# 2. TEST: Hatalı verilerde sistemin ValidationError fırlatıp fırlatmadığını test ediyoruz
def test_invalid_product_price():
    invalid_data = {
        "product_name": "Hatalı Kitap",
        "price": "Stokta Yok" 
    }
    
    # pytest'e diyoruz ki: "Bu kodu çalıştırdığımda kesinlikle ValidationError fırlatmalı!"
    with pytest.raises(ValidationError):
        ProductSchema(**invalid_data)