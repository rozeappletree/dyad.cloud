from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from .. import models, database
from ..database import SessionLocal, engine
import git
from pathlib import Path
from ..schemas import Chat, ChatSummary, UpdateChatParams, ChatSearchResult
from typing import List, Optional

models.Base.metadata.create_all(bind=engine)

router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/chats/{app_id}", response_model=int)
def create_chat(app_id: int, db: Session = Depends(get_db)):
    app = db.query(models.Apps).filter(models.Apps.id == app_id).first()
    if not app:
        raise HTTPException(status_code=404, detail="App not found")

    initial_commit_hash = None
    try:
        # Construct the absolute path to the app's directory
        base_path = Path.home() / "dyad-apps"
        app_path = base_path / app.path
        
        if app_path.exists() and app_path.is_dir():
            repo = git.Repo(app_path)
            initial_commit_hash = repo.head.commit.hexsha
        else:
            print(f"App path does not exist or is not a directory: {app_path}")
            
    except Exception as e:
        print(f"Error getting git revision: {e}")
        # Continue without the git revision

    new_chat = models.Chats(appId=app_id, initialCommitHash=initial_commit_hash)
    db.add(new_chat)
    db.commit()
    db.refresh(new_chat)
    return new_chat.id


@router.get("/chats/{chat_id}", response_model=Chat)
def get_chat(chat_id: int, db: Session = Depends(get_db)):
    chat = db.query(models.Chats).filter(models.Chats.id == chat_id).first()
    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found")
    return chat


@router.get("/chats", response_model=List[ChatSummary])
def get_chats(app_id: Optional[int] = None, db: Session = Depends(get_db)):
    if app_id:
        chats = db.query(models.Chats).filter(models.Chats.appId == app_id).all()
    else:
        chats = db.query(models.Chats).all()
    return chats


@router.delete("/chats/{chat_id}", status_code=204)
def delete_chat(chat_id: int, db: Session = Depends(get_db)):
    chat = db.query(models.Chats).filter(models.Chats.id == chat_id).first()
    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found")
    db.delete(chat)
    db.commit()
    return


@router.put("/chats/{chat_id}", status_code=204)
def update_chat(chat_id: int, chat_update: UpdateChatParams, db: Session = Depends(get_db)):
    chat = db.query(models.Chats).filter(models.Chats.id == chat_id).first()
    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found")
    chat.title = chat_update.title
    db.commit()
    return


@router.delete("/chats/{chat_id}/messages", status_code=204)
def delete_messages(chat_id: int, db: Session = Depends(get_db)):
    messages = db.query(models.Messages).filter(models.Messages.chatId == chat_id).all()
    for message in messages:
        db.delete(message)
    db.commit()
    return


@router.get("/search/chats/{app_id}", response_model=List[ChatSearchResult])
def search_chats(app_id: int, query: str = Query(..., min_length=1), db: Session = Depends(get_db)):
    # 1) Find chats by title
    chat_title_matches = (
        db.query(models.Chats)
        .filter(models.Chats.appId == app_id, models.Chats.title.ilike(f"%{query}%"))
        .order_by(models.Chats.createdAt.desc())
        .limit(10)
        .all()
    )

    title_results = [
        ChatSearchResult(
            id=c.id,
            appId=c.appId,
            title=c.title,
            createdAt=c.createdAt,
            matchedMessageContent=None,
        )
        for c in chat_title_matches
    ]

    # 2) Find messages that match
    message_results_query = (
        db.query(models.Chats, models.Messages.content)
        .join(models.Messages, models.Chats.id == models.Messages.chatId)
        .filter(models.Chats.appId == app_id, models.Messages.content.ilike(f"%{query}%"))
        .order_by(models.Chats.createdAt.desc())
        .limit(10)
    )
    message_results = message_results_query.all()

    message_results_formatted = [
        ChatSearchResult(
            id=chat.id,
            appId=chat.appId,
            title=chat.title,
            createdAt=chat.createdAt,
            matchedMessageContent=msg_content,
        )
        for chat, msg_content in message_results
    ]

    # Combine and get unique chats
    combined = title_results + message_results_formatted
    unique_chats = {c.id: c for c in combined}.values()

    # Sort by createdAt
    sorted_chats = sorted(unique_chats, key=lambda c: c.createdAt, reverse=True)

    return sorted_chats
