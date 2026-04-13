from fastapi import APIRouter, Depends, HTTPException, status, WebSocket, WebSocketDisconnect
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_
from uuid import UUID
import asyncio
from app.core.database import get_db, AsyncSessionLocal
from app.core.auth import get_clerk_id, verify_clerk_token
from app.models.messages import Conversation, Message
from app.models.user import User
from app.schemas.messages import ConversationCreate, ConversationOut, MessageOut
from app.websocket.manager import manager

router = APIRouter(prefix="/chat", tags=["chat"])


async def _current_user(clerk_id: str, db: AsyncSession) -> User:
    result = await db.execute(select(User).where(User.clerk_id == clerk_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    return user


@router.get("/conversations", response_model=list[ConversationOut])
async def get_conversations(clerk_id: str = Depends(get_clerk_id), db: AsyncSession = Depends(get_db)):
    user = await _current_user(clerk_id, db)
    result = await db.execute(
        select(Conversation).where(
            or_(Conversation.user1_id == user.id, Conversation.user2_id == user.id)
        )
    )
    return result.scalars().all()


@router.post("/conversations", response_model=ConversationOut, status_code=status.HTTP_201_CREATED)
async def create_conversation(
    payload: ConversationCreate,
    clerk_id: str = Depends(get_clerk_id),
    db: AsyncSession = Depends(get_db),
):
    user = await _current_user(clerk_id, db)
    # Check if conversation already exists
    result = await db.execute(
        select(Conversation).where(
            or_(
                (Conversation.user1_id == user.id) & (Conversation.user2_id == payload.user2_id),
                (Conversation.user1_id == payload.user2_id) & (Conversation.user2_id == user.id),
            )
        )
    )
    existing = result.scalar_one_or_none()
    if existing:
        return existing
    conv = Conversation(user1_id=user.id, user2_id=payload.user2_id)
    db.add(conv)
    await db.commit()
    await db.refresh(conv)
    return conv


@router.get("/conversations/{conv_id}/messages", response_model=list[MessageOut])
async def get_messages(
    conv_id: UUID,
    clerk_id: str = Depends(get_clerk_id),
    db: AsyncSession = Depends(get_db),
):
    user = await _current_user(clerk_id, db)
    result = await db.execute(
        select(Message).where(Message.conversation_id == conv_id)
        .order_by(Message.created_at.asc())
    )
    return result.scalars().all()


@router.websocket("/ws/{conv_id}")
async def websocket_chat(websocket: WebSocket, conv_id: str, token: str):
    """
    WebSocket endpoint for real-time chat.
    Connect with: ws://host/chat/ws/{conv_id}?token=<clerk_jwt>
    """
    try:
        payload = verify_clerk_token.__wrapped__(websocket, token)  # type: ignore
    except Exception:
        await websocket.close(code=1008)
        return

    await manager.connect(websocket, conv_id)
    heartbeat_task = asyncio.create_task(manager.heartbeat(websocket, conv_id))
    try:
        async with AsyncSessionLocal() as db:
            clerk_id = payload.get("sub")
            result = await db.execute(select(User).where(User.clerk_id == clerk_id))
            user = result.scalar_one_or_none()
            if not user:
                await websocket.close(code=1008)
                return

        while True:
            data = await websocket.receive_text()
            async with AsyncSessionLocal() as db:
                msg = Message(
                    conversation_id=UUID(conv_id),
                    sender_id=user.id,
                    content=data,
                )
                db.add(msg)
                await db.commit()
                await db.refresh(msg)

            await manager.broadcast(conv_id, {
                "id": str(msg.id),
                "sender_id": str(msg.sender_id),
                "content": msg.content,
                "created_at": msg.created_at.isoformat(),
            })
    except WebSocketDisconnect:
        heartbeat_task.cancel()
        manager.disconnect(websocket, conv_id)
