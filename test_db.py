import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

conn_string = os.getenv('DATABASE_URL')
try:
    print("Connecting to database...")
    conn = psycopg2.connect(conn_string)
    print("Connection successful!")
    cur = conn.cursor()
    cur.execute("SELECT version();")
    print(cur.fetchone())
    cur.close()
    conn.close()
except Exception as e:
    print(f"Connection failed: {e}")
