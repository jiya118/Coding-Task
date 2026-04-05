from nltk.tokenize import sent_tokenize

MAX_CHUNK_SIZE = 120
OVERLAP = 30


def chunk_text(text):
    if not text or not text.strip():
        return []

    try:
        sentences = sent_tokenize(text)
    except Exception:
        sentences = text.split(". ")

    chunks = []
    current = []

    for sentence in sentences:
        current.append(sentence)
        length = len(" ".join(current).split())

        if length >= MAX_CHUNK_SIZE:
            chunks.append(" ".join(current))
            current = []

    if current:
        chunks.append(" ".join(current))

    final_chunks = []
    for i, chunk in enumerate(chunks):
        if i > 0:
            prev_words = chunks[i - 1].split()[-OVERLAP:]
            chunk = " ".join(prev_words) + " " + chunk
        final_chunks.append(chunk)

    return final_chunks