# EzeeChatBot Backend
This project is a backend only system that allows users to upload their own knowledge base (text, URL, or file) and interact with it through a chatbot. The chatbot answers questions strictly based on the uploaded content.

The goal of this project was tp build a clean, working API system that demontrates retrieval-augmented generation.

---

## Explanation:
- User uploads their knowelge base via text/url/file, then the inout is chunked base don sentnce chunking (120) with overlap (30), these values are configurable depending on the model. 
- The chuncks are semantically embedded by MiniLM model. The user query is embedded separately, and the FAISS retrives top-k (3) closest chunks using euclidean distance for simplicity and speed. 
- The similarity threshold validates thsi via cosine similarity to get semantic similarity score. if it falls below the treshold, a fallback response is given. This prevents hallucination
- For generation part of RAG, I used FALN-T5, because it is free, fast and adheres to instuctions better than other opensource models, and has enough reasoning capability for our usecase.
- SQLlite for basic bot level isolation and storage as needed.


## Tech Stack used:

- FastAPI (API framework)
- SQLite (lightweight storage)
- FAISS (vector similarity search)
- SentenceTransformers (`all-MiniLM-L6-v2`) for embeddings
- HuggingFace Transformers (`flan-t5-base`) for generation
- NLTK (sentence tokenization)
- BeautifulSoup + requests (URL parsing)

---

##  Setup Instructions

```bash
python -m venv venv

venv\Scripts\activate

uvicorn app:app --reload
```
## Using APIs: 
- /upload : upload any text, url or file. This endpoint facilitates the parsing, chunking, embedding and storing of the input. It generate the unique "bot_id" and no. of chunks as output.
- /chat : The main endpoint where user can query their bot. They need to provide their unique bot_id from before, their question and the chat history (this would be directly fetched from database using bot_if if i had more time.) here's a sample input:
```bash
{
  "bot_id": "string",
  "user_message": "string",
  "conversation_history": []
}
```
- stats/bot_id : Delivers all the staticts related to the spiccified bot id like how many messages, what is it's avg latency/speed,estimated cost and how many answers it could not genarate (only number for now, if i had more time, the db would keeptrack of questions). 

## Future improvements : 
- if i had more time on hand, i would have experimented with hybrid approach for chunking and embedding, and also would have opted to make the file handling more robust. I wanted to try a full instruction-tuned model to obtain best embedding and retrieval pipeline with least possibility for hallucination. 