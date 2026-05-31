from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import uuid

from database import init_db, get_db, Conversation
from embeddings import embedding_service
from chroma_client import chroma_service
from rag import build_rag_prompt, get_similar_conversations, SIMILARITY_THRESHOLD
from groq_client import groq_service

app = FastAPI(title="RAG Chatbot API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup():
    await init_db()


# ── Schemas ──────────────────────────────────────────────────────────────────

class ChatRequest(BaseModel):
    message: str
    session_id: str | None = None
    # Optional in-session history the client tracks (role/content pairs)
    chat_history: list[dict] | None = None


class ChatResponse(BaseModel):
    response: str
    session_id: str
    conversation_id: int
    similar_context_used: bool
    similar_count: int


# ── Routes ───────────────────────────────────────────────────────────────────

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest, db: AsyncSession = Depends(get_db)):
    session_id = request.session_id or str(uuid.uuid4())

    # 1. Retrieve similar past conversations (RAG)
    similar = get_similar_conversations(request.message, n_results=3)

    # 2. Build augmented prompt with retrieved context + in-session history
    messages = build_rag_prompt(
        user_message=request.message,
        similar_conversations=similar,
        chat_history=request.chat_history,
    )

    # 3. Call Groq LLM
    try:
        response_text = groq_service.chat(messages)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"LLM error: {exc}")

    # 4. Persist Q&A in PostgreSQL
    chroma_id = str(uuid.uuid4())
    conversation = Conversation(
        session_id=session_id,
        user_message=request.message,
        assistant_response=response_text,
        chroma_id=chroma_id,
    )
    db.add(conversation)
    await db.commit()
    await db.refresh(conversation)

    # 5. Embed only the user question for retrieval (so future similar questions match cleanly)
    embedding = embedding_service.encode(request.message)
    chroma_service.add_conversation(
        chroma_id=chroma_id,
        embedding=embedding,
        user_message=request.message,
        assistant_response=response_text,
        session_id=session_id,
    )

    context_used = any(c["similarity"] > SIMILARITY_THRESHOLD for c in similar)

    return ChatResponse(
        response=response_text,
        session_id=session_id,
        conversation_id=conversation.id,
        similar_context_used=context_used,
        similar_count=len([c for c in similar if c["similarity"] > SIMILARITY_THRESHOLD]),
    )


@app.get("/history/{session_id}")
async def get_history(session_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Conversation)
        .where(Conversation.session_id == session_id)
        .order_by(Conversation.created_at)
    )
    convs = result.scalars().all()
    return [
        {
            "id": c.id,
            "user_message": c.user_message,
            "assistant_response": c.assistant_response,
            "created_at": c.created_at.isoformat() if c.created_at else None,
        }
        for c in convs
    ]


@app.get("/health")
async def health():
    return {"status": "ok", "chroma_docs": chroma_service.count()}
