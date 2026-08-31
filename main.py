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

@app.post("/reports", status_code=201)
async def create_report():
    report_id = str(uuid.uuid4())
    path = f"reports/{report_id}.pdf"

    # PDF generate karo
    await render_pdf(output_path=path)

    # DB mein save karo
    conn = get_db()
    conn.execute(
        "INSERT INTO report_records (id, path) VALUES (?, ?)",
        (report_id, path)
    )
    conn.commit()
    conn.close()

    return {"id": report_id, "file": f"/reports/{report_id}/file"}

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
