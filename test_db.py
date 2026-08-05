import os
import psycopg2
from dotenv import load_dotenv

load_dotenv(override=True)

conn = psycopg2.connect(
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    dbname=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    sslmode="require"
)

cur = conn.cursor()

cur.execute("""
SELECT
    current_database(),
    current_user,
    current_schema();
""")

db, user, schema = cur.fetchone()

print("CONNECTED DATABASE:", db)
print("CONNECTED USER:", user)
print("CURRENT SCHEMA:", schema)

cur.execute("""
SELECT table_schema, table_name
FROM information_schema.tables
WHERE table_schema NOT IN ('pg_catalog', 'information_schema')
ORDER BY table_schema, table_name;
""")

rows = cur.fetchall()

print("\nPROJECT TABLES:")

if not rows:
    print(" - NO TABLES FOUND")
else:
    for schema_name, table_name in rows:
        print(f" - {schema_name}.{table_name}")

cur.close()
conn.close()