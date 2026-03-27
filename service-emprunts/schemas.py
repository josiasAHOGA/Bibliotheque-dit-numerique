from pydantic import BaseModel
from typing import Optional, Any, Dict
from datetime import datetime


class EmpruntCreate(BaseModel):
    utilisateur_id: int
    livre_id: int
    date_retour_prevue: datetime
    notes: Optional[str] = None


class EmpruntResponse(BaseModel):
    id: int
    utilisateur_id: int
    livre_id: int
    date_emprunt: Optional[datetime]
    date_retour_prevue: datetime
    date_retour_reelle: Optional[datetime]
    retourne: bool
    notes: Optional[str]
    en_retard: Optional[bool] = None
    jours_retard: Optional[int] = None

    class Config:
        from_attributes = True


class EmpruntDetail(EmpruntResponse):
    utilisateur: Optional[Dict[str, Any]] = None
    livre: Optional[Dict[str, Any]] = None
