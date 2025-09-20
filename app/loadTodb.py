import re
import datetime
from sqlalchemy.orm import Session 
import pandas as pd
from models import EcrituresFEC, Balance, BalanceAux, GrandLivre, JournalGeneral, Bilan, EtatsResultats
from sqlalchemy import func
from io import StringIO
from services import validate_fec_file
from mapping import MAPPING, RESULT_MAPPING
from models import BilanParametres




def extract_siren_from_filename(filename: str) -> str:
    match = re.match(r'^(\d{9})', filename)
    if match:
        return match.group(1)
    else:
        raise ValueError("Le nom du fichier ne commence pas par un numéro de SIREN valide.")

def validate_fec_file(filename: str, content: bytes, plan_comptable: str, type_revenus: str) -> dict:
    # Implémentez la logique de validation du fichier ici
    # Cette fonction devrait retourner un dictionnaire avec le statut de la validation
    # Exemple de réponse
    return {"status": "success"}

def convert_to_float(value):
    try:
        if value is not None and value != '':
            return float(str(value).replace(',', '.'))
    except ValueError:
        pass
    return None

def convert_to_date(value):
    try:
        if value is not None and value != '':
            return datetime.datetime.strptime(str(value), '%Y%m%d').date()
    except ValueError:
        pass
    return None

def load_fec_to_db(file_path: str, db: Session, siren: str):
    encodings = ['utf-8', 'ISO-8859-15', 'cp500']
    content_str = None

    print(f"Numéro SIREN extrait : {siren}")

    for encoding in encodings:
        try:
            with open(file_path, "r", encoding=encoding) as file:
                content_str = file.read()
            break
        except UnicodeDecodeError:
            continue

    if content_str is None:
        raise ValueError("Impossible de lire le fichier avec les encodages pris en charge (utf-8, ISO-8859-15, cp500).")

    content_str = content_str.replace('\r\n', '\n').replace('\r', '\n')
    lines = content_str.splitlines()

    if len(lines) < 2:
        raise ValueError("Le fichier est vide ou ne contient pas suffisamment de lignes.")

    header = lines[0]
    if '|' in header:
        separator = '|'
    elif '\t' in header:
        separator = '\t'
    else:
        raise ValueError("Le fichier ne contient pas de séparateur valide ('|' ou tabulation).")

    data = StringIO(content_str)
    df = pd.read_csv(data, sep=separator, skip_blank_lines=True)

    # Spécifiez une méthode de remplissage ou une valeur
    df = df.fillna(value='')

    df['Debit'] = df['Debit'].apply(convert_to_float)
    df['Credit'] = df['Credit'].apply(convert_to_float)
    df['Montantdevise'] = df['Montantdevise'].apply(convert_to_float)
    df['EcritureDate'] = df['EcritureDate'].apply(convert_to_date)
    df['PieceDate'] = df['PieceDate'].apply(convert_to_date)
    df['DateLet'] = df['DateLet'].apply(convert_to_date)
    df['ValidDate'] = df['ValidDate'].apply(convert_to_date)


    df['Annee'] = df['EcritureDate'].apply(lambda date: date.year if date else None)

    
    if df['Annee'].isna().all():
        raise ValueError("Le fichier ne contient pas de dates valides.")

    # Extraire l'année de la date d'écriture
    year = int(df['Annee'].dropna().iloc[0])

    

    for _, row in df.iterrows():
            ecriture = EcrituresFEC(
                SIREN=siren,
                JournalCode=row["JournalCode"],
                JournalLib=row["JournalLib"], 
                EcritureNum=row["EcritureNum"],
                EcritureDate=row["EcritureDate"],
                CompteNum=row["CompteNum"],
                CompteLib=row["CompteLib"],
                CompAuxNum=row.get("CompAuxNum"),
                CompAuxLib=row.get("CompAuxLib"),
                PieceRef=row["PieceRef"],
                PieceDate=row["PieceDate"],
                EcritureLib=row["EcritureLib"],
                Debit=row.get("Debit"),
                Credit=row.get("Credit"),
                EcritureLet=row.get("EcritureLet"), 
                DateLet=row.get("DateLet"),
                ValidDate=row.get("ValidDate"),
                Montantdevise=row.get("Montantdevise"),
                Idevise=row.get("Idevise"),
                Annee=row.get("Annee")
            )
            db.add(ecriture)
            db.commit()
            print("Données insérées dans la base de données")



def load_to_balance_table(db: Session, file_path: str, siren: str):
    encodings = ['utf-8', 'ISO-8859-15', 'cp500']
    content_str = None

    print(f"Numéro SIREN extrait : {siren}")

    for encoding in encodings:
        try:
            with open(file_path, "r", encoding=encoding) as file:
                content_str = file.read()
            break
        except UnicodeDecodeError:
            continue

    if content_str is None:
        raise ValueError("Impossible de lire le fichier avec les encodages pris en charge (utf-8, ISO-8859-15, cp500).")

    content_str = content_str.replace('\r\n', '\n').replace('\r', '\n')
    lines = content_str.splitlines()

    if len(lines) < 2:
        raise ValueError("Le fichier est vide ou ne contient pas suffisamment de lignes.")

    header = lines[0]
    if '|' in header:
        separator = '|'
    elif '\t' in header:
        separator = '\t'
    else:
        raise ValueError("Le fichier ne contient pas de séparateur valide ('|' ou tabulation).")

    data = StringIO(content_str)
    df = pd.read_csv(data, sep=separator, skip_blank_lines=True)

    # Remplir les valeurs manquantes
    df = df.fillna(value='')

    df['Debit'] = df['Debit'].apply(convert_to_float)
    df['Credit'] = df['Credit'].apply(convert_to_float)
    df['EcritureDate'] = df['EcritureDate'].apply(convert_to_date)

    # Extraire l'année de la date d'écriture
    df['Annee'] = df['EcritureDate'].apply(lambda date: date.year if date else None)

    if df['Annee'].isna().all():
        raise ValueError("Le fichier ne contient pas de dates valides.")

    # Déterminer l'année et l'année précédente
    year = int(df['Annee'].dropna().iloc[0])
    previous_year = year - 1

    # Calculer la somme des débits et des crédits par compte
    grouped_df = df.groupby('CompteNum').agg(SommeDebit=('Debit', 'sum'), SommeCredit=('Credit', 'sum')).reset_index()

    # Calculer le solde par compte
    grouped_df['Solde'] = grouped_df['SommeDebit'] - grouped_df['SommeCredit']

    # Ajouter les données de l'année précédente depuis la base de données
    previous_year_data = db.query(
        Balance.CompteNum,
        func.sum(Balance.SommeDebit).label("PreviousDebit"),
        func.sum(Balance.SommeCredit).label("PreviousCredit"),
        func.sum(Balance.Solde).label("PreviousSolde")
    ).filter(
        Balance.Annee == previous_year,
        Balance.SIREN == siren
    ).group_by(Balance.CompteNum).all()

    # Convertir les données de l'année précédente en DataFrame
    previous_year_df = pd.DataFrame(previous_year_data, columns=['CompteNum', 'PreviousDebit', 'PreviousCredit', 'PreviousSolde'])

    # Joindre les données de l'année précédente avec le DataFrame principal
    grouped_df = pd.merge(grouped_df, previous_year_df, on='CompteNum', how='left')

    # Remplir les valeurs manquantes avec 0
    grouped_df[['PreviousDebit', 'PreviousCredit', 'PreviousSolde']] = grouped_df[['PreviousDebit', 'PreviousCredit', 'PreviousSolde']].fillna(0)

    # Fusionner les résultats dans le DataFrame original
    df = pd.merge(df, grouped_df, on='CompteNum', suffixes=('', '_total'))

    # Trier les données par CompteNum
    df = df.sort_values(by=['CompteNum'])

    # Supprimer les doublons pour ne garder qu'une seule ligne par CompteNum
    df = df.drop_duplicates(subset=['CompteNum'])

    print(f"Nombre total de lignes à insérer: {len(df)}")

    # Insérer les données dans la table Balance
    for _, row in df.iterrows():
        balance_entry = Balance(
            SIREN=siren,
            CompteNum=row["CompteNum"],
            CompteLib=row["CompteLib"],
            SommeDebit=row.get("SommeDebit"),
            SommeCredit=row.get("SommeCredit"),
            Solde=row.get("Solde"),
            Annee=row.get("Annee"),
            # Ajouter les données de l'année précédente
            SommeDebitPrec=row.get("PreviousDebit"),
            SommeCreditPrec=row.get("PreviousCredit"),
            SoldePrec=row.get("PreviousSolde")
        )
        db.add(balance_entry)

    db.commit()  # Commit après l'insertion de toutes les lignes
    print("Toutes les données ont été insérées dans la table Balance.")
        


def load_to_balance_aux(db: Session, file_path: str, siren: str):
    encodings = ['utf-8', 'ISO-8859-15', 'cp500']
    content_str = None

    print(f"Numéro SIREN extrait : {siren}")

    for encoding in encodings:
        try:
            with open(file_path, "r", encoding=encoding) as file:
                content_str = file.read()
            break
        except UnicodeDecodeError:
            continue

    if content_str is None:
        raise ValueError("Impossible de lire le fichier avec les encodages pris en charge (utf-8, ISO-8859-15, cp500).")

    content_str = content_str.replace('\r\n', '\n').replace('\r', '\n')
    lines = content_str.splitlines()

    if len(lines) < 2:
        raise ValueError("Le fichier est vide ou ne contient pas suffisamment de lignes.")

    header = lines[0]
    if '|' in header:
        separator = '|'
    elif '\t' in header:
        separator = '\t'
    else:
        raise ValueError("Le fichier ne contient pas de séparateur valide ('|' ou tabulation).")

    data = StringIO(content_str)
    df = pd.read_csv(data, sep=separator, skip_blank_lines=True)

    # Spécifiez une méthode de remplissage ou une valeur
    df = df.fillna(value='')

    df['Debit'] = df['Debit'].apply(convert_to_float)
    df['Credit'] = df['Credit'].apply(convert_to_float)
    df['EcritureDate'] = df['EcritureDate'].apply(convert_to_date)

    # Extraire l'année de la date d'écriture
    df['Annee'] = df['EcritureDate'].apply(lambda date: date.year if date else None)

    if df['Annee'].isna().all():
        raise ValueError("Le fichier ne contient pas de dates valides.")

    # Extraire l'année de la date d'écriture
    year = int(df['Annee'].dropna().iloc[0])
    previous_year = year - 1

    # Calculer la somme des débits et des crédits par CompAuxNum
    grouped_df = df.groupby('CompAuxNum').agg(SommeDebit=('Debit', 'sum'), SommeCredit=('Credit', 'sum')).reset_index()

    # Calculer le solde par CompAuxNum
    grouped_df['Solde'] = grouped_df['SommeDebit'] - grouped_df['SommeCredit']

    # Ajouter les données de l'année précédente depuis la base de données
    previous_year_data = db.query(
        BalanceAux.CompAuxNum,
        func.sum(BalanceAux.SommeDebit).label("PreviousDebit"),
        func.sum(BalanceAux.SommeCredit).label("PreviousCredit"),
        func.sum(BalanceAux.Solde).label("PreviousSolde")
    ).filter(
        BalanceAux.Annee == previous_year,
        BalanceAux.SIREN == siren
    ).group_by(BalanceAux.CompAuxNum).all()

    # Convertir les données de l'année précédente en DataFrame
    previous_year_df = pd.DataFrame(previous_year_data, columns=['CompAuxNum', 'PreviousDebit', 'PreviousCredit', 'PreviousSolde'])

    # Joindre les données de l'année précédente avec le DataFrame principal
    grouped_df = pd.merge(grouped_df, previous_year_df, on='CompAuxNum', how='left')

    # Remplir les valeurs manquantes avec 0
    grouped_df[['PreviousDebit', 'PreviousCredit', 'PreviousSolde']] = grouped_df[['PreviousDebit', 'PreviousCredit', 'PreviousSolde']].fillna(0)

    # Fusionner les résultats dans le DataFrame original
    df = pd.merge(df, grouped_df, on='CompAuxNum', suffixes=('', '_total'))

    # Trier les données par CompAuxNum
    df = df.sort_values(by=['CompAuxNum'])

    # Supprimer les doublons pour ne garder qu'une seule ligne par CompAuxNum
    df = df.drop_duplicates(subset=['CompAuxNum'])

    # Filtrer les lignes où CompAuxNum est vide ou null
    df = df[df['CompAuxNum'].notna() & (df['CompAuxNum'] != '')]

    # Insérer les données dans la table BalanceAux
    for _, row in df.iterrows():
        balance_entry = BalanceAux(
            SIREN=siren,
            CompAuxNum=row["CompAuxNum"],
            CompAuxLib=row["CompAuxLib"],
            SommeDebit=row.get("SommeDebit"),
            SommeCredit=row.get("SommeCredit"),
            Solde=row.get("Solde"),
            Annee=row.get("Annee"),
            # Ajouter les données de l'année précédente
            SommeDebitPrec=row.get("PreviousDebit"),
            SommeCreditPrec=row.get("PreviousCredit"),
            SoldePrec=row.get("PreviousSolde")
        )
        db.add(balance_entry)
        db.commit()
        print("Données insérées dans la base de données")


def load_to_grand_livre(file_path: str, db: Session, siren: str):
    """
    Charger un fichier dans le Grand Livre et trier les lignes par EcritureDate.
    """
    encodings = ['utf-8', 'ISO-8859-15', 'cp500']
    content_str = None

    print(f"Numéro SIREN extrait : {siren}")

    # Essayer différents encodages pour lire le fichier
    for encoding in encodings:
        try:
            with open(file_path, "r", encoding=encoding) as file:
                content_str = file.read()
            break
        except UnicodeDecodeError:
            continue

    if content_str is None:
        raise ValueError("Impossible de lire le fichier avec les encodages pris en charge (utf-8, ISO-8859-15, cp500).")

    # Normaliser les sauts de ligne
    content_str = content_str.replace('\r\n', '\n').replace('\r', '\n')
    lines = content_str.splitlines()

    if len(lines) < 2:
        raise ValueError("Le fichier est vide ou ne contient pas suffisamment de lignes.")

    # Déterminer le séparateur
    header = lines[0]
    if '|' in header:
        separator = '|'
    elif '\t' in header:
        separator = '\t'
    else:
        raise ValueError("Le fichier ne contient pas de séparateur valide ('|' ou tabulation).")

    # Charger les données dans un DataFrame Pandas
    data = StringIO(content_str)
    df = pd.read_csv(data, sep=separator, skip_blank_lines=True)

    # Remplir les valeurs manquantes
    df = df.fillna(value='')

    # Convertir les colonnes numériques
    df['Debit'] = df['Debit'].apply(convert_to_float)
    df['Credit'] = df['Credit'].apply(convert_to_float)

    # Conversion robuste des dates
    try:
        df['EcritureDate'] = pd.to_datetime(df['EcritureDate'], format='%Y%m%d', errors='coerce')
    except Exception as e:
        raise ValueError(f"Erreur lors de la conversion des dates : {e}")

    # Vérifier si des dates valides existent
    if df['EcritureDate'].isna().all():
        raise ValueError("Le fichier ne contient pas de dates valides.")

    # Trier les données par EcritureDate
    df = df.sort_values(by='EcritureDate')

    # Extraire l'année de la date d'écriture
    df['Annee'] = df['EcritureDate'].dt.year

    # Calculer la somme des débits et des crédits par CompteNum
    grouped_df = df.groupby('CompteNum').agg(SommeDebit=('Debit', 'sum'), SommeCredit=('Credit', 'sum')).reset_index()

    # Calculer le solde par CompteNum
    grouped_df['Solde'] = grouped_df['SommeDebit'] - grouped_df['SommeCredit']

    # Fusionner les résultats dans le DataFrame original
    df = pd.merge(df, grouped_df, on='CompteNum', suffixes=('', '_total'))

    # Insérer les données dans la table GrandLivre
    for _, row in df.iterrows():
        Grand_livre = GrandLivre(
            SIREN=siren,
            EcritureDate=row["EcritureDate"],
            JournalCode=row["JournalCode"],
            EcritureNum=row["EcritureNum"], 
            CompteNum=row["CompteNum"],
            PieceRef=row["PieceRef"],
            CompteLib=row["CompteLib"],
            EcritureLib=row["EcritureLib"],
            SommeDebit=row.get("SommeDebit"),
            SommeCredit=row.get("SommeCredit"),
            Solde=row.get("Solde"),
            Annee=row.get("Annee")
        )
        db.add(Grand_livre)

    db.commit()
    print("Données insérées dans la base de données.")


def load_to_journal_general(file_path: str, db: Session, siren: str):
    encodings = ['utf-8', 'ISO-8859-15', 'cp500']
    content_str = None

    print(f"Numéro SIREN extrait : {siren}")

    for encoding in encodings:
        try:
            with open(file_path, "r", encoding=encoding) as file:
                content_str = file.read()
            break
        except UnicodeDecodeError:
            continue

    if content_str is None:
        raise ValueError("Impossible de lire le fichier avec les encodages pris en charge (utf-8, ISO-8859-15, cp500).")

    content_str = content_str.replace('\r\n', '\n').replace('\r', '\n')
    lines = content_str.splitlines()

    if len(lines) < 2:
        raise ValueError("Le fichier est vide ou ne contient pas suffisamment de lignes.")

    header = lines[0]
    if '|' in header:
        separator = '|'
    elif '\t' in header:
        separator = '\t'
    else:
        raise ValueError("Le fichier ne contient pas de séparateur valide ('|' ou tabulation).")

    data = StringIO(content_str)
    df = pd.read_csv(data, sep=separator, skip_blank_lines=True)

    # Spécifiez une méthode de remplissage ou une valeur
    df = df.fillna(value='')

    df['Debit'] = df['Debit'].apply(convert_to_float)
    df['Credit'] = df['Credit'].apply(convert_to_float)
    df['EcritureDate'] = df['EcritureDate'].apply(convert_to_date)
    df['ValidDate'] = df['ValidDate'].apply(convert_to_date)
    df['Annee'] = df['EcritureDate'].apply(lambda date: date.year if date else None)


    if df['Annee'].isna().all():
        raise ValueError("Le fichier ne contient pas de dates valides.")

    # Extraire l'année de la date d'écriture
    year = int(df['Annee'].dropna().iloc[0])



    # Calculer la somme des débits et des crédits par CompteNum
    grouped_df = df.groupby('EcritureNum').agg(SommeDebit=('Debit', 'sum'), SommeCredit=('Credit', 'sum')).reset_index()

    # Renommer les colonnes pour correspondre à la base de données
    grouped_df.rename(columns={'Debit': 'SommeDebit', 'Credit': 'SommeCredit'}, inplace=True)

    # Fusionner les résultats dans le DataFrame original
    df = pd.merge(df, grouped_df, on='EcritureNum', suffixes=('', '_total'))

    # Trier les données par CompteNum
    df = df.sort_values(by=['EcritureNum', 'EcritureDate'])

     # Supprimer les doublons pour ne garder qu'une seule ligne par CompteNum
    df = df.drop_duplicates(subset=['EcritureNum'])

   

    for _, row in df.iterrows():
            Journal_general = JournalGeneral(
                SIREN=siren,
                EcritureDate=row["EcritureDate"],
                JournalCode=row["JournalCode"],
                EcritureNum=row["EcritureNum"], 
                CompteNum=row["CompteNum"],
                PieceRef=row["PieceRef"],
                CompteLib=row["CompteLib"],
                EcritureLib=row["EcritureLib"],
                SommeDebit=row.get("SommeDebit"),
                SommeCredit=row.get("SommeCredit"),
                EcritureLet=row.get("EcritureLet"),
                ValidDate=row.get("ValidDate"),
                Montantdevise=row.get("Montantdevise"),
                Idevise=row.get("Idevise"),
                Annee=row.get("Annee")
            )
            db.add(Journal_general)
            db.commit()
            print("Données insérées dans la base de données")

def clean_numeric_column(column):
    """
    Nettoyer et convertir une colonne contenant des valeurs numériques au format texte.
    """
    # Remplacer les virgules par des points pour les décimales et supprimer les séparateurs de milliers
    column = column.str.replace(",", ".").str.replace(" ", "")
    return pd.to_numeric(column, errors="coerce")


def map_category_and_subcategory_bilan(compte_num, db: Session):
    """
    Mappe le numéro de compte à une catégorie, sous-catégorie principale et secondaire
    à partir de la table 'bilan_parametres', en supportant des motifs multiples
    (joker '*', plages '(start,end)', égalité stricte, séparés par '|').
    """
    if compte_num is None:
        return "Inconnu", "Inconnu", "Inconnu"


    compte_num = str(compte_num).strip()
    if not compte_num:
        return "Inconnu", "Inconnu", "Inconnu"

    for parametre in db.query(BilanParametres).all():
        code_ranges = parametre.code_range.split("|")
        for code_range in code_ranges:
            code_range = code_range.strip()
            # Cas plage (ex: (1000,1999))
            if code_range.startswith("(") and code_range.endswith(")"):
                try:
                    start, end = code_range[1:-1].split(",")
                    start, end = int(start.strip()), int(end.strip())
                    compte_num_int = int(compte_num)
                    if start <= compte_num_int <= end:
                        return parametre.category, parametre.main_subcategory, parametre.secondary_subcategory
                except Exception:
                    continue
            # Cas wildcard (ex: 101*, 512*)
            elif "*" in code_range:
                prefix = code_range.replace("*", "")
                if compte_num.startswith(prefix):
                    return parametre.category, parametre.main_subcategory, parametre.secondary_subcategory
            # Cas égalité stricte
            elif code_range.isdigit():
                if compte_num == code_range:
                    return parametre.category, parametre.main_subcategory, parametre.secondary_subcategory

    # Aucun mapping trouvé
    return "Inconnu", "Inconnu", "Inconnu"


       

def load_fec_to_bilan(file_path: str, db: Session, siren: str):
    """
    Charger un fichier FEC dans la table bilan avec mappage des catégories et sous-catégories.
    Le montant est calculé en fonction du type (Actif/Passif) dérivé des catégories.
    """
    encodings = ['utf-8', 'ISO-8859-15', 'cp500']
    content_str = None

    print(f"Numéro SIREN extrait : {siren}")

    # Essayer différents encodages pour lire le fichier
    for encoding in encodings:
        try:
            with open(file_path, "r", encoding=encoding) as file:
                content_str = file.read()
            break
        except UnicodeDecodeError:
            continue

    if content_str is None:
        raise ValueError("Impossible de lire le fichier avec les encodages pris en charge (utf-8, ISO-8859-15, cp500).")

    # Normaliser les sauts de ligne
    content_str = content_str.replace('\r\n', '\n').replace('\r', '\n')
    lines = content_str.splitlines()

    if len(lines) < 2:
        raise ValueError("Le fichier est vide ou ne contient pas suffisamment de lignes.")

    # Déterminer le séparateur
    header = lines[0]
    if '|' in header:
        separator = '|'
    elif '\t' in header:
        separator = '\t'
    else:
        raise ValueError("Le fichier ne contient pas de séparateur valide ('|' ou tabulation).")

    # Charger les données dans un DataFrame Pandas
    data = StringIO(content_str)
    df = pd.read_csv(data, sep=separator, skip_blank_lines=True)

    # Vérifier que les colonnes nécessaires sont présentes
    required_columns = ["CompteNum", "Debit", "Credit", "EcritureDate"]
    for col in required_columns:
        if col not in df.columns:
            raise ValueError(f"La colonne '{col}' est manquante dans le fichier.")

    # Remplir les valeurs manquantes
    df = df.fillna(value='')

    # Ajouter les colonnes de catégorie et déterminer Type (Actif/Passif) à partir des catégories principales
    df["CategoriePrincipale"], df["SousCategoriePrincipale"], df["SousCategorieSecondaire"] = zip(
        *df["CompteNum"].map(lambda compte_num: map_category_and_subcategory_bilan(compte_num, db))
    )


    # Vérifiez que CategoriePrincipale a des valeurs valides avant de créer la colonne Type
    if "CategoriePrincipale" not in df.columns or df["CategoriePrincipale"].isnull().all():
        raise ValueError("La colonne 'CategoriePrincipale' est soit absente soit vide.")

    # Ajouter la colonne 'Type'
    df["Type"] = df["CategoriePrincipale"].apply(lambda x: "Actif" if "Actif" in x else "Passif")

    # Nettoyer les colonnes numériques (Débit et Crédit)
    df["Debit"] = clean_numeric_column(df["Debit"])
    df["Credit"] = clean_numeric_column(df["Credit"])

    # Calculer le montant basé sur le débit et le crédit
    def calculate_montant(row):
        return row["Debit"] - row["Credit"]

    df["Montant"] = df.apply(calculate_montant, axis=1)

    # Convertir la colonne 'EcritureDate' (au format YYYYMMDD) en datetime et extraire l'année
    try:
        df['EcritureDate'] = pd.to_datetime(df['EcritureDate'], format='%Y%m%d', errors='coerce')
    except Exception as e:
        raise ValueError(f"Erreur lors de la conversion des dates : {e}")

    if df['EcritureDate'].isna().all():
        raise ValueError("Le fichier ne contient pas de dates valides.")

    df['Annee'] = df['EcritureDate'].dt.year
    if df['Annee'].isna().all():
        raise ValueError("Impossible d'extraire une année valide.")

    # Déterminer l'année et l'année précédente
    year = int(df['Annee'].dropna().iloc[0])
    previous_year = year - 1

    # Regrouper les données par SousCategorieSecondaire, CategoriePrincipale et SousCategoriePrincipale
    grouped_df = df.groupby(
        ["CategoriePrincipale", "SousCategoriePrincipale", "SousCategorieSecondaire", "Type"]
    ).agg({
        "Montant": "sum",  # Somme des montants
        "CompteNum": "first",  # Premier CompteNum du groupe
        "CompteLib": "first"  # Première description du compte dans le groupe
    }).reset_index()

    # Ajouter les données de l'année précédente depuis la base de données
    previous_year_data = db.query(
        Bilan.CategoriePrincipale,
        Bilan.SousCategoriePrincipale,
        Bilan.SousCategorieSecondaire,
        func.sum(Bilan.Montant).label("Montant_n_1")
    ).filter(
        Bilan.Annee == previous_year,
        Bilan.SIREN == siren
    ).group_by(
        Bilan.CategoriePrincipale,
        Bilan.SousCategoriePrincipale,
        Bilan.SousCategorieSecondaire
    ).all()

    # Convertir les données de l'année précédente en DataFrame
    previous_year_df = pd.DataFrame(previous_year_data, columns=[
        "CategoriePrincipale", "SousCategoriePrincipale", "SousCategorieSecondaire", "MontantAnnéePrécédente"
    ])

    # Joindre les données de l'année précédente avec le DataFrame principal
    grouped_df = pd.merge(
        grouped_df, previous_year_df,
        on=["CategoriePrincipale", "SousCategoriePrincipale", "SousCategorieSecondaire"],
        how="left"
    )

    if "MontantAnnéePrécédente" in grouped_df.columns:
        grouped_df.rename(columns={"MontantAnnéePrécédente": "Montant_n_1"}, inplace=True)

    # Remplir les valeurs manquantes avec 0
    grouped_df["Montant_n_1"] = grouped_df["Montant_n_1"].fillna(0)

    # Insérer les données dans la table bilan
    for _, row in grouped_df.iterrows():
        bilan_entry = Bilan(
            Type=row["Type"],
            CategoriePrincipale=row["CategoriePrincipale"],
            SousCategoriePrincipale=row["SousCategoriePrincipale"],
            SousCategorieSecondaire=row["SousCategorieSecondaire"],
            CompteNum=row["CompteNum"],
            CompteDescription=row["CompteLib"],
            Montant=row["Montant"],
            Montant_n_1=row["Montant_n_1"],
            SIREN=siren,
            Annee=year,
        )
        db.add(bilan_entry)

    db.commit()
    print("Données insérées avec succès dans la table bilan.")




def map_category_and_subcategory_result(CompteNum):
    """
    Mapper le numéro de compte à une catégorie, sous-catégorie principale et secondaire.
    """
    # Vérifier que CompteNum est fourni
    if CompteNum is None:
        print("Erreur : CompteNum est None.")
        return "Inconnu", "Inconnu"

    # S'assurer que compte_num est une chaîne de caractères
    compte_num = str(CompteNum).strip()

    # Vérifier si compte_num est vide
    if not compte_num:
        print("Erreur : CompteNum est vide.")
        return "Inconnu", "Inconnu"

    # Vérifier les entrées spécifiques avec des jokers (comme "509*")
    for pattern, (category, subcategory_main) in RESULT_MAPPING.items():
        if isinstance(pattern, str) and pattern.endswith("*"):
            # Supprimer le joker (*) et vérifier si compte_num commence par le pattern
            if compte_num.startswith(pattern.rstrip("*")):
                return category, subcategory_main

    # Vérifier les plages de numéros (comme (1000, 1999))
    for pattern, (category, subcategory_main) in RESULT_MAPPING.items():
        if isinstance(pattern, tuple) and len(pattern) == 2:
            start, end = pattern
            if isinstance(start, int) and isinstance(end, int):
                # Vérifier si compte_num est dans la plage
                try:
                    compte_num_int = int(compte_num)
                    if start <= compte_num_int <= end:
                        return category, subcategory_main
                except ValueError:
                    print(f"Erreur : CompteNum '{compte_num}' n'est pas un entier valide.")
                    return "Inconnu", "Inconnu"

    # Si aucun mapping trouvé, retourner des valeurs "Inconnu"
    print(f"Aucun mapping trouvé pour CompteNum : {compte_num}")
    return "Inconnu", "Inconnu"




def calculate_montant(row):
    """Calculer le montant basé sur le débit et le crédit."""
    return row["Debit"] + row["Credit"]

def load_fec_to_etats_resultats(file_path: str, db: Session, siren: str):
    """
    Charger un fichier FEC dans la table des états de résultats avec mappage des catégories.
    Inclut l'extraction du SIREN et de l'année.
    """
    encodings = ['utf-8', 'ISO-8859-15', 'cp500']
    content_str = None

    print(f"Numéro SIREN extrait : {siren}")

    # Essayer différents encodages pour lire le fichier
    for encoding in encodings:
        try:
            with open(file_path, "r", encoding=encoding) as file:
                content_str = file.read()
            break
        except UnicodeDecodeError:
            continue

    if content_str is None:
        raise ValueError("Impossible de lire le fichier avec les encodages pris en charge (utf-8, ISO-8859-15, cp500).")

    # Normaliser les sauts de ligne
    content_str = content_str.replace('\r\n', '\n').replace('\r', '\n')
    lines = content_str.splitlines()

    if len(lines) < 2:
        raise ValueError("Le fichier est vide ou ne contient pas suffisamment de lignes.")

    # Déterminer le séparateur
    header = lines[0]
    separator = '|' if '|' in header else '\t' if '\t' in header else None
    if not separator:
        raise ValueError("Le fichier ne contient pas de séparateur valide ('|' ou tabulation).")

    # Charger les données dans un DataFrame Pandas
    data = StringIO(content_str)
    df = pd.read_csv(data, sep=separator, skip_blank_lines=True)

    # Vérifier que les colonnes nécessaires sont présentes
    required_columns = ["CompteNum", "Debit", "Credit", "EcritureDate"]
    for col in required_columns:
        if col not in df.columns:
            raise ValueError(f"La colonne '{col}' est manquante dans le fichier.")

    # Remplir les valeurs manquantes
    df = df.fillna(value='')

    # Ajouter les colonnes de catégorie pour les états de résultats
    df["CategoriePrincipale"], df["SousCategoriePrincipale"] = zip(
        *df["CompteNum"].apply(map_category_and_subcategory_result)
    )

    # Nettoyer les colonnes numériques (Débit et Crédit)
    df["Debit"] = clean_numeric_column(df["Debit"])
    df["Credit"] = clean_numeric_column(df["Credit"])

    # Vérification des colonnes après nettoyage
    print("Aperçu des colonnes Debit et Credit après nettoyage :")
    print(df[["Debit", "Credit"]].head())

    # Calculer le montant
    df["Montant"] = df.apply(calculate_montant, axis=1)

    # Vérification des montants calculés
    print("Aperçu des colonnes Montant après calcul :")
    print(df[["Debit", "Credit", "Montant"]].head())

    # Convertir la colonne 'EcritureDate' (au format YYYYMMDD) en datetime
    try:
        df['EcritureDate'] = pd.to_datetime(df['EcritureDate'], format='%Y%m%d', errors='coerce')
    except Exception as e:
        raise ValueError(f"Erreur lors de la conversion des dates : {e}")

    # Vérifier si des dates valides existent
    if df['EcritureDate'].isna().all():
        raise ValueError("Le fichier ne contient pas de dates valides.")

    # Extraire l'année de la date d'écriture
    df['Annee'] = df['EcritureDate'].dt.year

    if df['Annee'].isna().all():
        raise ValueError("Le fichier ne contient pas d'années valides.")

    # Extraire une année valide
    year = int(df['Annee'].dropna().iloc[0])

    # Regrouper les données par CategoriePrincipale et SousCategoriePrincipale
    grouped_df = df.groupby(
        ["CategoriePrincipale", "SousCategoriePrincipale"]
    ).agg({
        "Montant": "sum",  # Somme des montants
        "CompteNum": "first",  # Premier CompteNum du groupe
        "CompteLib": "first"  # Première description du compte dans le groupe
    }).reset_index()

    # Vérification des données regroupées
    print("Aperçu des données regroupées :")
    print(grouped_df.head())

    # Insérer les données dans la table des états de résultats
    for _, row in grouped_df.iterrows():
        etats_resultats_entry = EtatsResultats(
            CategoriePrincipale=row["CategoriePrincipale"],  # Inclure CategoriePrincipale
            SousCategoriePrincipale=row["SousCategoriePrincipale"],  # Inclure SousCategoriePrincipale
            CompteNum=row["CompteNum"],  # Utiliser le premier CompteNum du groupe
            CompteDescription=row["CompteLib"],  # Utiliser la première description du compte dans le groupe
            Montant=row["Montant"],  # Total calculé
            SIREN=siren,  # Ajouter le SIREN
            Annee=year  # Ajouter l'année
        )
        db.add(etats_resultats_entry)

    db.commit()
    print("Données insérées avec succès dans la table des états de résultats.")