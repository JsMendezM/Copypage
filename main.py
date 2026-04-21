from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
import sqlite3
import os

app = FastAPI()

# Database setup
DB_FILE = "clipboard.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS clipboard (id INTEGER PRIMARY KEY, content TEXT)''')
    c.execute('''SELECT COUNT(*) FROM clipboard''')
    if c.fetchone()[0] == 0:
        c.execute('''INSERT INTO clipboard (id, content) VALUES (1, '')''')
    conn.commit()
    conn.close()

init_db()

# Use templates for frontend
templates = Jinja2Templates(directory="templates")

class TextContent(BaseModel):
    content: str

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    """Render the main UI."""
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/api/text")
async def get_text():
    """Fetch the synchronized text."""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''SELECT content FROM clipboard WHERE id=1''')
    row = c.fetchone()
    conn.close()
    return {"content": row[0] if row else ""}

@app.post("/api/text")
async def update_text(data: TextContent):
    """Update the synchronized text."""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''UPDATE clipboard SET content=? WHERE id=1''', (data.content,))
    conn.commit()
    conn.close()
    return {"status": "success"}

# Para entorno local: uvicorn main:app --reload
