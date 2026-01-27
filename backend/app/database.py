"""Database models and connection for World Engine backend"""

from sqlalchemy import Engine, create_engine, Integer, String, Text, DateTime, Boolean, Float, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session, Mapped, mapped_column
from datetime import datetime, timezone
from typing import Any
import os

Base = declarative_base()

class World(Base):
    __tablename__: str = "worlds"
    
    id: Mapped[str] = mapped_column(String, primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now(timezone.utc), onupdate=datetime.now(timezone.utc))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    world_metadata: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)  # For additional structured data

class Entity(Base):
    __tablename__: str = "entities"
    
    id: Mapped[str] = mapped_column(String, primary_key=True)
    world_id: Mapped[str] = mapped_column(String, nullable=False)
    name: Mapped[str] = mapped_column(String, nullable=False)
    entity_type: Mapped[str] = mapped_column(String, nullable=False)  # e.g., "player", "npc", "object"
    position_x: Mapped[float] = mapped_column(Float, default=0.0)
    position_y: Mapped[float] = mapped_column(Float, default=0.0)
    position_z: Mapped[float] = mapped_column(Float, default=0.0)
    properties: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)  # Structured properties
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now(timezone.utc))

class SimulationRun(Base):
    __tablename__: str = "simulation_runs"
    
    id: Mapped[str] = mapped_column(String, primary_key=True)
    world_id: Mapped[str] = mapped_column(String, nullable=False)
    start_time: Mapped[datetime] = mapped_column(DateTime, default=datetime.now(timezone.utc))
    end_time: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    current_tick: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[str] = mapped_column(String, default="running")  # "running", "paused", "completed"
    config: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)  # Simulation config
    state_hashes: Mapped[list[str]] = mapped_column(JSON, default=list)  # List of state hashes for replay verification

class Event(Base):
    __tablename__: str = "events"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    event_id: Mapped[int] = mapped_column(Integer, nullable=False)  # Sequential event ID
    event_type: Mapped[str] = mapped_column(String, nullable=False)
    data: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.now(timezone.utc))
    simulation_run_id: Mapped[str | None] = mapped_column(String, nullable=True)

# Database connection
DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./world_engine.db")
engine: Engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {})
SessionLocal: sessionmaker[Session] = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db() -> Session:
    """Get database session"""
    return SessionLocal()

def create_tables() -> None:
    """Create all tables"""
    Base.metadata.create_all(bind=engine)

def init_db() -> None:
    """Initialize database and create tables"""
    create_tables()

# Initialize on import
init_db()