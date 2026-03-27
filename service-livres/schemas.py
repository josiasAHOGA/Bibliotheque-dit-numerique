from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class LivreCreate(BaseModel):
    titre: str
    auteur: str
    isbn: str
    editeur: Optional[str] = None
    annee: Optional[int] = None
    genre: Optional[str] = None
    disponible: bool = True


class LivreUpdate(BaseModel):
    titre: Optional[str] = None
    auteur: Optional[str] = None
    isbn: Optional[str] = None
    editeur: Optional[str] = None
    annee: Optional[int] = None
    genre: Optional[str] = None
    disponible: Optional[bool] = None


class LivreResponse(BaseModel):
    id: int
    titre: str
    auteur: str
    isbn: str
    editeur: Optional[str]
    annee: Optional[int]
    genre: Optional[str]
    disponible: bool
    created_at: Optional[datetime]

    class Config:
        from_attributes = True
