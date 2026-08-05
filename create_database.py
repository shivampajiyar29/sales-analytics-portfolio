import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

conn = psycopg2.connect(
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    dbname="defaultdb",
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    sslmode="require"
)

conn.autocommit = True
cur = conn.cursor()

cur.execute("""
    SELECT 1
    FROM pg_database
    WHERE datname = 'sales_analytics';
""")

if cur.fetchone():
    print("sales_analytics database already exists.")
else:
    cur.execute("CREATE DATABASE sales_analytics;")
    print("sales_analytics database created successfully.")

cur.close()
conn.close()