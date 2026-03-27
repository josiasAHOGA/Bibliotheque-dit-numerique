from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum
from sqlalchemy.sql import func
import enum
from database import Base


class TypeUtilisateur(str, enum.Enum):
    etudiant = "etudiant"
    professeur = "professeur"
    personnel_administratif = "personnel_administratif"


class Utilisateur(Base):
    __tablename__ = "utilisateurs"

    id = Column(Integer, primary_key=True, index=True)
    nom = Column(String(100), nullable=False)
    prenom = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    telephone = Column(String(20), nullable=True)
    matricule = Column(String(50), unique=True, nullable=False)
    type_membre = Column(
        Enum(TypeUtilisateur),
        default=TypeUtilisateur.etudiant,
        nullable=False
    )
    actif = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
