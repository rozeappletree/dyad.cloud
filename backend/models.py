from sqlalchemy import (
    Column,
    Integer,
    String,
    ForeignKey,
    DateTime,
    Boolean,
    JSON,
    Enum,
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .database import Base
import enum


class Role(str, enum.Enum):
    user = "user"
    assistant = "assistant"


class ApprovalState(str, enum.Enum):
    approved = "approved"
    rejected = "rejected"


class Apps(Base):
    __tablename__ = "apps"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    path = Column(String, nullable=False)
    createdAt = Column(DateTime, server_default=func.now())
    updatedAt = Column(DateTime, onupdate=func.now())
    githubOrg = Column(String)
    githubRepo = Column(String)
    githubBranch = Column(String)
    supabaseProjectId = Column(String)
    supabaseParentProjectId = Column(String)
    neonProjectId = Column(String)
    neonDevelopmentBranchId = Column(String)
    neonPreviewBranchId = Column(String)
    vercelProjectId = Column(String)
    vercelProjectName = Column(String)
    vercelTeamId = Column(String)
    vercelDeploymentUrl = Column(String)
    installCommand = Column(String)
    startCommand = Column(String)
    chatContext = Column(JSON)
    isFavorite = Column(Boolean, nullable=False, default=False)

    chats = relationship("Chats", back_populates="app")


class Chats(Base):
    __tablename__ = "chats"

    id = Column(Integer, primary_key=True, index=True)
    appId = Column(Integer, ForeignKey("apps.id", ondelete="CASCADE"), nullable=False)
    title = Column(String)
    initialCommitHash = Column(String)
    createdAt = Column(DateTime, server_default=func.now())

    app = relationship("Apps", back_populates="chats")
    messages = relationship("Messages", back_populates="chat")


class Messages(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True)
    chatId = Column(Integer, ForeignKey("chats.id", ondelete="CASCADE"), nullable=False)
    role = Column(Enum(Role), nullable=False)
    content = Column(String, nullable=False)
    approvalState = Column(Enum(ApprovalState))
    sourceCommitHash = Column(String)
    commitHash = Column(String)
    requestId = Column(String)
    createdAt = Column(DateTime, server_default=func.now())

    chat = relationship("Chats", back_populates="messages")
