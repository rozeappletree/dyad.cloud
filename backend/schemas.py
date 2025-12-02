from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional, Literal


class Message(BaseModel):
    id: int
    chatId: int
    role: Literal["user", "assistant"]
    content: str
    approvalState: Optional[Literal["approved", "rejected"]]
    sourceCommitHash: Optional[str]
    commitHash: Optional[str]
    requestId: Optional[str]
    createdAt: datetime

    class Config:
        orm_mode = True


class Chat(BaseModel):
    id: int
    appId: int
    title: Optional[str]
    initialCommitHash: Optional[str]
    createdAt: datetime
    messages: List[Message] = []

    class Config:
        orm_mode = True


class ChatSummary(BaseModel):
    id: int
    title: Optional[str]
    createdAt: datetime
    appId: int

    class Config:
        orm_mode = True


class UpdateChatParams(BaseModel):
    chatId: int
    title: str


class ChatSearchResult(BaseModel):
    id: int
    appId: int
    title: Optional[str]
    createdAt: datetime
    matchedMessageContent: Optional[str]

    class Config:
        orm_mode = True


class ChatStreamRequest(BaseModel):
    prompt: str
    chatId: int
    redo: Optional[bool] = False
    selectedComponents: Optional[list] = []
    attachments: Optional[list] = []
