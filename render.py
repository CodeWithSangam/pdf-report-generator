import asyncio
from playwright.async_api import async_playwright
from get_report_data import get_report_data
from datetime import date
import os

os.makedirs("reports", exist_ok=True)

def build_html(data):
    today = date.today().strftime("%B %d, %Y")
    
    # All books fetch karo
    import sqlite3
    conn = sqlite3.connect("report.db")
    cursor = conn.cursor()
    cursor.execute("SELECT title, price, rating FROM books ORDER BY price DESC")
    all_books = cursor.fetchall()
    conn.close()
    
    top_5_rows = ""
    for book in data["top_5_expensive"]:
        top_5_rows += f"<tr><td>{book['title']}</td><td>£{book['price']}</td></tr>"
    
    rating_rows = ""
    for r in data["books_per_rating"]:
        rating_rows += f"<tr><td>{'⭐' * r['rating']}</td><td>{r['count']} books</td></tr>"

    all_books_rows = ""
    for book in all_books:
        stars = '⭐' * book[2]
        all_books_rows += f"<tr><td>{book[0]}</td><td>£{book[1]}</td><td>{stars}</td></tr>"

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <style>
            body {{ font-family: Arial, sans-serif; padding: 40px; color: #333; }}
            h1 {{ color: #2c3e50; border-bottom: 2px solid #2c3e50; padding-bottom: 10px; }}
            h2 {{ color: #34495e; margin-top: 30px; }}
            .stats {{ display: flex; gap: 40px; margin: 20px 0; }}
            .stat-box {{ background: #f0f4f8; padding: 20px; border-radius: 8px; text-align: center; }}
            .stat-box h3 {{ margin: 0; font-size: 2em; color: #2c3e50; }}
            .stat-box p {{ margin: 5px 0 0; color: #666; }}
            table {{ width: 100%; border-collapse: collapse; margin-top: 15px; }}
            th {{ background: #2c3e50; color: white; padding: 10px; text-align: left; }}
            td {{ padding: 10px; border-bottom: 1px solid #ddd; }}
            tr {{ break-inside: avoid; }}
            thead {{ display: table-header-group; }}
        </style>
    </head>
    <body>
        <h1>📚 Bookstore Report — {today}</h1>
        
        <div class="stats">
            <div class="stat-box">
                <h3>{data['total_books']}</h3>
                <p>Total Books</p>
            </div>
            <div class="stat-box">
                <h3>£{data['avg_price']}</h3>
                <p>Average Price</p>
            </div>
        </div>

        <h2>Top 5 Most Expensive Books</h2>
        <table>
            <thead><tr><th>Title</th><th>Price</th></tr></thead>
            <tbody>{top_5_rows}</tbody>
        </table>

        <h2>Books by Star Rating</h2>
        <table>
            <thead><tr><th>Rating</th><th>Count</th></tr></thead>
            <tbody>{rating_rows}</tbody>
        </table>

        <h2>All 60 Books</h2>
        <table>
            <thead><tr><th>Title</th><th>Price</th><th>Rating</th></tr></thead>
            <tbody>{all_books_rows}</tbody>
        </table>
    </body>
    </html>
    """

async def render_pdf(output_path="reports/test.pdf"):
    data = get_report_data()
    html = build_html(data)
    
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()
        await page.set_content(html, wait_until="networkidle")
        await page.pdf(path=output_path, format="A4", print_background=True)
        await browser.close()
    
    print(f"PDF saved: {output_path}")

if __name__ == "__main__":
    asyncio.run(render_pdf())
