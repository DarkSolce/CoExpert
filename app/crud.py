from sqlalchemy.orm import Session
from models import BilanParametres
from schemas import BilanParametresCreate

# Fonction pour récupérer tous les paramètres de bilan
def get_bilan_parametres(db: Session):
    return db.query(BilanParametres).all()

# Fonction pour récupérer un paramètre de bilan par ID
def get_bilan_parametre(db: Session, parametre_id: int):
    return db.query(BilanParametres).filter(BilanParametres.id == parametre_id).first()

# Fonction pour créer un nouveau paramètre de bilan
def create_bilan_parametre(db: Session, parametre: BilanParametresCreate):
    db_parametre = BilanParametres(**parametre.dict())
    db.add(db_parametre)
    db.commit()
    db.refresh(db_parametre)
    return db_parametre

# Fonction pour mettre à jour un paramètre de bilan existant
def update_bilan_parametre(db: Session, parametre_id: int, parametre: BilanParametresCreate):
    db_parametre = db.query(BilanParametres).filter(BilanParametres.id == parametre_id).first()
    if db_parametre:
        for key, value in parametre.dict().items():
            setattr(db_parametre, key, value)
        db.commit()
        db.refresh(db_parametre)
    return db_parametre

# Fonction pour supprimer un paramètre de bilan
def delete_bilan_parametre(db: Session, parametre_id: int):
    db_parametre = db.query(BilanParametres).filter(BilanParametres.id == parametre_id).first()
    if db_parametre:
        db.delete(db_parametre)
        db.commit()
    return db_parametre