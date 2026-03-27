from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional

import models
import schemas
from database import engine, get_db
from models import TypeUtilisateur

models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Microservice Utilisateurs",
    description="API de gestion des membres - Bibliothèque DIT",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check():
    return {"status": "ok", "service": "utilisateurs"}


@app.get("/utilisateurs", response_model=List[schemas.UtilisateurResponse])
def lister_utilisateurs(db: Session = Depends(get_db)):
    return db.query(models.Utilisateur).all()


@app.get("/utilisateurs/type/{type_membre}", response_model=List[schemas.UtilisateurResponse])
def filtrer_par_type(type_membre: TypeUtilisateur, db: Session = Depends(get_db)):
    return db.query(models.Utilisateur).filter(
        models.Utilisateur.type_membre == type_membre
    ).all()


@app.get("/utilisateurs/{utilisateur_id}", response_model=schemas.UtilisateurResponse)
def obtenir_utilisateur(utilisateur_id: int, db: Session = Depends(get_db)):
    utilisateur = db.query(models.Utilisateur).filter(
        models.Utilisateur.id == utilisateur_id
    ).first()
    if not utilisateur:
        raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
    return utilisateur


@app.post("/utilisateurs", response_model=schemas.UtilisateurResponse, status_code=201)
def inscrire_utilisateur(utilisateur: schemas.UtilisateurCreate, db: Session = Depends(get_db)):
    if db.query(models.Utilisateur).filter(models.Utilisateur.email == utilisateur.email).first():
        raise HTTPException(status_code=400, detail="Email déjà utilisé")
    if db.query(models.Utilisateur).filter(models.Utilisateur.matricule == utilisateur.matricule).first():
        raise HTTPException(status_code=400, detail="Matricule déjà utilisé")
    db_user = models.Utilisateur(**utilisateur.model_dump())
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


@app.put("/utilisateurs/{utilisateur_id}", response_model=schemas.UtilisateurResponse)
def modifier_utilisateur(utilisateur_id: int, utilisateur: schemas.UtilisateurUpdate, db: Session = Depends(get_db)):
    db_user = db.query(models.Utilisateur).filter(models.Utilisateur.id == utilisateur_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
    for field, value in utilisateur.model_dump(exclude_unset=True).items():
        setattr(db_user, field, value)
    db.commit()
    db.refresh(db_user)
    return db_user


@app.delete("/utilisateurs/{utilisateur_id}")
def supprimer_utilisateur(utilisateur_id: int, db: Session = Depends(get_db)):
    db_user = db.query(models.Utilisateur).filter(models.Utilisateur.id == utilisateur_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
    db.delete(db_user)
    db.commit()
    return {"message": "Utilisateur supprimé"}
