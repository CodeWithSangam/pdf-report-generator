import sqlite3
import json

BOOKS_JSON = "/home/sangam-gupta/Desktop/The-polite-Scrapper/scraper/src/output/books.json"

conn = sqlite3.connect("report.db")
cursor = conn.cursor()

cursor.execute("""
    CREATE TABLE IF NOT EXISTS books (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT UNIQUE,
        price REAL,
        rating INTEGER,
        url TEXT
    )
""")

rating_map = {
    "One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5
}

cursor.execute("DELETE FROM books")

with open(BOOKS_JSON) as f:
    books = json.load(f)

inserted = 0
for book in books:
    try:
        cursor.execute(
            "INSERT INTO books (title, price, rating, url) VALUES (?, ?, ?, ?)",
            (
                book["title"],
                book["price_gbp"],
                rating_map.get(book["rating_text"], 0),
                book["product_url"]
            )
        )
        inserted += 1
    except sqlite3.IntegrityError:
        pass  # duplicate title — skip karo

conn.commit()

cursor.execute("SELECT COUNT(*) FROM books")
count = cursor.fetchone()[0]
print(f"Books inserted: {count}")

conn.close()
