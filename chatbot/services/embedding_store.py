import faiss
import numpy as np
import sqlite3
import uuid
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")
DB_PATH = "chatbot.db"


def safe_int(x):
    try:
        return int(x)
    except:
        return 0


def safe_float(x):
    try:
        return float(x)
    except:
        return 0.0


def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS bots (
            bot_id TEXT PRIMARY KEY,
            total_messages INTEGER DEFAULT 0,
            total_latency REAL DEFAULT 0,
            unanswered INTEGER DEFAULT 0
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS chunks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            bot_id TEXT,
            chunk_text TEXT,
            embedding BLOB
        )
    """)

    conn.commit()
    conn.close()


class BotStore:
    def __init__(self, bot_id):
        self.bot_id = bot_id
        self.index = faiss.IndexFlatL2(384)
        self.text_chunks = []
        self.total_messages = 0
        self.total_latency = 0
        self.unanswered = 0

    def add_chunks(self, chunks):
        embeddings = model.encode(chunks)

        self.index.add(np.array(embeddings))
        self.text_chunks.extend(chunks)

        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()

        for chunk, emb in zip(chunks, embeddings):
            c.execute(
                "INSERT INTO chunks (bot_id, chunk_text, embedding) VALUES (?, ?, ?)",
                (self.bot_id, chunk, emb.astype(np.float32).tobytes())
            )

        conn.commit()
        conn.close()

    def search(self, query, k=3):
        if not self.text_chunks:
            return []

        q_emb = model.encode([query])
        _, idx = self.index.search(np.array(q_emb), k)

        results = []
        for i in idx[0]:
            if i < len(self.text_chunks):
                results.append(self.text_chunks[i])

        return results


def create_bot():
    bot_id = str(uuid.uuid4())

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT INTO bots (bot_id) VALUES (?)", (bot_id,))
    conn.commit()
    conn.close()

    return bot_id


def get_bot(bot_id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute("SELECT * FROM bots WHERE bot_id = ?", (bot_id,))
    row = c.fetchone()

    if not row:
        conn.close()
        return None

    bot = BotStore(bot_id)

    bot.total_messages = safe_int(row[1])
    bot.total_latency = safe_float(row[2])
    bot.unanswered = safe_int(row[3])

    c.execute("SELECT chunk_text, embedding FROM chunks WHERE bot_id = ?", (bot_id,))
    data = c.fetchall()

    embeddings = []

    for text, emb in data:
        bot.text_chunks.append(text)
        embeddings.append(np.frombuffer(emb, dtype=np.float32))

    if embeddings:
        bot.index.add(np.array(embeddings))

    conn.close()
    return bot


def save_bot_stats(bot_id, total_messages, total_latency, unanswered):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute("""
        UPDATE bots
        SET total_messages = ?, total_latency = ?, unanswered = ?
        WHERE bot_id = ?
    """, (int(total_messages), float(total_latency), int(unanswered), bot_id))

    conn.commit()
    conn.close()


init_db()