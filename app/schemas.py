from pydantic import BaseModel, Field, ConfigDict
from datetime import date
from typing import Optional



class EcrituresFECResponse(BaseModel):
    ID: int
    SIREN: str
    JournalCode: str
    JournalLib: str
    EcritureNum: str
    EcritureDate: date
    CompteNum: str
    CompteLib: str
    CompAuxNum: Optional[str] = None
    CompAuxLib: Optional[str] = None
    PieceRef: str
    PieceDate: Optional[date] = None
    EcritureLib: str
    Debit: float
    Credit: float
    EcritureLet: Optional[str] = None
    DateLet: Optional[date] = None
    ValidDate: Optional[date] = None
    Montantdevise: Optional[float] = None
    Idevise: Optional[str] = None

    model_config = ConfigDict(from_attributes=True, arbitrary_types_allowed=True)

class BalanceResponse(BaseModel):
    Id: int
    SIREN: str
    CompteNum: str
    CompteLib: str
    SommeDebit: float
    SommeCredit: float
    Solde: float
    Annee: int
    SommeDebitPrec: Optional[float]  # Nouvelle colonne pour le Débit de l'année précédente
    SommeCreditPrec: Optional[float]  # Nouvelle colonne pour le Crédit de l'année précédente
    SoldePrec: Optional[float]  # Nouvelle colonne pour le Solde de l'année précédente

    model_config = ConfigDict(from_attributes=True, arbitrary_types_allowed=True)


class BalanceAuxResponse(BaseModel):
    Id: int
    SIREN: str
    CompAuxNum: str
    CompAuxLib: str
    SommeDebit: float
    SommeCredit: float
    Solde: float
    Annee: int
    SommeDebitPrec: Optional[float]  # Nouvelle colonne pour le Débit de l'année précédente
    SommeCreditPrec: Optional[float]  # Nouvelle colonne pour le Crédit de l'année précédente
    SoldePrec: Optional[float]  # Nouvelle colonne pour le Solde de l'année précédente

    model_config = ConfigDict(from_attributes=True, arbitrary_types_allowed=True)


class GrandLivreResponse(BaseModel):
    Id: int
    SIREN: str
    EcritureDate: date
    JournalCode: str
    EcritureNum: str
    CompteNum: str
    PieceRef: str
    CompteLib: str
    EcritureLib: str
    SommeDebit: float
    SommeCredit: float
    Solde: float
    Annee: int

    model_config = ConfigDict(from_attributes=True, arbitrary_types_allowed=True)  

class JournalGeneralResponse(BaseModel):
    Id: int
    SIREN: str
    EcritureDate: date
    JournalCode: str
    EcritureNum: str
    CompteNum: str
    PieceRef: str
    CompteLib: str
    EcritureLib: str
    SommeDebit: float
    SommeCredit: float
    EcritureLet: Optional[str] = None
    ValidDate: Optional[date] = None
    Montantdevise: Optional[float] = None
    Idevise: Optional[str] = None
    Annee: int

    model_config = ConfigDict(from_attributes=True, arbitrary_types_allowed=True)    



class BilanResponse(BaseModel):
    ID: int
    SIREN: str
    Type: str
    CategoriePrincipale: str
    SousCategoriePrincipale: str
    SousCategorieSecondaire: Optional[str] = None
    CompteNum: int
    CompteDescription: Optional[str] = None
    Montant: float
    Annee: int

    model_config = ConfigDict(from_attributes=True, arbitrary_types_allowed=True)    

class EtatsResultatsResponse(BaseModel):
    ID: int
    SIREN: str
    CategoriePrincipale: str
    SousCategoriePrincipale: str
    CompteNum: int
    CompteDescription: Optional[str] = None
    Montant: float
    Annee: int
    Montant_n_1: Optional[float]  # Montant de l'année précédente

    model_config = ConfigDict(from_attributes=True, arbitrary_types_allowed=True)      



class BilanParametresBase(BaseModel):
    code_range: str
    category: str
    main_subcategory: str
    secondary_subcategory: str | None = None

class BilanParametresCreate(BilanParametresBase):
    pass

class BilanParametres(BilanParametresBase):
    id: int

    class Config:
        orm_mode = True