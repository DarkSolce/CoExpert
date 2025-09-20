import re
import datetime
from sqlalchemy.orm import Session
import pandas as pd
from models import EcrituresFEC  # Import the EcrituresFEC model
import hashlib
from models import ProcessedFiles, EtatsResultats, Bilan, Balance, BalanceAux, GrandLivre, JournalGeneral
from datetime import date


def validate_fec_file(filename: str, content: bytes, plan_comptable: str, type_revenus: str):
    """
    Valide le fichier FEC en vérifiant le nom du fichier, les en-têtes, les lignes de contenu,
    et les spécifications techniques.

    Args:
        filename (str): Nom du fichier.
        content (bytes): Contenu du fichier en bytes.
        plan_comptable (str): Type de plan comptable.
        type_revenus (str): Type de revenus.

    Returns:
        dict: Résultat de la validation avec un statut et un message.
    """
    errors = []  # Liste pour collecter toutes les erreurs

    # Essayer de décoder le contenu avec différents encodages
    encodings = ['utf-8', 'ISO-8859-15', 'cp500']  # cp500 est l'encodage EBCDIC
    content_str = None
    for encoding in encodings:
        try:
            content_str = content.decode(encoding)
            break
        except UnicodeDecodeError:
            continue

    if content_str is None:
        return {"status": "error", "message": "Impossible de lire le fichier avec les encodages pris en charge (utf-8, ISO-8859-15, EBCDIC)."}

    # Normaliser les retours à la ligne pour éviter les problèmes
    content_str = content_str.replace('\r\n', '\n').replace('\r', '\n')

    # Vérifier si le nom du fichier respecte la nomenclature SirenFECAAAAMMJJ avec ou sans extension .txt
    filename = filename.strip()  # Supprimer les espaces ou caractères invisibles
    print(f"Nom du fichier après nettoyage : '{filename}'")  # Diagnostic pour afficher le nom du fichier

    pattern = r'^(\d{9})FEC(\d{8})(\.txt)?$'  # Accepter les fichiers avec ou sans extension .txt
    match = re.match(pattern, filename)
    if not match:
        errors.append(f"Le nom du fichier '{filename}' doit respecter la nomenclature SirenFECAAAAMMJJ avec ou sans extension '.txt'.")
    else:
        # Vérifier la validité de la date dans le nom du fichier
        date_str = match.group(2)
        try:
            year, month, day = int(date_str[:4]), int(date_str[4:6]), int(date_str[6:8])
            datetime.date(year, month, day)  # Vérifie si la date est valide
        except ValueError:
            errors.append(f"Le fichier contient une date invalide dans le titre : {date_str}.")

    # Diviser le contenu en lignes
    lines = content_str.splitlines()

    # Vérifier si le fichier contient des lignes
    if len(lines) < 2:
        errors.append("Le fichier est vide ou ne contient pas suffisamment de lignes.")
        return {"status": "error", "message": "Le fichier n'est pas valide", "errors": errors}

    # Vérifier les en-têtes avec un séparateur valide ('|' ou tabulation)
    header = lines[0]
    if '|' in header:
        separator = '|'
    elif '\t' in header:
        separator = '\t'
    else:
        errors.append("Le fichier ne contient pas de séparateur de zone valide (par exemple, '|' ou tabulation) dans les en-têtes.")
        return {"status": "error", "message": "Le fichier n'est pas valide", "errors": errors}

    header_fields = header.split(separator)

    # Vérifier chaque ligne pour la présence du séparateur
    for index, line in enumerate(lines[1:], start=2):  # Ignorer la ligne d'en-tête
        if separator not in line:
            errors.append(f"Ligne {index}: Le séparateur '{separator}' est manquant.")
            continue

        # Diviser la ligne en champs
        fields = line.split(separator)

        # Vérifier le nombre de champs
        if len(fields) != len(header_fields):
            errors.append(f"Ligne {index}: Nombre de champs incorrect. Attendu: {len(header_fields)}, Trouvé: {len(fields)}.")
            continue

    # Supprimer la vérification des champs alternatifs "Débit"/"Crédit" et "Montant"/"Sens"

    # Vérification des en-têtes avec un dictionnaire pour mapper les champs
    header_mapping = {
        "Debit": ["Debit", "Montant"],
        "Credit": ["Credit", "Sens"]
    }

    # Centraliser la définition des en-têtes attendues
    expected_fields_map = {
        "BIC IS": [
            "JournalCode", "JournalLib", "EcritureNum", "EcritureDate", "CompteNum", "CompteLib",
            "CompAuxNum", "CompAuxLib", "PieceRef", "PieceDate", "EcritureLib", "Debit", "Credit", 
            "EcritureLet", "DateLet", "ValidDate", "Montantdevise", "Idevise"
        ],
        "BNC ou BA Droit commercial": [
            "JournalCode", "JournalLib", "EcritureNum", "EcritureDate", "CompteNum", "CompteLib",
            "CompAuxNum", "CompAuxLib", "PieceRef", "PieceDate", "EcritureLib", "Debit", "Credit", 
            "EcritureLet", "DateLet", "ValidDate", "Montantdevise", "Idevise"
        ],
        "BA Trésorerie": [
            "JournalCode", "JournalLib", "EcritureNum", "EcritureDate", "CompteNum", "CompteLib",
            "CompAuxNum", "CompAuxLib", "PieceRef", "PieceDate", "EcritureLib", "Debit", "Credit", 
            "EcritureLet", "DateLet", "ValidDate", "Montantdevise", "Idevise", "DateRglt", "ModeRglt", "NatOp"
        ],
        "BNC trésorerie": [
            "JournalCode", "JournalLib", "EcritureNum", "EcritureDate", "CompteNum", "CompteLib",
            "CompAuxNum", "CompAuxLib", "PieceRef", "PieceDate", "EcritureLib", "Debit", "Credit", 
            "EcritureLet", "DateLet", "ValidDate", "Montantdevise", "Idevise", "DateRglt", "ModeRglt", "NatOp",
            "IdClient"
        ]
    }

    # Vérifier si le type de revenus est pris en charge
    if type_revenus not in expected_fields_map:
        errors.append(f"Type de revenus '{type_revenus}' non pris en charge.")
        return {"status": "error", "message": "Le fichier n'est pas valide", "errors": errors}

    # Récupérer les en-têtes attendues pour le type de revenus
    expected_fields = expected_fields_map[type_revenus]

    # Vérifier les en-têtes présentes dans le fichier
    header_set = set(header_fields)
    expected_set = set(expected_fields)

    # Vérifier si les en-têtes respectent les conditions
    if not (
        any(field in header_set for field in header_mapping["Debit"]) and
        any(field in header_set for field in header_mapping["Credit"])
    ):
        errors.append("Les en-têtes doivent inclure 'Débit'/'Crédit' ou leurs alternatives 'Montant'/'Sens'.")
        return {"status": "error", "message": "Le fichier n'est pas valide", "errors": errors}

    # Identifier les en-têtes manquantes et supplémentaires
    missing_fields = expected_set - header_set
    extra_fields = header_set - expected_set

    if missing_fields:
        errors.append(f"Les en-têtes suivantes sont manquantes : {', '.join(missing_fields)}")
    if extra_fields:
        errors.append(f"Les en-têtes suivantes ne sont pas attendues : {', '.join(extra_fields)}")

    # Si des erreurs sont détectées, retourner immédiatement
    if errors:
        return {"status": "error", "message": "Le fichier n'est pas valide", "errors": errors}

    # Initialiser les sommes des débits et crédits
    total_debit = 0.0
    total_credit = 0.0

    # Vérifier chaque ligne pour la conformité aux spécifications
    num_columns = len(header_fields)
    for index, line in enumerate(lines[1:], start=2):  # Ignorer la ligne d'en-tête
        # Vérifier si la ligne est vide
        if not line.strip():
            continue

        # Diviser la ligne en champs
        fields = line.split(separator)

        # Vérifier le nombre de champs
        if len(fields) != num_columns:
            errors.append(f"Ligne {index}: Nombre de champs incorrect. Attendu: {num_columns}, Trouvé: {len(fields)}.")
            continue

        # Valider chaque champ en fonction de son type
        for i, field_value in enumerate(fields):
            field_value = field_value.strip()

            if not field_value:  # Ignorer les champs vides
                continue

            # Calculer les sommes des débits et crédits
            if header_fields[i] == "Debit":
                try:
                    total_debit += float(field_value.replace(',', '.'))
                except ValueError:
                    errors.append(f"Ligne {index}, Colonne {i + 1} (Debit): Valeur non valide '{field_value}'.")
            elif header_fields[i] == "Credit":
                try:
                    total_credit += float(field_value.replace(',', '.'))
                except ValueError:
                    errors.append(f"Ligne {index}, Colonne {i + 1} (Credit): Valeur non valide '{field_value}'.")

            if header_fields[i] in ["CompteNum", "CompAuxNum", "IdClient", "JournalCode", "EcritureNum", "Idevise", "ModeRglt", "NatOp", "EcritureLib", "CompteLib", "CompAuxLib", "PieceRef", "EcritureLet", "JournalLib"]:
                if not isinstance(field_value, str):  # Vérifie si la valeur est une chaîne de caractères
                    errors.append(f"Ligne {index}, Colonne {i + 1} ({header_fields[i]}): La valeur doit être alphanumérique.")
                    # Pas de `continue` ici pour permettre la validation des autres champs

            # Validation des dates
            elif header_fields[i] in ["EcritureDate", "PieceDate", "DateLet", "ValidDate", "DateRglt"]:
                if not re.match(r'^\d{8}$', field_value):  # Date au format AAAAMMJJ
                    errors.append(f"Ligne {index}, Colonne {i + 1} ({header_fields[i]}): Format de date invalide: {field_value}.")
                    # Pas de `continue` ici pour permettre la validation des autres champs
            
            # Validation des champs numériques
            elif header_fields[i] in ["Montantdevise", "Debit", "Credit", "Montant"]:
                # Vérifier si la valeur est exprimée en mode caractère, base décimale
                if not re.match(r'^-?\d+(,\d{2})?$', field_value):  # Accepter les formats comme 300,00 ou -7777,40
                    errors.append(f"Ligne {index}, Colonne {i + 1} ({header_fields[i]}): Valeur numérique invalide: {field_value}.")
                else:
                    # Vérifier l'absence de séparateur de millier
                    if '.' in field_value or ' ' in field_value:
                        errors.append(f"Ligne {index}, Colonne {i + 1} ({header_fields[i]}): Les séparateurs de millier ne sont pas autorisés.")
                    # Vérifier que la valeur utilise une virgule comme séparateur décimal
                    if ',' not in field_value and len(field_value.split(',')) > 1:
                        errors.append(f"Ligne {index}, Colonne {i + 1} ({header_fields[i]}): La valeur doit utiliser une virgule comme séparateur décimal.")

            # Validation du champ "Sens"
            elif header_fields[i] == "Sens":
                if not isinstance(field_value, str) or field_value not in ["D", "C", "+1", "-1"]:
                    errors.append(f"Ligne {index}, Colonne {i + 1} ({header_fields[i]}): Valeur invalide pour le champ Sens: {field_value}.")
                    # Pas de `continue` ici pour permettre la validation des autres champs

    # Vérifier si la somme des débits est égale à la somme des crédits avec une tolérance
    epsilon = 1e-2  # Tolérance pour les comparaisons flottantes (0.01 pour 2 décimales)
    if abs(total_debit - total_credit) > epsilon:
        errors.append(f"La somme des débits ({total_debit:.2f}) n'est pas égale à la somme des crédits ({total_credit:.2f}).")
        return {"status": "error", "message": "Le fichier n'est pas conforme", "errors": errors}

    # Retourner les résultats
    if errors:
        # Retourner toutes les erreurs collectées dans un rapport
        return {"status": "error", "message": "Le fichier FEC contient des erreurs", "errors": errors}
    else:
        return {"status": "success", "message": "Le fichier FEC est valide"}





def calculate_file_hash(file_content: bytes) -> str:
    """
    Calcule un hash unique (SHA256) basé sur le contenu du fichier.

    Args:
        file_content (bytes): Contenu du fichier.

    Returns:
        str: Hash du fichier.
    """
    return hashlib.sha256(file_content).hexdigest()



def extract_year_from_filename(filename: str) -> int:
    """
    Extrait l'année depuis le nom de fichier.

    Args:
        filename (str): Nom du fichier, par exemple '123456789FEC20241231'.
    
    Returns:
        int: L'année extraite du fichier (par exemple, 2024).
    
    Raises:
        ValueError: Si l'année ne peut pas être trouvée dans le nom du fichier.
    """
    match = re.search(r'FEC(\d{4})', filename)
    if match:
        return int(match.group(1))  # Retourne l'année
    else:
        raise ValueError("Impossible d'extraire l'année du nom de fichier.")


def process_fec_file(file_content: bytes, siren: str, year: int, db: Session):
    """
    Vérifie si un fichier FEC a déjà été traité et remplace les anciennes données par les nouvelles.

    Args:
        file_content (bytes): Contenu du fichier.
        siren (str): Numéro SIREN.
        year (int): Année fiscale.
        db (Session): Session SQLAlchemy.
    """
    # Calculer le hash du fichier
    file_hash = calculate_file_hash(file_content)

    # Vérifier si le fichier a déjà été traité
    existing_file = db.query(ProcessedFiles).filter(
        ProcessedFiles.siren == siren,
        ProcessedFiles.year == year
    ).first()

    if existing_file:
        # Supprimer les anciennes données pour le même SIREN et année
        tables_to_clear = [
            EcrituresFEC,
            EtatsResultats,
            Bilan,
            Balance,
            BalanceAux,
            GrandLivre,
            JournalGeneral
        ]

        for table in tables_to_clear:
            db.query(table).filter(
                table.SIREN == siren,
                table.Annee == year
            ).delete()
        
        # Supprimer l'enregistrement du fichier précédent
        db.delete(existing_file)
        db.commit()

    # Enregistrer le fichier comme traité
    processed_file = ProcessedFiles(
        siren=siren,
        year=year,
        file_hash=file_hash,
        processed_date=date.today()
    )
    db.add(processed_file)
    db.commit()