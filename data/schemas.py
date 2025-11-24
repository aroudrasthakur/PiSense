from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func

Base = declarative_base()


class ConversationLog(Base):
    __tablename__ = "conversation_logs"
    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, index=True, nullable=True)
    query = Column(Text)
    response = Column(Text)
    meta = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class SafetyLog(Base):
    __tablename__ = "safety_logs"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    conv_id = Column(String, index=True)
    stage = Column(String)  # pre or post
    flags = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class RetrievalLog(Base):
    __tablename__ = "retrieval_logs"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    conv_id = Column(String, index=True)
    hits = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class EvalScores(Base):
    __tablename__ = "eval_scores"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    conv_id = Column(String, index=True)
    coherence = Column(Float)
    factual = Column(Float)
    emotion_align = Column(Float)
    meta = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
