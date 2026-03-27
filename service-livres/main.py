from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import List, Optional

import models
import schemas
from database import engine, get_db

models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Microservice Livres",
    description="API de gestion des livres - Bibliothèque DIT",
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
    return {"status": "ok", "service": "livres"}


@app.get("/livres", response_model=List[schemas.LivreResponse])
def lister_livres(db: Session = Depends(get_db)):
    return db.query(models.Livre).all()


@app.get("/livres/recherche", response_model=List[schemas.LivreResponse])
def rechercher_livres(q: str = Query(..., min_length=1), db: Session = Depends(get_db)):
    return db.query(models.Livre).filter(
        or_(
            models.Livre.titre.ilike(f"%{q}%"),
            models.Livre.auteur.ilike(f"%{q}%"),
            models.Livre.isbn.ilike(f"%{q}%"),
        )
    ).all()


@app.get("/livres/{livre_id}", response_model=schemas.LivreResponse)
def obtenir_livre(livre_id: int, db: Session = Depends(get_db)):
    livre = db.query(models.Livre).filter(models.Livre.id == livre_id).first()
    if not livre:
        raise HTTPException(status_code=404, detail="Livre non trouvé")
    return livre


@app.post("/livres", response_model=schemas.LivreResponse, status_code=201)
def ajouter_livre(livre: schemas.LivreCreate, db: Session = Depends(get_db)):
    existing = db.query(models.Livre).filter(models.Livre.isbn == livre.isbn).first()
    if existing:
        raise HTTPException(status_code=400, detail="ISBN déjà existant")
    db_livre = models.Livre(**livre.model_dump())
    db.add(db_livre)
    db.commit()
    db.refresh(db_livre)
    return db_livre


@app.put("/livres/{livre_id}", response_model=schemas.LivreResponse)
def modifier_livre(livre_id: int, livre: schemas.LivreUpdate, db: Session = Depends(get_db)):
    db_livre = db.query(models.Livre).filter(models.Livre.id == livre_id).first()
    if not db_livre:
        raise HTTPException(status_code=404, detail="Livre non trouvé")
    for field, value in livre.model_dump(exclude_unset=True).items():
        setattr(db_livre, field, value)
    db.commit()
    db.refresh(db_livre)
    return db_livre


@app.delete("/livres/{livre_id}")
def supprimer_livre(livre_id: int, db: Session = Depends(get_db)):
    db_livre = db.query(models.Livre).filter(models.Livre.id == livre_id).first()
    if not db_livre:
        raise HTTPException(status_code=404, detail="Livre non trouvé")
    db.delete(db_livre)
    db.commit()
    return {"message": "Livre supprimé"}


@app.patch("/livres/{livre_id}/disponibilite")
def changer_disponibilite(livre_id: int, disponible: bool, db: Session = Depends(get_db)):
    db_livre = db.query(models.Livre).filter(models.Livre.id == livre_id).first()
    if not db_livre:
        raise HTTPException(status_code=404, detail="Livre non trouvé")
    db_livre.disponible = disponible
    db.commit()
    return {"id": livre_id, "disponible": disponible}
