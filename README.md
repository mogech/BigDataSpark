# Отчёт по лабораторной работе №2 — `BigDataSpark`


## 1. Загрузка CSV в PostgreSQL

```powershell
docker compose up -d --wait postgres clickhouse
```

При первом запуске PostgreSQL загрузит 10 000 строк из CSV в `mock_data`.

## 2. Построение схемы «звезда»

```powershell
docker compose run --rm --build spark star
```

В выводе должно быть `star.fact_sales: 10000`.

## 3. Создание витрин в ClickHouse

```powershell
docker compose run --rm spark reports
```

Spark создаст шесть таблиц в ClickHouse.

## 4. Проверка витрин

```powershell
Get-Content -Raw -Encoding UTF8 check_clickhouse.sql | docker compose exec -T clickhouse clickhouse-client -u lab --password lab -d lab2 --multiquery
```

В годовой строке `sales_by_time` должно быть 10 000 заказов.

Остановка с сохранением данных — `docker compose down`.
