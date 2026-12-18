from sqlalchemy import Column, Integer, String, Float, Text, DateTime
from app.db import Base
from datetime import datetime

class Report(Base):
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, index=True)
    report_id = Column(String, unique=True, index=True)
    task_id = Column(String, index=True)
    task_name = Column(String)
    generated_at = Column(DateTime, default=datetime.utcnow)
    status = Column(String)

class Finding(Base):
    __tablename__ = "findings"

    id = Column(Integer, primary_key=True, index=True)
    report_id = Column(String, index=True)
    host = Column(String, index=True)
    ip = Column(String, index=True)
    port = Column(String)
    severity = Column(Float, index=True)
    qod = Column(Float, nullable=True)
    nvt_oid = Column(String, index=True)
    title = Column(String)
    summary = Column(Text, nullable=True)
    solution = Column(Text, nullable=True)
    cves = Column(Text, nullable=True)
    threat = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
