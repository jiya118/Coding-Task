from sentence_transformers import util
from transformers import pipeline
from services.embedding_store import model

generator = pipeline("text2text-generation", model="google/flan-t5-base")

SIM_THRESHOLD = 0.35


def generate_answer(user_message, chunks, history=None):
    if not chunks:
        return "I could not find any relevant information in the knowledge base."

    q_emb = model.encode([user_message], normalize_embeddings=True)
    c_emb = model.encode(chunks, normalize_embeddings=True)

    scores = util.cos_sim(q_emb, c_emb)[0]

    if max(scores) < SIM_THRESHOLD:
        return "I could not find any relevant information in the knowledge base."

    context = "\n".join(chunks[:3])

    prompt = f"""
Answer ONLY using the context below.
If the answer is not present, say: I could not find it in the knowledge base.

Context:
{context}

Question:
{user_message}
"""

    try:
        out = generator(prompt, max_length=200)[0]["generated_text"]
        return out.strip()
    except Exception:
        return "Error generating response."