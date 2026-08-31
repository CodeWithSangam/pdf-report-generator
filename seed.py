import sqlite3
import json

BOOKS_JSON = "/home/sangam-gupta/Desktop/The-polite-Scrapper/scraper/src/output/books.json"

# Database connect karo
conn = sqlite3.connect("report.db")
cursor = conn.cursor()

# Table banao
cursor.execute("""
    CREATE TABLE IF NOT EXISTS books (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        price REAL,
        rating INTEGER,
        url TEXT
    )
""")

# Rating text to number convert karo
rating_map = {
    "One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5
}

# Seed safe banao - pehle sab delete karo
cursor.execute("DELETE FROM books")

# books.json load karo
with open(BOOKS_JSON) as f:
    books = json.load(f)

# Insert karo
for book in books:
    cursor.execute(
        "INSERT INTO books (title, price, rating, url) VALUES (?, ?, ?, ?)",
        (
            book["title"],
            book["price_gbp"],
            rating_map.get(book["rating_text"], 0),
            book["product_url"]
        )
    )
# Duplicates remove karo - same title wali books ek hi baar insert hongi
seen_titles = set()
for book in books:
    if book["title"] not in seen_titles:
        seen_titles.add(book["title"])
        cursor.execute(
            "INSERT INTO books (title, price, rating, url) VALUES (?, ?, ?, ?)",
            (
                book["title"],
                book["price_gbp"],
                rating_map.get(book["rating_text"], 0),
                book["product_url"]
            )
        )
conn.commit()

# Verify karo
cursor.execute("SELECT COUNT(*) FROM books")
count = cursor.fetchone()[0]
print(f"Books inserted: {count}")

conn.close()
