-- 1. Eklentiyi aktif et
CREATE EXTENSION IF NOT EXISTS pg_cron;

-- 2. Ürünler Tablosu
CREATE TABLE products (
    product_id SERIAL PRIMARY KEY,
    product_url VARCHAR(500) UNIQUE NOT NULL,
    product_name VARCHAR(255) NOT NULL,
    current_price NUMERIC(10, 2),
    previous_price NUMERIC(10, 2),
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 3. İndirimli Ürünler Tablosu
CREATE TABLE discounted_products (
    id SERIAL PRIMARY KEY,
    product_id INT REFERENCES products(product_id) ON DELETE CASCADE,
    product_name VARCHAR(255) NOT NULL,
    old_price NUMERIC(10, 2) NOT NULL,
    new_price NUMERIC(10, 2) NOT NULL,
    discount_percentage NUMERIC(5, 2) NOT NULL,
    detected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_products_prices ON products(current_price, previous_price);

-- 4. Stored Procedure (İş Mantığı)
CREATE OR REPLACE PROCEDURE process_daily_discounts()
LANGUAGE plpgsql
AS $$
BEGIN
    INSERT INTO discounted_products (product_id, product_name, old_price, new_price, discount_percentage)
    SELECT 
        product_id, product_name, previous_price, current_price,
        ROUND(((previous_price - current_price) / previous_price * 100.0), 2)
    FROM products
    WHERE previous_price IS NOT NULL AND current_price IS NOT NULL
        AND previous_price > 0 AND current_price < previous_price
        AND ((previous_price - current_price) / previous_price) >= 0.20;

    UPDATE products
    SET previous_price = current_price, last_updated = CURRENT_TIMESTAMP
    WHERE previous_price IS DISTINCT FROM current_price; 
END;
$$;

-- 5. pg_cron Zamanlamasını Ayarla (Her gece 00:00)
SELECT cron.schedule('daily_discount_job', '0 0 * * *', 'CALL process_daily_discounts()');