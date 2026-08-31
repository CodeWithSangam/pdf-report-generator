from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
import sqlite3
import uuid
import asyncio
from render import render_pdf
from get_report_data import get_report_data
import os

app = FastAPI()

os.makedirs("reports", exist_ok=True)

def get_db():
    conn = sqlite3.connect("report.db")
    conn.row_factory = sqlite3.Row
    return conn

# Reports table banao
conn = sqlite3.connect("report.db")
conn.execute("""
    CREATE TABLE IF NOT EXISTS report_records (
        id TEXT PRIMARY KEY,
        path TEXT,
        created_at TEXT DEFAULT (datetime('now'))
    )
""")
conn.commit()
conn.close()

@app.get("/health")
def health():
    return {"status": "ok"}

from datetime import date

@app.post("/reports")
async def create_report():
    today = date.today().isoformat()  # "2026-08-31"

    # Check karo — aaj ka report already exist karta hai?
    conn = get_db()
    existing = conn.execute(
        "SELECT * FROM report_records WHERE DATE(created_at) = ?",
        (today,)
    ).fetchone()
    conn.close()

    if existing:
        # Same id return karo, 200 status
        return {"id": existing["id"], "file": f"/reports/{existing['id']}/file"}

    # Naya report banao
    report_id = str(uuid.uuid4())
    path = f"reports/{report_id}.pdf"

    await render_pdf(output_path=path)

    conn = get_db()
    conn.execute(
        "INSERT INTO report_records (id, path) VALUES (?, ?)",
        (report_id, path)
    )
    conn.commit()
    conn.close()

    from fastapi.responses import JSONResponse
    return JSONResponse(
        status_code=201,
        content={"id": report_id, "file": f"/reports/{report_id}/file"}
    )
@app.get("/reports/{report_id}")
def get_report(report_id: str):
    conn = get_db()
    row = conn.execute(
        "SELECT * FROM report_records WHERE id = ?",
        (report_id,)
    ).fetchone()
    conn.close()

    if not row:
        raise HTTPException(status_code=404, detail="Report not found")

    return {
        "id": row["id"],
        "path": row["path"],
        "created_at": row["created_at"],
        "file": f"/reports/{row['id']}/file"
    }

@app.get("/reports/{report_id}/file")
def download_report(report_id: str):
    conn = get_db()
    row = conn.execute(
        "SELECT * FROM report_records WHERE id = ?",
        (report_id,)
    ).fetchone()
    conn.close()

    if not row:
        raise HTTPException(status_code=404, detail="Report not found")

    if not os.path.exists(row["path"]):
        raise HTTPException(status_code=404, detail="File not found on disk")

    return FileResponse(
        row["path"],
        media_type="application/pdf",
        filename=f"report-{report_id}.pdf"
    )
