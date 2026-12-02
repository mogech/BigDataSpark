SHOW TABLES;

SELECT * FROM sales_by_product WHERE top_rank IS NOT NULL ORDER BY top_rank;
SELECT product_category, revenue FROM sales_by_product
WHERE section = 'category' ORDER BY revenue DESC;

SELECT * FROM sales_by_customer WHERE top_rank IS NOT NULL ORDER BY top_rank;
SELECT customer_country, customer_count FROM sales_by_customer WHERE section = 'country'
ORDER BY customer_count DESC LIMIT 10;

SELECT * FROM sales_by_time ORDER BY period, year, month;

SELECT * FROM sales_by_store WHERE top_rank IS NOT NULL ORDER BY top_rank;
SELECT store_country, units_sold, revenue FROM sales_by_store
WHERE section = 'country' ORDER BY revenue DESC LIMIT 10;
SELECT store_country, store_city, units_sold, revenue FROM sales_by_store
WHERE section = 'city' ORDER BY revenue DESC LIMIT 10;

SELECT * FROM sales_by_supplier WHERE top_rank IS NOT NULL ORDER BY top_rank;
SELECT supplier_country, units_sold, revenue FROM sales_by_supplier WHERE section = 'country'
ORDER BY revenue DESC LIMIT 10;

SELECT source_file, sale_product_id, product_name, avg_rating FROM product_quality
WHERE highest_rating_rank = 1 ORDER BY source_file, sale_product_id LIMIT 10;
SELECT source_file, sale_product_id, product_name, avg_rating FROM product_quality
WHERE lowest_rating_rank = 1 ORDER BY source_file, sale_product_id LIMIT 10;
SELECT source_file, sale_product_id, product_name, review_count FROM product_quality
WHERE most_reviews_rank = 1 ORDER BY source_file, sale_product_id LIMIT 10;
SELECT rating_sales_correlation FROM product_quality WHERE section = 'correlation';
