import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

def save_to_database(product_data, url):
    """Çekilen verileri PostgreSQL'e Upsert (Insert or Update) mantığıyla yazar."""
    
    db_password = os.getenv("DB_PASSWORD")
    conn = None
    cur = None

    try:
        conn = psycopg2.connect(
            host="localhost",
            port="5433",
            dbname="ecommercedb",
            user="admin",
            password=db_password
        )
        cur = conn.cursor()


        upsert_query = """
            INSERT INTO products (product_url, product_name, current_price)
            VALUES (%s, %s, %s)
            ON CONFLICT (product_url) 
            DO UPDATE SET 
                product_name = EXCLUDED.product_name,
                current_price = EXCLUDED.current_price;
        """
        
        cur.execute(upsert_query, (
            url, 
            product_data['product_name'], 
            product_data['price']
        ))
        
        conn.commit()
        print(f"VERİTABANI BAŞARISI: '{product_data['product_name']}' başarıyla kaydedildi/güncellendi!")

    except psycopg2.Error as e:
        print(f"Veritabanı Hatası: {e}")
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()