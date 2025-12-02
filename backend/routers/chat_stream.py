from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from .. import models
from ..database import SessionLocal
from ..schemas import ChatStreamRequest
import asyncio
import openai
import os
import json

# Make sure to set your OPENAI_API_KEY environment variable
if not os.getenv("OPENAI_API_KEY"):
    print("Warning: OPENAI_API_KEY environment variable not set.")

client = openai.AsyncOpenAI()

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

async def get_openai_stream(prompt: str):
    try:
        stream = await client.chat.completions.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}],
            stream=True,
        )
        async for chunk in stream:
            content = chunk.choices[0].delta.content or ""
            if content:
                # The frontend expects a JSON object with a "messages" key
                # We will need to replicate the message structure later.
                # For now, we just send back the content.
                # A more complete implementation would fetch the chat from the db,
                # create a new message, and send the updated list of messages.
                yield f"data: {json.dumps({'messages': [{'role': 'assistant', 'content': content}]})}\n\n"
            await asyncio.sleep(0.02)  # Small delay to simulate streaming
    except Exception as e:
        print(f"Error getting OpenAI stream: {e}")
        yield f"data: {json.dumps({'error': str(e)})}\n\n"

@router.post("/chat/stream")
async def stream_message(req: ChatStreamRequest, db: Session = Depends(get_db)):
    # Here you would typically use the request parameters to fetch chat history,
    # construct a full prompt, etc.
    # For now, we just use the prompt from the request.
    return StreamingResponse(get_openai_stream(req.prompt), media_type="text/event-stream")
