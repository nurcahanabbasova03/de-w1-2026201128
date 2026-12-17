import duckdb
print(duckdb.sql("DESCRIBE SELECT * FROM 'sales_2026201128.csv'"))