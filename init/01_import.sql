BEGIN;
SET LOCAL datestyle = 'ISO, MDY';

CREATE TEMP TABLE csv_input (
    id integer,
    customer_first_name text,
    customer_last_name text,
    customer_age integer,
    customer_email text,
    customer_country text,
    customer_postal_code text,
    customer_pet_type text,
    customer_pet_name text,
    customer_pet_breed text,
    seller_first_name text,
    seller_last_name text,
    seller_email text,
    seller_country text,
    seller_postal_code text,
    product_name text,
    product_category text,
    product_price numeric(12, 2),
    product_quantity integer,
    sale_date date,
    sale_customer_id integer,
    sale_seller_id integer,
    sale_product_id integer,
    sale_quantity integer,
    sale_total_price numeric(12, 2),
    store_name text,
    store_location text,
    store_city text,
    store_state text,
    store_country text,
    store_phone text,
    store_email text,
    pet_category text,
    product_weight numeric(8, 2),
    product_color text,
    product_size text,
    product_brand text,
    product_material text,
    product_description text,
    product_rating numeric(4, 2),
    product_reviews integer,
    product_release_date date,
    product_expiry_date date,
    supplier_name text,
    supplier_contact text,
    supplier_email text,
    supplier_phone text,
    supplier_address text,
    supplier_city text,
    supplier_country text
) ON COMMIT DROP;

CREATE TABLE mock_data (
    source_file text NOT NULL,
    LIKE csv_input,
    PRIMARY KEY (source_file, id)
);

-- Загружаем файлы по одному, чтобы сохранить имя файла рядом с каждой строкой.
DO $$
DECLARE
    filename text;
BEGIN
    FOR i IN 0..9 LOOP
        filename := CASE WHEN i = 0 THEN 'MOCK_DATA.csv'
                         ELSE format('MOCK_DATA (%s).csv', i) END;
        EXECUTE format('COPY csv_input FROM %L WITH (FORMAT csv, HEADER MATCH, ENCODING ''UTF8'')', '/csv/' || filename);
        INSERT INTO mock_data SELECT filename, csv_input.* FROM csv_input;
        TRUNCATE csv_input;
    END LOOP;
END $$;
COMMIT;
