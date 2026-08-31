import sqlite3
import json

def get_report_data():
    conn = sqlite3.connect("report.db")
    cursor = conn.cursor()

    # 1. Total books
    cursor.execute("SELECT COUNT(*) FROM books")
    total_books = cursor.fetchone()[0]

    # 2. Average price
    cursor.execute("SELECT ROUND(AVG(price), 2) FROM books")
    avg_price = cursor.fetchone()[0]

    # 3. Top 5 most expensive books
    cursor.execute("""
        SELECT title, price 
        FROM books 
        ORDER BY price DESC 
        LIMIT 5
    """)
    top_5_expensive = [
        {"title": row[0], "price": row[1]} 
        for row in cursor.fetchall()
    ]

    # 4. Books per star rating
    cursor.execute("""
        SELECT rating, COUNT(*) as count
        FROM books
        GROUP BY rating
        ORDER BY rating DESC
    """)
    books_per_rating = [
        {"rating": row[0], "count": row[1]}
        for row in cursor.fetchall()
    ]

    conn.close()

    return {
        "total_books": total_books,
        "avg_price": avg_price,
        "top_5_expensive": top_5_expensive,
        "books_per_rating": books_per_rating
    }

if __name__ == "__main__":
    data = get_report_data()
    print(json.dumps(data, indent=2))
