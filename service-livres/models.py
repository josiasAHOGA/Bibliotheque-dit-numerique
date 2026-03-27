from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.sql import func
from database import Base


class Livre(Base):
    __tablename__ = "livres"

    id = Column(Integer, primary_key=True, index=True)
    titre = Column(String(255), nullable=False)
    auteur = Column(String(255), nullable=False)
    isbn = Column(String(20), unique=True, nullable=False)
    editeur = Column(String(255), nullable=True)
    annee = Column(Integer, nullable=True)
    genre = Column(String(100), nullable=True)
    disponible = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
