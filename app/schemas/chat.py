from typing import Annotated, Literal

from pydantic import BaseModel, StringConstraints


# FastAPI checks incoming messages before passing them to the agent.
class ChatRequest(BaseModel):
    content: Annotated[
        str,
        StringConstraints(strip_whitespace=True, min_length=1, max_length=2000),
    ]


class ChatResponse(BaseModel):
    role: Literal["assistant"] = "assistant"
    content: str


# History includes both sides of the conversation.
class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str
