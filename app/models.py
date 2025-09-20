from pydantic import BaseModel
from sqlalchemy.orm import declarative_base  # Utilisez cette importation au lieu de declarative_base() directement
from sqlalchemy import Column, Integer, String, Float, Date, create_engine, Text, DateTime, DECIMAL, func
from sqlalchemy.orm import sessionmaker
import pyodbc as odbc
from sqlalchemy import UniqueConstraint

# Correctly formatted DATABASE_URL for SQLAlchemy with SQL Server
DRIVER_NAME = "ODBC Driver 17 for SQL Server"  # Ensure the correct driver is installed
SERVER_NAME = "DESKTOP-IUV082G"  # Double backslash for escaping
DATABASE_NAME = "COEXPERT"
DATABASE_URL = f"mssql+pyodbc://{SERVER_NAME}/{DATABASE_NAME}?driver={DRIVER_NAME}"

#conn = odbc.connect(f"DRIVER={DRIVER_NAME};SERVER={SERVER_NAME};DATABASE={DATABASE_NAME};Trusted_Connection=yes;")

#print(conn)

# Créer le moteur SQLAlchemy
engine = create_engine(DATABASE_URL, echo=True)

# Créer une session locale
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Déclarer la base pour les modèles
Base = declarative_base()

# Définir le modèle EcrituresFEC
class EcrituresFEC(Base):
    __tablename__ = "Ecriturefec"
    ID = Column(Integer, primary_key=True, index=True)
    SIREN = Column(String, nullable=False)
    Annee = Column(Integer, nullable=False)
    JournalCode = Column(String, nullable=False)
    JournalLib = Column(String, nullable=False)
    EcritureNum = Column(String, nullable=False)
    EcritureDate = Column(Date, nullable=False)
    CompteNum = Column(String, nullable=False)
    CompteLib = Column(String, nullable=True)
    CompAuxNum = Column(String, nullable=True)
    CompAuxLib = Column(String, nullable=True)
    PieceRef = Column(String, nullable=True)
    PieceDate = Column(Date, nullable=True)
    EcritureLib = Column(String, nullable=True)
    Debit = Column(Float, nullable=True)
    Credit = Column(Float, nullable=True)
    EcritureLet = Column(String, nullable=True)
    DateLet = Column(Date, nullable=True)
    ValidDate = Column(Date, nullable=True)
    Montantdevise = Column(Float, nullable=True)
    Idevise = Column(String, nullable=True)

Base.metadata.create_all(bind=engine)

class Balance(Base):
    __tablename__ = "Balance"
    Id = Column(Integer, primary_key=True, index=True)
    SIREN = Column(String, nullable=False)
    CompteNum = Column(String, nullable=False)
    CompteLib = Column(String, nullable=True)
    SommeDebit = Column(Float, nullable=True)
    SommeCredit = Column(Float, nullable=True)
    Solde = Column(Float, nullable=True)
    Annee = Column(Integer, nullable=False)
    # Colonnes pour l'année précédente
    SommeDebitPrec = Column(Float, nullable=True)
    SommeCreditPrec = Column(Float, nullable=True)
    SoldePrec = Column(Float, nullable=True)

Base.metadata.create_all(bind=engine)

class BalanceAux(Base):
    __tablename__ = "BalanceAuxiliaire"
    Id = Column(Integer, primary_key=True, index=True)
    SIREN = Column(String, nullable=False)
    CompAuxNum = Column(String, nullable=False)
    CompAuxLib = Column(String, nullable=True)
    SommeDebit = Column(Float, nullable=True)
    SommeCredit = Column(Float, nullable=True)
    Solde = Column(Float, nullable=True)
    Annee = Column(Integer, nullable=False)
    # Colonnes pour l'année précédente
    SommeDebitPrec = Column(Float, nullable=True)
    SommeCreditPrec = Column(Float, nullable=True)
    SoldePrec = Column(Float, nullable=True)

Base.metadata.create_all(bind=engine)

class GrandLivre(Base):
    __tablename__ = "GrandLivre"
    Id = Column(Integer, primary_key=True, index=True)
    SIREN = Column(String, nullable=False)
    EcritureDate = Column(Date, nullable=False)
    JournalCode = Column(String, nullable=False)
    EcritureNum = Column(String, nullable=False)
    CompteNum = Column(String, nullable=False)
    PieceRef = Column(String, nullable=True)
    CompteLib = Column(String, nullable=True)
    EcritureLib = Column(String, nullable=True)
    SommeDebit = Column(Float, nullable=True)
    SommeCredit = Column(Float, nullable=True)
    Solde = Column(Float, nullable=True)
    Annee = Column(Integer, nullable=False)

Base.metadata.create_all(bind=engine)

class JournalGeneral(Base):
    __tablename__ = "JournalGeneral"
    Id = Column(Integer, primary_key=True, index=True)
    SIREN = Column(String, nullable=False)
    EcritureDate = Column(Date, nullable=False)
    JournalCode = Column(String, nullable=False)
    EcritureNum = Column(String, nullable=False)
    CompteNum = Column(String, nullable=False)
    PieceRef = Column(String, nullable=True)
    CompteLib = Column(String, nullable=True)
    EcritureLib = Column(String, nullable=True)
    SommeDebit = Column(Float, nullable=True)
    SommeCredit = Column(Float, nullable=True)
    EcritureLet = Column(String, nullable=True)
    ValidDate = Column(Date, nullable=True)
    Montantdevise = Column(Float, nullable=True)
    Idevise = Column(String, nullable=True)
    Annee = Column(Integer, nullable=False)

Base.metadata.create_all(bind=engine)

class Bilan(Base):
    """
    Modèle SQLAlchemy pour la table 'bilan' avec les champs pour les catégories, SIREN, et année fiscale.
    """
    __tablename__ = "bilan"
    
    ID = Column(Integer, primary_key=True, autoincrement=True)  # Identifiant unique auto-incrémenté
    Type = Column(String(10), nullable=False)  # "Actif" ou "Passif"
    CategoriePrincipale = Column(String(255), nullable=False)  # Catégorie principale (ex. "Actifs Immobilisés", "Capitaux Propres")
    SousCategoriePrincipale = Column(String(255), nullable=False)  # Sous-catégorie principale (ex. "Capital", "Réserves")
    SousCategorieSecondaire = Column(String(255), nullable=False)  # Sous-catégorie secondaire (ex. "Capital souscrit non appelé", "Autres réserves")
    CompteNum = Column(String(50), nullable=False)  # Numéro de compte associé (ex. "101*", "411*")
    CompteDescription = Column(Text, nullable=True)  # Description détaillée du compte
    Montant = Column(DECIMAL(18, 2), nullable=False, default=0)  # Montant associé (débit ou crédit)
    SIREN = Column(String(9), nullable=False)  # Numéro SIREN extrait du fichier FEC
    Annee = Column(Integer, nullable=False)  # Année fiscale extraite du fichier FEC
    DateCreation = Column(DateTime, default=func.now())  # Date de création de l'enregistrement  
    Montant_n_1 = Column(DECIMAL(18, 2), nullable=True, default=0)  # Montant de l'année précédente  

Base.metadata.create_all(bind=engine)

class EtatsResultats(Base):
    __tablename__ = "etats_resultats"

    ID = Column(Integer, primary_key=True, autoincrement=True)
    CategoriePrincipale = Column(String(255), nullable=False)
    SousCategoriePrincipale = Column(String(255), nullable=False)
    CompteNum = Column(String(50), nullable=False)
    CompteDescription = Column(String(255), nullable=True)
    Montant = Column(Float, nullable=False)
    SIREN = Column(String(9), nullable=False)
    Annee = Column(Integer, nullable=False)

Base.metadata.create_all(bind=engine)

class ProcessedFiles(Base):
    __tablename__ = "processed_files"
    
    id = Column(Integer, primary_key=True, index=True)
    siren = Column(String(9), nullable=False)
    year = Column(Integer, nullable=False)
    file_hash = Column(String(64), nullable=False, unique=True)  # Corrigé ici
    processed_date = Column(Date, nullable=False)

    __table_args__ = (
        UniqueConstraint('siren', 'year', name='_siren_year_uc'),
    )
   

Base.metadata.create_all(bind=engine)


class BilanParametres(Base):
    __tablename__ = "bilan_parametres"

    id = Column(Integer, primary_key=True, index=True)
    code_range = Column(String(50), unique=True, index=True, nullable=False)  # Fix ici
    category = Column(String(100), nullable=False)
    main_subcategory = Column(String(100), nullable=False)
    secondary_subcategory = Column(String(100), nullable=True)
   

Base.metadata.create_all(bind=engine)