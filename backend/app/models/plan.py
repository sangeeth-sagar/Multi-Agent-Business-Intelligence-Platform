import enum
from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, Enum as SQLEnum, Float, ForeignKey
from datetime import datetime
from app.database import Base


class JobStatus(str, enum.Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class Plan(Base):
    __tablename__ = "plans"

    job_id = Column(String, primary_key=True, index=True)
    user_prompt = Column(Text, nullable=False)
    created_by = Column(String, nullable=True)
    extracted_goals = Column(JSON, nullable=True)
    raw_plan = Column(Text, nullable=True)
    structured_json = Column(JSON, nullable=True)
    markdown_output = Column(Text, nullable=True)
    status = Column(SQLEnum(JobStatus), default=JobStatus.PENDING)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class AgentTrace(Base):
    __tablename__ = "agent_traces"

    id = Column(Integer, primary_key=True, autoincrement=True)
    job_id = Column(String, ForeignKey("plans.job_id"), index=True)
    agent_name = Column(String, nullable=False)
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=True)
    latency_ms = Column(Float, nullable=True)
    input_tokens = Column(Integer, default=0)
    output_tokens = Column(Integer, default=0)
    status = Column(String, default="started")
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)