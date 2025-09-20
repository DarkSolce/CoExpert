from fastapi import FastAPI, UploadFile, File, Query, Depends, HTTPException
from typing import List, Optional, Any, Dict
import crud

from models import EcrituresFEC, Balance, BalanceAux, GrandLivre, JournalGeneral, Bilan, EtatsResultats  
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from models import SessionLocal, Base  # Importer SessionLocal depuis models.py
from services import validate_fec_file, process_fec_file, extract_year_from_filename
from loadTodb import load_fec_to_db, extract_siren_from_filename, load_to_balance_table, load_to_balance_aux, load_fec_to_bilan, load_fec_to_etats_resultats
from loadTodb import load_to_grand_livre, load_to_journal_general 
from schemas import EcrituresFECResponse, BalanceResponse, BalanceAuxResponse, GrandLivreResponse, JournalGeneralResponse, BilanParametres, BilanParametresCreate
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from prometheus_client import Counter, Histogram, generate_latest
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from sqlalchemy import func
from typing import List, Dict  # Importer List et Dict
import time
import datetime
import uvicorn
import os
import logging
import sys


app = FastAPI()

@app.get("/")
def root():
    return {"message": "Test de conformité FEC est opérationnel"}

# Configuration CORS
origins = [
    "http://localhost:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Chemin temporaire pour stocker le fichier validé
TEMP_FILE_PATH = "validated_fec.txt"

# Dépendance pour obtenir la session de base de données
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


REQUEST_COUNT = Counter('request_count', 'App Request Count', ['method', 'endpoint'])
REQUEST_LATENCY = Histogram('request_latency_seconds', 'Request latency', ['method', 'endpoint'])

class PrometheusMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        method = request.method
        endpoint = request.url.path
        REQUEST_COUNT.labels(method, endpoint).inc()
        start_time = time.time()
        response = await call_next(request)
        latency = time.time() - start_time
        REQUEST_LATENCY.labels(method, endpoint).observe(latency)
        return response

app.add_middleware(PrometheusMiddleware)

@app.get("/metrics")
def get_metrics():
    return generate_latest()        



@app.post("/validate")
async def validate_fec(
    file: UploadFile = File(...),
    plan_comptable: str = Query(..., description="Type de plan comptable", enum=["PC Général", "PC Assurance et Capitalisation", "PC établissement de crédit", "PC établissements d'investissement"]),
    type_revenus: str = Query(..., description="Type de revenus", enum=["BIC IS", "BNC ou BA Droit commercial", "BA Trésorerie", "BNC trésorerie"]),
    db: Session = Depends(get_db)
):
    content = await file.read()
    print("Fichier reçu")

    result = validate_fec_file(file.filename, content, plan_comptable, type_revenus)
    print("Validation terminée")

    if result["status"] == "error":
        return result

    if result["status"] == "success":
        # Si le fichier est valide, continuer avec les autres opérations
        with open(TEMP_FILE_PATH, "wb") as temp_file:
            temp_file.write(content)
        print("Fichier temporaire écrit")

        try:
            # Extraire le numéro de SIREN depuis le nom du fichier original
            siren = extract_siren_from_filename(file.filename)
            year = extract_year_from_filename(file.filename)


            process_fec_file(content, siren, year, db)
         #    Charger les nouvelles données

            load_to_balance_table(db, TEMP_FILE_PATH, siren)
            load_to_balance_aux(db, TEMP_FILE_PATH, siren)
            load_to_journal_general(TEMP_FILE_PATH, db, siren)
            load_to_grand_livre(TEMP_FILE_PATH, db, siren)
            load_fec_to_bilan(TEMP_FILE_PATH, db, siren)
            load_fec_to_etats_resultats(TEMP_FILE_PATH, db, siren)


            print("Chargement dans la base de données terminé")
            result["message"] = "Fichier FEC validé et chargé avec succès"
        except Exception as e:
            db.rollback()
            return {"status": "error", "message": str(e)}
        finally:
            db.close()

        os.remove(TEMP_FILE_PATH)
        print("Fichier temporaire supprimé")

    return result


@app.get("/ecritures_fec", response_model=List[EcrituresFECResponse])
def get_ecritures_fec(
    SIREN: Optional[str] = Query(None),
    CompteNum: Optional[str] = Query(None),
    Annee: Optional[int] = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(EcrituresFEC)
    
    if SIREN:
        query = query.filter(EcrituresFEC.SIREN == SIREN)
    if CompteNum:
        query = query.filter(EcrituresFEC.CompteNum == CompteNum)
    if Annee:
        query = query.filter(func.extract('year', EcrituresFEC.EcritureDate) == Annee)
    
    ecritures = query.all()
    return ecritures

@app.get("/balance", response_model=Dict[str, Any])
def get_balance(
    SIREN: Optional[str] = Query(None),
    CompteNum: Optional[str] = Query(None),
    Annee: Optional[int] = Query(None),
    db: Session = Depends(get_db)
):
    # Construction de la requête principale
    query = db.query(Balance)

    # Ajout des filtres si des paramètres sont fournis
    if SIREN:
        query = query.filter(Balance.SIREN == SIREN)
    if CompteNum:
        query = query.filter(Balance.CompteNum == CompteNum)
    if Annee:
        query = query.filter(Balance.Annee == Annee)

    # Récupérer les données correspondantes
    balance_entries = query.all()

    # Calcul des totaux pour l'année actuelle
    total_debit = sum(entry.SommeDebit or 0 for entry in balance_entries)
    total_credit = sum(entry.SommeCredit or 0 for entry in balance_entries)

    # Calcul des totaux pour l'année précédente
    total_debit_previous, total_credit_previous = None, None
    if Annee:
        previous_year = Annee - 1
        previous_year_query = db.query(Balance).filter(
            Balance.Annee == previous_year,
            Balance.SIREN == SIREN
        )
        previous_year_entries = previous_year_query.all()

        # Si des données existent pour l'année précédente, calculer les totaux
        if previous_year_entries:
            total_debit_previous = sum(entry.SommeDebit or 0 for entry in previous_year_entries)
            total_credit_previous = sum(entry.SommeCredit or 0 for entry in previous_year_entries)

    # Convertir les objets SQLAlchemy en objets Pydantic
    pydantic_entries = [BalanceResponse.from_orm(entry) for entry in balance_entries]

    # Préparer la réponse
    response = {
        "data": pydantic_entries,
        "totals": {
            "total_debit": total_debit,
            "total_credit": total_credit,
            "total_debit_previous": total_debit_previous if total_debit_previous is not None else None,
            "total_credit_previous": total_credit_previous if total_credit_previous is not None else None
        }
    }

    return response





@app.get("/balance_aux", response_model=Dict[str, Any])
def get_balance_aux(
    SIREN: Optional[str] = Query(None),
    CompAuxNum: Optional[str] = Query(None),
    Annee: Optional[int] = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(BalanceAux)  # BalanceAux est votre modèle SQLAlchemy

    # Ajout des filtres si des paramètres sont fournis
    if SIREN:
        query = query.filter(BalanceAux.SIREN == SIREN)
    if CompAuxNum:
        query = query.filter(BalanceAux.CompAuxNum == CompAuxNum)
    if Annee:
        query = query.filter(BalanceAux.Annee == Annee)

    # Récupérer les données depuis la base
    balance_aux_entries = query.all()

    # Calculer les totaux des débits et crédits pour l'année actuelle
    total_debit = sum(entry.SommeDebit or 0 for entry in balance_aux_entries)
    total_credit = sum(entry.SommeCredit or 0 for entry in balance_aux_entries)

    # Calculer les totaux pour l'année précédente
    total_debit_previous, total_credit_previous = None, None
    if Annee:
        previous_year = Annee - 1
        previous_year_query = db.query(BalanceAux).filter(
            BalanceAux.Annee == previous_year,
            BalanceAux.SIREN == SIREN
        )
        previous_year_entries = previous_year_query.all()
        # Si des données existent pour l'année précédente, calculer les totaux
        if previous_year_entries:
            total_debit_previous = sum(entry.SommeDebit or 0 for entry in previous_year_entries)
            total_credit_previous = sum(entry.SommeCredit or 0 for entry in previous_year_entries)

    # Convertir les objets SQLAlchemy en objets Pydantic
    pydantic_entries = [BalanceAuxResponse.from_orm(entry) for entry in balance_aux_entries]

    # Préparer la réponse
    response = {
        "data": pydantic_entries,
        "totals": {
            "total_debit": total_debit,
            "total_credit": total_credit,
            "total_debit_previous": total_debit_previous if total_debit_previous is not None else None,
            "total_credit_previous": total_credit_previous if total_credit_previous is not None else None
        }
    }
    return response

@app.get("/grand_livre", response_model=List[GrandLivreResponse])
def get_grand_livre(
    SIREN: Optional[str] = Query(None),
    CompteNum: Optional[str] = Query(None),
    Annee: Optional[int] = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(GrandLivre)
    
    if SIREN:
        query = query.filter(GrandLivre.SIREN == SIREN)
    if CompteNum:
        query = query.filter(GrandLivre.CompteNum == CompteNum)
    if Annee:
        query = query.filter(GrandLivre.Annee == Annee)
    
    grand_livre_entries = query.all()
    return grand_livre_entries

@app.get("/journal_general", response_model=List[JournalGeneralResponse])
def get_journal_general(
    SIREN: Optional[str] = Query(None),
    EcritureNum: Optional[str] = Query(None),
    Annee: Optional[int] = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(JournalGeneral)
    
    if SIREN:
        query = query.filter(JournalGeneral.SIREN == SIREN)
    if EcritureNum:
        query = query.filter(JournalGeneral.EcritureNum == EcritureNum)
    if Annee:
        query = query.filter(JournalGeneral.Annee == Annee)
    
    journal_general_entries = query.all()
    return journal_general_entries   

@app.get("/bilan-structure", response_model=dict)
def get_bilan(siren: str, annee: Optional[int] = None, db: Session = Depends(get_db)) -> Dict:
    """
    Récupérer le bilan sous une forme structurée avec filtres sur l'année et le SIREN,
    incluant les montants de l'année précédente (Montant_n_1).
    """
    try:
        # Construire la requête de base
        query = db.query(Bilan).filter(Bilan.SIREN == siren)
        if annee:
            query = query.filter(Bilan.Annee == annee)

        # Récupérer les données pour l'année spécifiée
        bilans = query.all()
        if not bilans:
            raise HTTPException(status_code=404, detail="Aucun bilan trouvé pour les critères spécifiés.")

        # Récupérer les montants de l'année précédente si une année est spécifiée
        previous_year_data = {}
        if annee:
            previous_year = annee - 1
            previous_query = db.query(Bilan).filter(Bilan.SIREN == siren, Bilan.Annee == previous_year)
            previous_bilans = previous_query.all()

            # Organiser les données de l'année précédente par catégorie et sous-catégorie
            for bilan in previous_bilans:
                key = (bilan.CategoriePrincipale, bilan.SousCategoriePrincipale, bilan.SousCategorieSecondaire, bilan.Type)
                previous_year_data[key] = bilan.Montant_n_1

        # Structure hiérarchique du bilan
        bilan_structure = {"categories": []}

        # Initialiser les catégories Actifs et Passifs
        categories = {
            "Actifs": {},
            "Passifs": {}
        }

        # Totaux des montants pour Actifs et Passifs (actuels et Montant_n_1)
        total_actifs = 0
        total_passifs = 0
        total_actifs_previous = 0
        total_passifs_previous = 0

        # Parcourir les données et organiser par catégories et sous-catégories
        for bilan in bilans:
            category_type = "Actifs" if bilan.Type == "Actif" else "Passifs"
            principal_category_name = bilan.CategoriePrincipale
            subcategory_name = bilan.SousCategoriePrincipale
            item_name = bilan.SousCategorieSecondaire
            montant = bilan.Montant

            # Prendre la valeur absolue pour les passifs
            if category_type == "Passifs":
                montant = abs(montant)

            # Récupérer le montant de l'année précédente
            key = (bilan.CategoriePrincipale, bilan.SousCategoriePrincipale, bilan.SousCategorieSecondaire, bilan.Type)
            montant_precedent = previous_year_data.get(key, 0)

            # Ajouter la catégorie principale si elle n'existe pas
            if principal_category_name not in categories[category_type]:
                categories[category_type][principal_category_name] = {}

            # Ajouter la sous-catégorie si elle n'existe pas
            if subcategory_name not in categories[category_type][principal_category_name]:
                categories[category_type][principal_category_name][subcategory_name] = []

            # Ajouter l'item à la sous-catégorie
            categories[category_type][principal_category_name][subcategory_name].append({
                "name": item_name,
                "montant": montant,
                "montant_n_1": montant_precedent
            })

            # Ajouter au total des montants
            if category_type == "Actifs":
                total_actifs += montant
                total_actifs_previous += montant_precedent
            else:
                total_passifs += montant
                total_passifs_previous += montant_precedent

        # Convertir les catégories en structure JSON
        for category_type, principal_categories in categories.items():
            category_data = {
                "type": category_type,
                "principal_categories": []
            }
            for principal_category_name, subcategories in principal_categories.items():
                principal_category_data = {
                    "name": principal_category_name,
                    "subcategories": []
                }
                for subcategory_name, items in subcategories.items():
                    principal_category_data["subcategories"].append({
                        "name": subcategory_name,
                        "items": items
                    })

                category_data["principal_categories"].append(principal_category_data)

            # Ajouter le total pour chaque type de catégorie
            if category_type == "Actifs":
                category_data["total"] = {
                    "current": total_actifs,
                    "previous": total_actifs_previous
                }
            elif category_type == "Passifs":
                category_data["total"] = {
                    "current": total_passifs,
                    "previous": total_passifs_previous
                }

            bilan_structure["categories"].append(category_data)

        return bilan_structure

    except HTTPException as http_exc:
        raise http_exc
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors de la récupération du bilan structuré : {e}")


@app.get("/etat-resultats", response_model=dict)
def get_etat_resultats(siren: str, annee: Optional[int] = None, db: Session = Depends(get_db)) -> Dict:
    """
    Récupérer l'état des résultats sous une forme structurée avec filtres sur l'année et le SIREN.
    Inclut des calculs de résultat d'exploitation, financier, courant avant impôts, exceptionnel,
    total des produits et total des charges. Retourne 0 si aucune donnée n'est disponible.
    """
    try:
        # Construire la requête de base
        query = db.query(EtatsResultats).filter(EtatsResultats.SIREN == siren)
        if annee:
            query = query.filter(EtatsResultats.Annee == annee)

        # Récupérer les données
        resultats = query.all()

        # Si aucune donnée trouvée, retourner 0 pour tous les calculs
        if not resultats:
            return {
                "categories": [],
                "calculs": {
                    "resultat_exploitation": 0,
                    "resultat_financier": 0,
                    "resultat_courant_avant_impots": 0,
                    "resultat_exceptionnel": 0,
                    "total_produits": 0,
                    "total_charges": 0
                }
            }

        # Structure hiérarchique de l'état des résultats
        etat_resultats_structure = {"categories": [], "calculs": {}}

        # Créer un dictionnaire pour les catégories trouvées dans les données
        categories = {}

        # Totaux pour chaque catégorie
        totaux = {}

        # Parcourir les données et organiser par catégories et sous-catégories
        for resultat in resultats:
            category_type = resultat.CategoriePrincipale
            subcategory_name = resultat.SousCategoriePrincipale
            item_name = resultat.CompteDescription
            montant = resultat.Montant

            # Ignorer les catégories "Inconnu"
            if category_type == "Inconnu":
                continue

            # Ajouter la catégorie si elle n'existe pas encore
            if category_type not in categories:
                categories[category_type] = {}
                totaux[category_type] = 0  # Initialiser le total pour cette catégorie

            # Ajouter la sous-catégorie si elle n'existe pas
            if subcategory_name not in categories[category_type]:
                categories[category_type][subcategory_name] = []

            # Ajouter l'item à la sous-catégorie
            categories[category_type][subcategory_name].append({
                "name": item_name,
                "montant": montant
            })

            # Ajouter au total de la catégorie
            totaux[category_type] += montant

        # Convertir les catégories en structure JSON
        for category_type, subcategories in categories.items():
            category_data = {
                "type": category_type,
                "subcategories": []
            }
            for subcategory_name, items in subcategories.items():
                category_data["subcategories"].append({
                    "name": subcategory_name,
                    "items": items
                })

            # Ajouter le total pour chaque catégorie
            category_data["total"] = totaux[category_type]

            etat_resultats_structure["categories"].append(category_data)

        # Calculer les résultats demandés
        produits_exploitation = totaux.get("Produits d'exploitation", 0)
        charges_exploitation = totaux.get("Charges d'exploitation", 0)

        revenus_financiers = totaux.get("Revenus financiers", 0)
        charges_financiers = totaux.get("Charges financiers", 0)

        produits_exceptionnel = totaux.get("Produits exceptionnel", 0)
        charges_exceptionnel = totaux.get("Charges exceptionnel", 0)

        benefice_attribue = totaux.get("Bénéfice attribué ou perte transférée", 0)
        perte_supportee = totaux.get("Perte supportée ou bénéfice transféré", 0)

        participations_salaries = totaux.get("Participations des salariés aux résultats de l'entreprise", 0)
        impots_benefices = totaux.get("Impôts sur les bénéfices", 0)

        # Calculs spécifiques
        resultat_exploitation = produits_exploitation - charges_exploitation
        resultat_financier = revenus_financiers - charges_financiers
        resultat_courant_avant_impots = (
            resultat_exploitation + resultat_financier + (benefice_attribue - perte_supportee)
        )
        resultat_exceptionnel = produits_exceptionnel - charges_exceptionnel

        total_produits = (
            produits_exploitation + benefice_attribue + revenus_financiers + produits_exceptionnel
        )
        total_charges = (
            charges_exploitation + perte_supportee + charges_financiers + participations_salaries + impots_benefices
        )

        # Ajouter les calculs au résultat
        etat_resultats_structure["calculs"] = {
            "resultat_exploitation": resultat_exploitation,
            "resultat_financier": resultat_financier,
            "resultat_courant_avant_impots": resultat_courant_avant_impots,
            "resultat_exceptionnel": resultat_exceptionnel,
            "total_produits": total_produits,
            "total_charges": total_charges
        }

        return etat_resultats_structure

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur interne : {str(e)}")



# Route pour récupérer tous les paramètres de bilan
@app.get("/bilan-parametres/", response_model=list[BilanParametres])
def read_bilan_parametres(db: Session = Depends(get_db)):
    return crud.get_bilan_parametres(db)

# Route pour récupérer un paramètre de bilan par ID
@app.get("/bilan-parametres/{parametre_id}", response_model=BilanParametres)
def read_bilan_parametre(parametre_id: int, db: Session = Depends(get_db)):
    db_parametre = crud.get_bilan_parametre(db, parametre_id)
    if not db_parametre:
        raise HTTPException(status_code=404, detail="Paramètre non trouvé")
    return db_parametre

# Route pour créer un nouveau paramètre de bilan
@app.post("/bilan-parametres/", response_model=BilanParametres)
def create_bilan_parametre(parametre: BilanParametresCreate, db: Session = Depends(get_db)):
    return crud.create_bilan_parametre(db, parametre)

# Route pour mettre à jour un paramètre de bilan existant
@app.put("/bilan-parametres/{parametre_id}", response_model=BilanParametres)
def update_bilan_parametre(parametre_id: int, parametre: BilanParametresCreate, db: Session = Depends(get_db)):
    db_parametre = crud.update_bilan_parametre(db, parametre_id, parametre)
    if not db_parametre:
        raise HTTPException(status_code=404, detail="Paramètre non trouvé")
    return db_parametre

# Route pour supprimer un paramètre de bilan
@app.delete("/bilan-parametres/{parametre_id}")
def delete_bilan_parametre(parametre_id: int, db: Session = Depends(get_db)):
    db_parametre = crud.delete_bilan_parametre(db, parametre_id)
    if not db_parametre:
        raise HTTPException(status_code=404, detail="Paramètre non trouvé")
    return {"message": "Paramètre supprimé avec succès"}





# Lancer l'application avec Uvicorn
if __name__ == '__main__':
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)