from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime
from models import TypeUtilisateur


class UtilisateurCreate(BaseModel):
    nom: str
    prenom: str
    email: str
    telephone: Optional[str] = None
    matricule: str
    type_membre: TypeUtilisateur = TypeUtilisateur.etudiant
    actif: bool = True


class UtilisateurUpdate(BaseModel):
    nom: Optional[str] = None
    prenom: Optional[str] = None
    email: Optional[str] = None
    telephone: Optional[str] = None
    matricule: Optional[str] = None
    type_membre: Optional[TypeUtilisateur] = None
    actif: Optional[bool] = None


class UtilisateurResponse(BaseModel):
    id: int
    nom: str
    prenom: str
    email: str
    telephone: Optional[str]
    matricule: str
    type_membre: TypeUtilisateur
    actif: bool
    created_at: Optional[datetime]

    class Config:
        from_attributes = True
