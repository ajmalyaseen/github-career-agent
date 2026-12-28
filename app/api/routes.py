from typing import List
from uuid import uuid4

from fastapi import APIRouter, Depends, Request

from app.agent import ask_agent
from app.core.messages import get_messages, save_message
from app.core.rate_limit import limit_chat
from app.schemas.chat import ChatMessage, ChatRequest, ChatResponse

router = APIRouter()


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


# FastAPI checks the rate limit before running the chat function.
@router.post("/chat", response_model=ChatResponse, dependencies=[Depends(limit_chat)])
async def chat(body: ChatRequest, request: Request):
    thread_id = request.session.get("thread_id")
    # The first message starts a thread. Later requests reuse its ID.
    if not thread_id:
        thread_id = str(uuid4())
        request.session["thread_id"] = thread_id
    # Save the question even if the model fails to reply.
    await save_message(thread_id=thread_id, role="user", content=body.content)
    reply = await ask_agent(
        question=body.content, thread_id=thread_id, agent=request.app.state.agent
    )

    await save_message(thread_id=thread_id, role="assistant", content=reply)

    return {"content": reply}


@router.get("/chat_history", response_model=List[ChatMessage])
async def chat_history(request: Request):
    thread_id = request.session.get("thread_id")
    if not thread_id:
        return []
    # Read the original messages even if the agent has summarized older ones.
    chat_history = await get_messages(thread_id=thread_id)

    return chat_history


@router.post("/chat/new")
async def new_chat(request: Request):
    """Start a fresh thread without deleting the previous transcript."""
    request.session["thread_id"] = str(uuid4())
    return []
