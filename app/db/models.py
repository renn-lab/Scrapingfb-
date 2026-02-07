from sqlalchemy import Column, String, Integer, BigInteger, DateTime, ForeignKey, Text, Boolean, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import declarative_base, relationship
import uuid

Base = declarative_base()

class Run(Base):
    __tablename__ = "runs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    keyword = Column(String, index=True, nullable=False)
    language = Column(String, default="en")
    country = Column(String, default="US")
    status = Column(String, default="queued") # queued, running, success, partial, failed
    started_at = Column(DateTime, default=func.now())
    finished_at = Column(DateTime, nullable=True)
    error_code = Column(String, nullable=True)
    error_message = Column(Text, nullable=True)
    
    reels = relationship("Reel", back_populates="run", cascade="all, delete-orphan")
    templates = relationship("Template", back_populates="run", cascade="all, delete-orphan")

class Reel(Base):
    __tablename__ = "reels"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    run_id = Column(UUID(as_uuid=True), ForeignKey("runs.id"), nullable=False)
    source_type = Column(String, nullable=False) # search, related_module, related_fallback
    rank = Column(Integer, nullable=False)
    reel_id = Column(String, nullable=True)
    reel_url = Column(String, nullable=False)
    creator_name = Column(String, nullable=True)
    caption = Column(Text, nullable=True)
    audio_title = Column(String, nullable=True)
    plays_raw = Column(String, nullable=False)
    plays_num = Column(BigInteger, nullable=True)
    likes_raw = Column(String, nullable=True)
    likes_num = Column(BigInteger, nullable=True)
    comments_raw = Column(String, nullable=True)
    comments_num = Column(BigInteger, nullable=True)
    posted_raw = Column(String, nullable=True)
    duration_raw = Column(String, nullable=True)
    collected_from = Column(String, nullable=True) # search, module, watch_page
    created_at = Column(DateTime, default=func.now())

    run = relationship("Run", back_populates="reels")

class Template(Base):
    __tablename__ = "templates"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    run_id = Column(UUID(as_uuid=True), ForeignKey("runs.id"), nullable=False)
    template_type = Column(String, nullable=False) # hook, caption, title
    template_text = Column(Text, nullable=False)
    example_1 = Column(Text, nullable=True)
    example_2 = Column(Text, nullable=True)

    run = relationship("Run", back_populates="templates")
