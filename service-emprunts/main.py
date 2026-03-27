import os
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from datetime import datetime, timezone
from typing import List
import httpx

import models
import schemas
from database import engine, get_db

models.Base.metadata.create_all(bind=engine)

SERVICE_LIVRES_URL = os.getenv("SERVICE_LIVRES_URL", "http://service-livres:8001")
SERVICE_UTILISATEURS_URL = os.getenv("SERVICE_UTILISATEURS_URL", "http://service-utilisateurs:8002")

app = FastAPI(
    title="Microservice Emprunts",
    description="API de gestion des emprunts - Bibliothèque DIT",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_utilisateur(utilisateur_id: int):
    try:
        r = httpx.get(f"{SERVICE_UTILISATEURS_URL}/utilisateurs/{utilisateur_id}", timeout=5)
        if r.status_code == 404:
            raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
        return r.json()
    except httpx.RequestError:
        raise HTTPException(status_code=503, detail="Service utilisateurs indisponible")


def get_livre(livre_id: int):
    try:
        r = httpx.get(f"{SERVICE_LIVRES_URL}/livres/{livre_id}", timeout=5)
        if r.status_code == 404:
            raise HTTPException(status_code=404, detail="Livre non trouvé")
        return r.json()
    except httpx.RequestError:
        raise HTTPException(status_code=503, detail="Service livres indisponible")


def set_disponibilite_livre(livre_id: int, disponible: bool):
    try:
        httpx.patch(
            f"{SERVICE_LIVRES_URL}/livres/{livre_id}/disponibilite",
            params={"disponible": disponible},
            timeout=5
        )
    except httpx.RequestError:
        pass


def enrichir_emprunt(emprunt: models.Emprunt, avec_details=False):
    now = datetime.now(timezone.utc)
    retour_prevu = emprunt.date_retour_prevue
    if retour_prevu.tzinfo is None:
        retour_prevu = retour_prevu.replace(tzinfo=timezone.utc)

    en_retard = not emprunt.retourne and now > retour_prevu
    jours_retard = max(0, (now - retour_prevu).days) if en_retard else 0

    data = schemas.EmpruntDetail(
        id=emprunt.id,
        utilisateur_id=emprunt.utilisateur_id,
        livre_id=emprunt.livre_id,
        date_emprunt=emprunt.date_emprunt,
        date_retour_prevue=emprunt.date_retour_prevue,
        date_retour_reelle=emprunt.date_retour_reelle,
        retourne=emprunt.retourne,
        notes=emprunt.notes,
        en_retard=en_retard,
        jours_retard=jours_retard,
    )
    if avec_details:
        try:
            data.utilisateur = get_utilisateur(emprunt.utilisateur_id)
        except Exception:
            data.utilisateur = {"id": emprunt.utilisateur_id}
        try:
            data.livre = get_livre(emprunt.livre_id)
        except Exception:
            data.livre = {"id": emprunt.livre_id}
    return data


@app.get("/health")
def health_check():
    return {"status": "ok", "service": "emprunts"}


@app.get("/emprunts", response_model=List[schemas.EmpruntDetail])
def historique_emprunts(db: Session = Depends(get_db)):
    emprunts = db.query(models.Emprunt).order_by(models.Emprunt.date_emprunt.desc()).all()
    return [enrichir_emprunt(e, avec_details=True) for e in emprunts]


@app.get("/emprunts/en-cours", response_model=List[schemas.EmpruntDetail])
def emprunts_en_cours(db: Session = Depends(get_db)):
    emprunts = db.query(models.Emprunt).filter(models.Emprunt.retourne == False).all()
    return [enrichir_emprunt(e, avec_details=True) for e in emprunts]


@app.get("/emprunts/retards", response_model=List[schemas.EmpruntDetail])
def emprunts_en_retard(db: Session = Depends(get_db)):
    now = datetime.now(timezone.utc)
    emprunts = db.query(models.Emprunt).filter(
        models.Emprunt.retourne == False,
        models.Emprunt.date_retour_prevue < now
    ).all()
    return [enrichir_emprunt(e, avec_details=True) for e in emprunts]


@app.get("/emprunts/utilisateur/{utilisateur_id}", response_model=List[schemas.EmpruntDetail])
def emprunts_utilisateur(utilisateur_id: int, db: Session = Depends(get_db)):
    emprunts = db.query(models.Emprunt).filter(
        models.Emprunt.utilisateur_id == utilisateur_id
    ).order_by(models.Emprunt.date_emprunt.desc()).all()
    return [enrichir_emprunt(e) for e in emprunts]


@app.post("/emprunts", response_model=schemas.EmpruntDetail, status_code=201)
def creer_emprunt(emprunt: schemas.EmpruntCreate, db: Session = Depends(get_db)):
    utilisateur = get_utilisateur(emprunt.utilisateur_id)
    if not utilisateur.get("actif", True) == False:
        pass

    livre = get_livre(emprunt.livre_id)
    if not livre.get("disponible"):
        raise HTTPException(status_code=400, detail="Ce livre n'est pas disponible")

    db_emprunt = models.Emprunt(
        utilisateur_id=emprunt.utilisateur_id,
        livre_id=emprunt.livre_id,
        date_retour_prevue=emprunt.date_retour_prevue,
        notes=emprunt.notes,
    )
    db.add(db_emprunt)
    db.commit()
    db.refresh(db_emprunt)

    set_disponibilite_livre(emprunt.livre_id, False)

    return enrichir_emprunt(db_emprunt, avec_details=True)


@app.put("/emprunts/{emprunt_id}/retour", response_model=schemas.EmpruntDetail)
def retourner_livre(emprunt_id: int, db: Session = Depends(get_db)):
    emprunt = db.query(models.Emprunt).filter(models.Emprunt.id == emprunt_id).first()
    if not emprunt:
        raise HTTPException(status_code=404, detail="Emprunt non trouvé")
    if emprunt.retourne:
        raise HTTPException(status_code=400, detail="Ce livre a déjà été retourné")

    emprunt.retourne = True
    emprunt.date_retour_reelle = datetime.now(timezone.utc)
    db.commit()
    db.refresh(emprunt)

    set_disponibilite_livre(emprunt.livre_id, True)

    return enrichir_emprunt(emprunt, avec_details=True)
