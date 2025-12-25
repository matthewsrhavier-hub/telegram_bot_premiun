import sqlite3

conn = sqlite3.connect("bot.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS unlocks (
    telegram_id INTEGER,
    photo_id TEXT
)
""")
conn.commit()


def unlock_photo(user_id, photo_id):
    cursor.execute(
        "INSERT INTO unlocks (telegram_id, photo_id) VALUES (?, ?)",
        (user_id, photo_id)
    )
    conn.commit()


def has_unlocked(user_id, photo_id):
    cursor.execute(
        "SELECT 1 FROM unlocks WHERE telegram_id=? AND photo_id=?",
        (user_id, photo_id)
    )
    return cursor.fetchone() is not None