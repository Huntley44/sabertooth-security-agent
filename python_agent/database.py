import os
from sqlalchemy import create_engine, Column, String, Integer, Float, DateTime, Text, Boolean, Enum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import enum

# Database connection
DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql://user:password@localhost:5432/sabertooth')

engine = create_engine(DATABASE_URL, pool_pre_ping=True, pool_size=10, max_overflow=20)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

class ContractStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"

class ContractPlatform(str, enum.Enum):
    UPWORK = "upwork"
    FIVERR = "fiverr"
    HACKERONE = "hackerone"

class ContractScope(str, enum.Enum):
    SMALL = "small"
    MEDIUM = "medium"
    LARGE = "large"

class Contract(Base):
    __tablename__ = "contracts"
    
    id = Column(String, primary_key=True, index=True)
    title = Column(String, nullable=False, index=True)
    description = Column(Text)
    platform = Column(Enum(ContractPlatform), nullable=False, index=True)
    platform_contract_id = Column(String, unique=True, nullable=False, index=True)
    budget = Column(Float, nullable=False)
    scope = Column(Enum(ContractScope))
    status = Column(Enum(ContractStatus), default=ContractStatus.PENDING, index=True)
    score = Column(Float, default=50.0)  # AI-calculated relevance score
    client_name = Column(String)
    client_rating = Column(Float)
    requirements = Column(Text)
    skills_required = Column(Text)  # JSON stored as string
    url = Column(String)
    notes = Column(Text)
    scrape_timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_checked = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = Column(Boolean, default=True, index=True)

class ScraperLog(Base):
    __tablename__ = "scraper_logs"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    platform = Column(Enum(ContractPlatform), nullable=False, index=True)
    status = Column(String, nullable=False)  # success, failed, partial
    contracts_found = Column(Integer, default=0)
    contracts_added = Column(Integer, default=0)
    contracts_updated = Column(Integer, default=0)
    error_message = Column(Text)
    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, default=datetime.utcnow)
    duration_seconds = Column(Float)

class AgentTaskAssignment(Base):
    __tablename__ = "agent_task_assignments"
    
    id = Column(String, primary_key=True, index=True)
    contract_id = Column(String, nullable=False, index=True)
    agent_id = Column(String, nullable=False, index=True)
    task_description = Column(Text)
    status = Column(String, default="pending", index=True)  # pending, in_progress, completed, failed
    assigned_at = Column(DateTime, default=datetime.utcnow)
    started_at = Column(DateTime)
    completed_at = Column(DateTime)
    result = Column(Text)  # JSON result from agent
    error = Column(Text)

# Create all tables
Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
