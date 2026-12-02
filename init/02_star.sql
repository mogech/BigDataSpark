CREATE SCHEMA star;
CREATE SCHEMA staging;

CREATE TABLE star.dim_customer (
    customer_email text PRIMARY KEY,
    customer_first_name text,
    customer_last_name text,
    customer_age integer,
    customer_country text,
    customer_postal_code text,
    customer_pet_type text,
    customer_pet_name text,
    customer_pet_breed text
);

CREATE TABLE star.dim_seller (
    seller_email text PRIMARY KEY,
    seller_first_name text,
    seller_last_name text,
    seller_country text,
    seller_postal_code text
);

CREATE TABLE star.dim_product (
    source_file text,
    sale_product_id integer,
    product_name text,
    product_category text,
    product_price numeric(12, 2),
    product_quantity integer,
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
    PRIMARY KEY (source_file, sale_product_id)
);

CREATE TABLE star.dim_store (
    store_email text PRIMARY KEY,
    store_name text,
    store_location text,
    store_city text,
    store_state text,
    store_country text,
    store_phone text
);

CREATE TABLE star.dim_supplier (
    supplier_email text PRIMARY KEY,
    supplier_name text,
    supplier_contact text,
    supplier_phone text,
    supplier_address text,
    supplier_city text,
    supplier_country text
);

CREATE TABLE star.dim_date (
    sale_date date PRIMARY KEY,
    year integer NOT NULL,
    month integer NOT NULL
);

CREATE TABLE star.fact_sales (
    source_file text,
    id integer,
    sale_date date NOT NULL REFERENCES star.dim_date,
    customer_email text NOT NULL REFERENCES star.dim_customer,
    seller_email text NOT NULL REFERENCES star.dim_seller,
    sale_product_id integer NOT NULL,
    store_email text NOT NULL REFERENCES star.dim_store,
    supplier_email text NOT NULL REFERENCES star.dim_supplier,
    sale_quantity integer NOT NULL,
    sale_total_price numeric(12, 2) NOT NULL,
    PRIMARY KEY (source_file, id),
    FOREIGN KEY (source_file, sale_product_id) REFERENCES star.dim_product
);
