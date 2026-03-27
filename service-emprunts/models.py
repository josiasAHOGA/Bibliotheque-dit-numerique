from sqlalchemy import Column, Integer, DateTime, Boolean, String
from sqlalchemy.sql import func
from datetime import datetime, timedelta, timezone
from database import Base


class Emprunt(Base):
    __tablename__ = "emprunts"

    id = Column(Integer, primary_key=True, index=True)
    utilisateur_id = Column(Integer, nullable=False, index=True)
    livre_id = Column(Integer, nullable=False, index=True)
    date_emprunt = Column(DateTime(timezone=True), server_default=func.now())
    date_retour_prevue = Column(DateTime(timezone=True), nullable=False)
    date_retour_reelle = Column(DateTime(timezone=True), nullable=True)
    retourne = Column(Boolean, default=False)
    notes = Column(String(500), nullable=True)
