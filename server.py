import os
import json
import hashlib
import hmac
import aiosqlite
from urllib.parse import parse_qsl
from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse
from aiogram import Bot

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))
DB_PATH = "requests.db"

app = FastAPI()
bot = Bot(BOT_TOKEN)

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                username TEXT,
                name TEXT,
                text TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        try:
            await db.execute("ALTER TABLE requests ADD COLUMN name TEXT")
        except Exception:
            pass
        await db.commit()

def verify_init_data(init_data: str):
    try:
        pairs = dict(parse_qsl(init_data))
        received_hash = pairs.pop("hash", None)
        if not received_hash:
            return None
        data_check_string = "\n".join(f"{k}={v}" for k, v in sorted(pairs.items()))
        secret_key = hmac.new(b"WebAppData", BOT_TOKEN.encode(), hashlib.sha256).digest()
        calculated = hmac.new(secret_key, data_check_string.encode(), hashlib.sha256).hexdigest()
        if calculated != received_hash:
            return None
        return json.loads(pairs["user"])
    except Exception:
        return None

@app.on_event("startup")
async def startup():
    await init_db()

@app.get("/")
async def index():
    return FileResponse("index.html")

@app.post("/api/submit")
async def api_submit(request: Request):
    body = await request.json()
    user = verify_init_data(body.get("initData", ""))
    if not user:
        return JSONResponse({"error": "invalid"}, status_code=401)

    text = (body.get("text") or "").strip()
    name = (body.get("name") or "").strip() or "Не указано"
    if not text:
        return JSONResponse({"ok": False, "reason": "Пустое поле"}, status_code=400)

    uid = user["id"]
    username = user.get("username") or user.get("first_name") or "Игрок"

    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            "INSERT INTO requests (user_id, username, name, text) VALUES (?,?,?,?)",
            (uid, username, name, text)
        )
        await db.commit()
        req_id = cur.lastrowid

    try:
        await bot.send_message(
            ADMIN_ID,
            f"💀 <b>Новая заявка #{req_id}</b>\n\n"
            f"От: @{username} ({uid})\n"
            f"👤 Имя: <b>{name}</b>\n"
            f"Текст: <code>{text}</code>",
            parse_mode="HTML"
        )
    except Exception as e:
        print("Ошибка отправки админу:", e)

    return {"ok": True, "id": req_id}
