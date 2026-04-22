import os, psycopg2
from dotenv import load_dotenv

load_dotenv()
conn = psycopg2.connect(os.getenv('DATABASE_URL'))
cur = conn.cursor()
try:
    cur.execute('ALTER TABLE "order" ADD COLUMN name VARCHAR(100);')
    cur.execute('ALTER TABLE "order" ADD COLUMN address TEXT;')
    cur.execute('ALTER TABLE "order" ADD COLUMN city VARCHAR(100);')
    cur.execute('ALTER TABLE "order" ADD COLUMN postal_code VARCHAR(20);')
    conn.commit()
    print('Success')
except Exception as e:
    print('Error:', e)
