import os
from datetime import datetime, timezone
from dotenv import load_dotenv
from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, String, Text, create_engine
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

load_dotenv()

raw_url = os.getenv("DATABASE_URL", "sqlite:///./ais_inventory.db")
DATABASE_URL = raw_url.replace("postgres://", "postgresql://", 1) if raw_url.startswith("postgres://") else raw_url
OPERATOR = os.getenv("DEFAULT_OPERATOR", "Ayman Mohamed (Team Leader)")

if DATABASE_URL.startswith("sqlite"):
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
else:
    engine = create_engine(DATABASE_URL, pool_pre_ping=True, pool_recycle=300)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def utcnow():
    return datetime.now(timezone.utc)


class Item(Base):
    __tablename__ = "items"
    id = Column(Integer, primary_key=True)
    sku = Column(String(50), unique=True, nullable=False)
    name = Column(String(120), nullable=False)
    category = Column(String(60), default="General", nullable=False)
    unit_of_measure = Column(String(20), default="Unit", nullable=False)
    reorder_level = Column(Float, default=10.0, nullable=False)
    selling_price = Column(Float, default=0.0, nullable=False)
    current_stock = Column(Float, default=0.0, nullable=False)
    moving_avg_cost = Column(Float, default=0.0, nullable=False)
    created_at = Column(DateTime, default=utcnow, nullable=False)
    updated_at = Column(DateTime, default=utcnow, onupdate=utcnow, nullable=False)
    cost_layers = relationship("CostLayer", back_populates="item", cascade="all, delete-orphan")
    transactions = relationship("Transaction", back_populates="item")
    audits = relationship("PhysicalAudit", back_populates="item")


class CostLayer(Base):
    __tablename__ = "cost_layers"
    id = Column(Integer, primary_key=True)
    item_id = Column(Integer, ForeignKey("items.id"), nullable=False)
    purchase_date = Column(DateTime, default=utcnow, nullable=False)
    original_quantity = Column(Float, nullable=False)
    remaining_quantity = Column(Float, nullable=False)
    unit_cost = Column(Float, nullable=False)
    supplier = Column(String(100), default="Standard Supplier", nullable=False)
    reference = Column(String(100), default="PO-Auto", nullable=False)
    item = relationship("Item", back_populates="cost_layers")


class Transaction(Base):
    __tablename__ = "transactions"
    id = Column(Integer, primary_key=True)
    transaction_type = Column(String(30), nullable=False)
    item_id = Column(Integer, ForeignKey("items.id"), nullable=False)
    quantity = Column(Float, nullable=False)
    unit_price = Column(Float, nullable=False)
    total_amount = Column(Float, nullable=False)
    cogs_fifo = Column(Float, default=0.0, nullable=False)
    cogs_wac = Column(Float, default=0.0, nullable=False)
    cogs_lifo = Column(Float, default=0.0, nullable=False)
    reference = Column(String(100), default="REF-NONE", nullable=False)
    party = Column(String(100), default="Direct", nullable=False)
    operator = Column(String(80), default=OPERATOR, nullable=False)
    timestamp = Column(DateTime, default=utcnow, nullable=False)
    item = relationship("Item", back_populates="transactions")


class PhysicalAudit(Base):
    __tablename__ = "physical_audits"
    id = Column(Integer, primary_key=True)
    item_id = Column(Integer, ForeignKey("items.id"), nullable=False)
    book_stock = Column(Float, nullable=False)
    physical_count = Column(Float, nullable=False)
    variance = Column(Float, nullable=False)
    variance_pct = Column(Float, nullable=False)
    exceeds_threshold = Column(Boolean, default=False, nullable=False)
    adjusted = Column(Boolean, default=False, nullable=False)
    operator = Column(String(80), default=OPERATOR, nullable=False)
    notes = Column(String(255), default="", nullable=False)
    timestamp = Column(DateTime, default=utcnow, nullable=False)
    item = relationship("Item", back_populates="audits")


class AuditLog(Base):
    __tablename__ = "audit_logs"
    id = Column(Integer, primary_key=True)
    action = Column(String(50), nullable=False)
    entity_name = Column(String(50), nullable=False)
    entity_id = Column(Integer, nullable=True)
    operator = Column(String(80), default=OPERATOR, nullable=False)
    details = Column(Text, nullable=False)
    timestamp = Column(DateTime, default=utcnow, nullable=False)


def log_action(db, action, entity_name, entity_id, details, timestamp=None):
    db.add(AuditLog(
        action=action,
        entity_name=entity_name,
        entity_id=entity_id,
        operator=OPERATOR,
        details=details,
        timestamp=timestamp or utcnow(),
    ))


def init_db():
    Base.metadata.create_all(bind=engine)
