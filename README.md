# PDF Report Generator — FlyRank Internship A8

A FastAPI API that queries book data from SQLite, renders it into a real PDF report using Playwright, and serves it by link. Built as Assignment A8 of the FlyRank Backend AI Engineering internship track.

## Dataset
Option B — 111 unique books scraped from books.toscrape.com (A9 — The Polite Scraper).

## How to Run

### 1. Install dependencies
```bash
pip install fastapi uvicorn playwright
playwright install chromium
```

### 2. Seed the database
```bash
python seed.py
```

### 3. Start the API
```bash
uvicorn main:app --reload --port 8002
```

## Endpoints

| Method | Path | Description | Status |
|---|---|---|---|
| GET | `/health` | Health check | 200 |
| POST | `/reports` | Generate report, returns id + link | 201 (new) / 200 (existing) |
| GET | `/reports/{id}` | Get report record | 200 / 404 |
| GET | `/reports/{id}/file` | Download PDF | 200 / 404 |

## Aggregation SQL

```sql
-- Total books
SELECT COUNT(*) FROM books;

-- Average price
SELECT ROUND(AVG(price), 2) FROM books;

-- Top 5 most expensive
SELECT title, price FROM books ORDER BY price DESC LIMIT 5;

-- Books per star rating
SELECT rating, COUNT(*) as count FROM books GROUP BY rating ORDER BY rating DESC;
```

## POST → Download Proof

```bash
# Step 1 - Generate report (201)
curl -i -X POST http://localhost:8002/reports
# {"id":"1023eaee-...","file":"/reports/1023eaee-.../file"}

# Step 2 - Download PDF
curl -o my-report.pdf http://localhost:8002/reports/1023eaee-.../file
# 100 70879  100 70879 (PDF downloaded)

# Step 3 - Double click proof (same id, 200)
curl -i -X POST http://localhost:8002/reports
# {"id":"1023eaee-...","file":"/reports/1023eaee-.../file"}
```

## Stage 4 — When to move out of request?
Once reports take more than 2-3 seconds or multiple users generate simultaneously, the endpoint becomes a bottleneck — at that point, move generation into a background job (like Inngest from A7) so the endpoint answers instantly with 202 and the work happens separately.

## Stage 5 — Idempotency
The duplicate-request check protects against a user double-clicking "Generate Report" — without it, two PDF files would be created and stored unnecessarily. A real-world example: a billing system that sends invoices — a missing idempotency check could email the same invoice twice and charge a customer double.

## PDF Screenshot
Page 1 of generated report shows 111 books with aggregated stats, top 5 expensive books, and rating breakdown.