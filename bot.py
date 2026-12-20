import asyncio
import os
import sqlite3
from datetime import datetime, timedelta, timezone

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import Message

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))
DB_PATH = os.getenv("DB_PATH", "hrumka.sqlite3")

if not TOKEN:
    raise RuntimeError("Set BOT_TOKEN in your hosting environment.")

bot = Bot(TOKEN)
dp = Dispatcher()

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            stars INTEGER NOT NULL DEFAULT 0,
            premium_until TEXT
        )
    """)
    conn.commit()
    return conn

def ensure_user(user_id: int, username: str | None):
    with db() as conn:
        conn.execute(
            "INSERT OR IGNORE INTO users(user_id, username) VALUES(?, ?)",
            (user_id, username or "")
        )
        conn.execute(
            "UPDATE users SET username=? WHERE user_id=?",
            (username or "", user_id)
        )

def get_user(user_id: int):
    with db() as conn:
        return conn.execute(
            "SELECT stars, premium_until FROM users WHERE user_id=?",
            (user_id,)
        ).fetchone()

def is_admin(message: Message):
    return ADMIN_ID != 0 and message.from_user and message.from_user.id == ADMIN_ID

@dp.message(Command("start"))
async def start(message: Message):
    ensure_user(message.from_user.id, message.from_user.username)
    await message.answer(
        "💎 Добро пожаловать в Hrumka Premium!\n\n"
        "Здесь можно получать виртуальные награды.\n"
        "Это внутренняя система бота, не настоящая подписка Telegram Premium.\n\n"
        "/profile — мой профиль\n"
        "/premium — статус виртуальной Premium\n"
        "/stars — баланс звёзд"
    )

@dp.message(Command("profile"))
async def profile(message: Message):
    ensure_user(message.from_user.id, message.from_user.username)
    stars, until = get_user(message.from_user.id)
    status = "не активна"
    if until:
        expiry = datetime.fromisoformat(until)
        if expiry > datetime.now(timezone.utc):
            status = f"активна до {expiry.strftime('%d.%m.%Y %H:%M UTC')}"
    await message.answer(
        f"👤 Профиль: @{message.from_user.username or 'без username'}\n"
        f"⭐ Звёзды: {stars}\n"
        f"💎 Виртуальная Premium: {status}"
    )

@dp.message(Command("premium"))
async def premium(message: Message):
    ensure_user(message.from_user.id, message.from_user.username)
    _, until = get_user(message.from_user.id)
    if until and datetime.fromisoformat(until) > datetime.now(timezone.utc):
        await message.answer(f"💎 Виртуальная Premium активна до {until}.")
    else:
        await message.answer("💎 Виртуальная Premium пока не активна.")
    await message.answer("Это статус внутри Hrumka Premium, а не подписка Telegram.")

@dp.message(Command("stars"))
async def stars(message: Message):
    ensure_user(message.from_user.id, message.from_user.username)
    amount, _ = get_user(message.from_user.id)
    await message.answer(f"⭐ На твоём виртуальном балансе: {amount} звёзд.")

@dp.message(Command("grant"))
async def grant(message: Message):
    if not is_admin(message):
        return await message.answer("⛔ Эта команда доступна только администратору.")
    parts = (message.text or "").split()
    if len(parts) != 3 or not parts[1].isdigit() or not parts[2].isdigit():
        return await message.answer("Формат: /grant USER_ID КОЛИЧЕСТВО_ЗВЁЗД")
    user_id, amount = int(parts[1]), int(parts[2])
    if amount < 1 or amount > 100000:
        return await message.answer("Количество должно быть от 1 до 100000.")
    ensure_user(user_id, "")
    with db() as conn:
        conn.execute("UPDATE users SET stars=stars+? WHERE user_id=?", (amount, user_id))
    await message.answer(f"✅ Начислено {amount} виртуальных звёзд пользователю {user_id}.")

@dp.message(Command("grantpremium"))
async def grantpremium(message: Message):
    if not is_admin(message):
        return await message.answer("⛔ Эта команда доступна только администратору.")
    parts = (message.text or "").split()
    if len(parts) != 3 or not parts[1].isdigit() or not parts[2].isdigit():
        return await message.answer("Формат: /grantpremium USER_ID ДНЕЙ")
    user_id, days = int(parts[1]), int(parts[2])
    if days < 1 or days > 365:
        return await message.answer("Срок должен быть от 1 до 365 дней.")
    ensure_user(user_id, "")
    until = (datetime.now(timezone.utc) + timedelta(days=days)).isoformat()
    with db() as conn:
        conn.execute("UPDATE users SET premium_until=? WHERE user_id=?", (until, user_id))
    await message.answer(f"✅ Выдана виртуальная Premium на {days} дн. пользователю {user_id}.")

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
