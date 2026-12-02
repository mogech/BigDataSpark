# Все запросы выполняются в Spark SQL. Каждый запрос даёт одну таблицу ClickHouse.
PRODUCT_STATS = """
    SELECT p.source_file, p.sale_product_id, p.product_name, p.product_category,
           p.product_rating AS avg_rating, p.product_reviews AS review_count,
           sum(f.sale_quantity) AS units_sold
    FROM fact_sales f
    JOIN dim_product p USING (source_file, sale_product_id)
    GROUP BY p.source_file, p.sale_product_id, p.product_name, p.product_category,
             p.product_rating, p.product_reviews
"""

REPORTS = {
    "sales_by_product": f"""
        WITH products AS (
            {PRODUCT_STATS}
        ), ranked AS (
            SELECT *, row_number() OVER (
                ORDER BY units_sold DESC, source_file, sale_product_id
            ) AS position
            FROM products
        )
        SELECT 'product' AS section, source_file, sale_product_id, product_name, product_category,
               CASE WHEN position <= 10 THEN position END AS top_rank,
               units_sold, avg_rating, review_count, NULL AS revenue
        FROM ranked
        UNION ALL
        SELECT 'category', NULL, NULL, NULL, p.product_category, NULL, NULL, NULL, NULL,
               sum(f.sale_total_price)
        FROM fact_sales f
        JOIN dim_product p USING (source_file, sale_product_id)
        GROUP BY p.product_category
    """,
    "sales_by_customer": """
        WITH customers AS (
            SELECT c.customer_email, c.customer_first_name, c.customer_last_name,
                   c.customer_country, sum(f.sale_total_price) AS revenue,
                   round(avg(f.sale_total_price), 2) AS avg_check
            FROM fact_sales f JOIN dim_customer c USING (customer_email)
            GROUP BY c.customer_email, c.customer_first_name, c.customer_last_name, c.customer_country
        ), ranked AS (
            SELECT *, row_number() OVER (ORDER BY revenue DESC, customer_email) AS position
            FROM customers
        )
        SELECT 'customer' AS section, customer_email, customer_first_name, customer_last_name,
               customer_country, CASE WHEN position <= 10 THEN position END AS top_rank,
               revenue, avg_check, NULL AS customer_count
        FROM ranked
        UNION ALL
        SELECT 'country', NULL, NULL, NULL, customer_country, NULL, NULL, NULL, count(*)
        FROM dim_customer
        GROUP BY customer_country
    """,
    "sales_by_time": """
        WITH periods AS (
            SELECT 'month' AS period, d.year, d.month, count(*) AS order_count,
                   sum(f.sale_quantity) AS units_sold, sum(f.sale_total_price) AS revenue,
                   round(avg(cast(f.sale_quantity AS decimal(12, 2))), 2) AS avg_order_units,
                   round(avg(f.sale_total_price), 2) AS avg_check
            FROM fact_sales f JOIN dim_date d USING (sale_date)
            GROUP BY d.year, d.month
            UNION ALL
            SELECT 'year', d.year, NULL, count(*), sum(f.sale_quantity),
                   sum(f.sale_total_price), NULL, NULL
            FROM fact_sales f JOIN dim_date d USING (sale_date)
            GROUP BY d.year
        ), compared AS (
            SELECT *, lag(revenue) OVER (PARTITION BY period ORDER BY year, month) AS previous_revenue
            FROM periods
        )
        SELECT *, revenue - previous_revenue AS revenue_change
        FROM compared
    """,
    "sales_by_store": """
        WITH stores AS (
            SELECT s.store_email, s.store_name, s.store_city, s.store_country,
                   sum(f.sale_total_price) AS revenue, sum(f.sale_quantity) AS units_sold,
                   count(*) AS order_count, round(avg(f.sale_total_price), 2) AS avg_check
            FROM fact_sales f JOIN dim_store s USING (store_email)
            GROUP BY s.store_email, s.store_name, s.store_city, s.store_country
        ), ranked AS (
            SELECT *, row_number() OVER (ORDER BY revenue DESC, store_email) AS position
            FROM stores
        )
        SELECT 'store' AS section, store_email, store_name, store_city, store_country,
               CASE WHEN position <= 5 THEN position END AS top_rank,
               revenue, units_sold, order_count, avg_check
        FROM ranked
        UNION ALL
        SELECT CASE WHEN grouping(store_city) = 1 THEN 'country' ELSE 'city' END,
               NULL, NULL, store_city, store_country, NULL,
               sum(revenue), sum(units_sold), sum(order_count), NULL
        FROM stores
        GROUP BY GROUPING SETS ((store_country), (store_country, store_city))
    """,
    "sales_by_supplier": """
        WITH suppliers AS (
            SELECT s.supplier_email, s.supplier_name, s.supplier_country,
                   sum(f.sale_total_price) AS revenue, sum(f.sale_quantity) AS units_sold,
                   count(*) AS order_count
            FROM fact_sales f JOIN dim_supplier s USING (supplier_email)
            GROUP BY s.supplier_email, s.supplier_name, s.supplier_country
        ), products AS (
            SELECT DISTINCT f.supplier_email, p.source_file, p.sale_product_id, p.product_price
            FROM fact_sales f JOIN dim_product p USING (source_file, sale_product_id)
        ), prices AS (
            SELECT supplier_email, round(avg(product_price), 2) AS avg_product_price
            FROM products
            GROUP BY supplier_email
        ), ranked AS (
            SELECT *, row_number() OVER (ORDER BY revenue DESC, supplier_email) AS position
            FROM suppliers
        )
        SELECT 'supplier' AS section, supplier_email, supplier_name, supplier_country,
               CASE WHEN position <= 5 THEN position END AS top_rank,
               revenue, units_sold, order_count, avg_product_price
        FROM ranked JOIN prices USING (supplier_email)
        UNION ALL
        SELECT 'country', NULL, NULL, supplier_country, NULL,
               sum(revenue), sum(units_sold), sum(order_count), NULL
        FROM suppliers
        GROUP BY supplier_country
    """,
    "product_quality": f"""
        WITH products AS (
            {PRODUCT_STATS}
        )
        SELECT 'product' AS section, source_file, sale_product_id, product_name, avg_rating,
               review_count, units_sold,
               dense_rank() OVER (ORDER BY avg_rating DESC) AS highest_rating_rank,
               dense_rank() OVER (ORDER BY avg_rating ASC) AS lowest_rating_rank,
               dense_rank() OVER (ORDER BY review_count DESC) AS most_reviews_rank,
               NULL AS rating_sales_correlation
        FROM products
        UNION ALL
        SELECT 'correlation', NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL,
               corr(avg_rating, units_sold)
        FROM products
    """,
}
