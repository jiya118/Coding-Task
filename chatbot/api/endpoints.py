from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from typing import Optional
import time
import tempfile
import os

from schema.pydantic_schemas import UploadResponse, ChatRequest, ChatResponse, StatsResponse
from services.input_parser import parse_url, parse_text, parse_file
from services.chunker import chunk_text
from services.embedding_store import create_bot, get_bot, save_bot_stats
from services.chatbot import generate_answer

router = APIRouter()


def estimate_cost(tokens):
    return (tokens / 1_000_000) * 0.5


@router.post("/upload", response_model=UploadResponse)
def upload(
    text: Optional[str] = Form(None),
    url: Optional[str] = Form(None),
    file: UploadFile = File(None)
):
    content = None
    if file:
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp.write(file.file.read())
            path = tmp.name
        content = parse_file(path)
        os.remove(path)
    elif url:
        content = parse_url(url)
    elif text:
        content = parse_text(text)
    if not content:
        raise HTTPException(400, "No content provided")
    chunks = chunk_text(content)

    bot_id = create_bot()
    bot = get_bot(bot_id)
    bot.add_chunks(chunks)
    return UploadResponse(bot_id=bot_id, chunks_added=len(chunks))


@router.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    bot = get_bot(req.bot_id)
    if not bot:
        raise HTTPException(404, "Invalid bot_id")

    start = time.time()
    chunks = bot.search(req.user_message)
    answer = generate_answer(req.user_message, chunks, req.conversation_history)

    latency = (time.time() - start) * 1000
    bot.total_messages = int(bot.total_messages) + 1
    bot.total_latency = float(bot.total_latency) + latency
    if "could not find" in answer.lower():
        bot.unanswered = int(bot.unanswered) + 1
    save_bot_stats(bot.bot_id, bot.total_messages, bot.total_latency, bot.unanswered)
    return ChatResponse(answer=answer)


@router.get("/stats/{bot_id}", response_model=StatsResponse)
def stats(bot_id: str):
    bot = get_bot(bot_id)
    if not bot:
        raise HTTPException(404, "Invalid bot_id")
    avg = bot.total_latency / bot.total_messages if bot.total_messages else 0
    tokens = bot.total_messages * 150
    return StatsResponse(
        total_messages=bot.total_messages,
        avg_latency_ms=avg,
        estimated_cost_usd=estimate_cost(tokens),
        unanswered_questions=bot.unanswered
    )