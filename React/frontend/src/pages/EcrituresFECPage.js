import React, { useState } from "react";
import api from "../api"; // Votre instance Axios pour appeler FastAPI
import '../styles/navigFec.css';

const EcrituresFECPage = () => {
  const [ecritures, setEcritures] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // États pour les filtres d'importation
  const [siren, setSiren] = useState("");
  const [annee, setAnnee] = useState("");

  // États pour les champs de recherche et de filtre
  const [globalSearch, setGlobalSearch] = useState("");
  const [filterCompteNum, setFilterCompteNum] = useState("");

  // Générer une liste d'années (par exemple, des 10 dernières années jusqu'à l'année en cours)
  const currentYear = new Date().getFullYear();
  const annees = Array.from({ length: 10 }, (_, i) => currentYear - i);

  // Fonction pour récupérer les écritures avec SIREN et année
  const fetchEcritures = async () => {
    setLoading(true);
    setError(null);

    try {
      const params = { SIREN: siren, Annee: annee };

      const response = await api.get("/ecritures_fec", { params }); // Appel API avec paramètres
      setEcritures(response.data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  // Gérer la soumission du formulaire d'importation
  const handleImport = (e) => {
    e.preventDefault();

    // Validation des champs obligatoires
    if (!siren || !annee) {
      setError("Veuillez renseigner le SIREN et sélectionner une année.");
      setEcritures([]);
      return;
    }

    // Vérifier que le SIREN est un numéro de 9 chiffres
    const sirenRegex = /^\d{9}$/;
    if (!sirenRegex.test(siren)) {
      setError("Le SIREN doit être un numéro de 9 chiffres.");
      setEcritures([]);
      return;
    }

    fetchEcritures();
  };

  // Gérer la saisie du SIREN pour limiter à 9 chiffres
  const handleSirenChange = (e) => {
    const value = e.target.value;

    // Autoriser uniquement les chiffres et empêcher plus de 9 caractères
    if (/^\d*$/.test(value) && value.length <= 9) {
      setSiren(value);
    }
  };

  // Filtrer les écritures en fonction du texte de recherche global
  const filteredEcritures = ecritures.filter((ecriture) => {
    const globalSearchLower = globalSearch.toLowerCase();
    const matchesGlobalSearch = Object.values(ecriture).some((value) =>
      value?.toString().toLowerCase().includes(globalSearchLower)
    );

    const matchesCompteNum =
      filterCompteNum === "" ||
      ecriture.CompteNum?.toString() === filterCompteNum;

    return matchesGlobalSearch && matchesCompteNum;
  });

  return (
    <div className="container">
      <h1>Écritures FEC</h1>

      {/* Afficher le formulaire d'importation uniquement si aucune donnée n'est chargée */}
      {ecritures.length === 0 && (
        <form onSubmit={handleImport} className="import-form">
          <div className="form-group">
            <label htmlFor="siren">SIREN:</label>
            <input
              type="text"
              id="siren"
              value={siren}
              onChange={handleSirenChange}
              placeholder="SIREN (9 chiffres)"
            />
          </div>
          <div className="form-group">
            <label htmlFor="annee">Année:</label>
            <select
              id="annee"
              value={annee}
              onChange={(e) => setAnnee(e.target.value)}
            >
              <option value="">Sélectionnez une année</option>
              {annees.map((an) => (
                <option key={an} value={an}>
                  {an}
                </option>
              ))}
            </select>
          </div>
          <button type="submit" className="btn">Importer</button>
        </form>
      )}

      {error && <p className="error">{error}</p>}

      {/* Barre de recherche globale et filtre spécifique */}
      {!loading && ecritures.length > 0 && (
        <div className="search-filter-bar">
          <input
            type="text"
            value={globalSearch}
            onChange={(e) => setGlobalSearch(e.target.value)}
            placeholder="Rechercher dans tous les champs"
            className="search-bar"
          />
          <input
            type="text"
            value={filterCompteNum}
            onChange={(e) => setFilterCompteNum(e.target.value)}
            placeholder="Filtrer par CompteNum"
            className="filter-bar"
          />
        </div>
      )}

      {/* Tableau des écritures */}
      {!loading && filteredEcritures.length > 0 && (
        <table className="tableau-style">
          <thead>
            <tr>
              <th>Journal Code</th>
              <th>Journal Lib</th>
              <th>Ecriture Num</th>
              <th>Ecriture Date</th>
              <th>Compte Num</th>
              <th>Compte Lib</th>
              <th>CompAuxNum</th>
              <th>CompAuxLib</th>
              <th>PieceRef</th>
              <th>PieceDate</th>
              <th>EcritureLib</th>
              <th>Debit</th>
              <th>Credit</th>
              <th>EcritureLet</th>
              <th>DateLet</th>
              <th>ValidDate</th>
              <th>MontantDevise</th>
              <th>Idevise</th>
            </tr>
          </thead>
          <tbody>
            {filteredEcritures.map((ecriture) => (
              <tr key={ecriture.ID}>
                <td>{ecriture.JournalCode}</td>
                <td>{ecriture.JournalLib}</td>
                <td>{ecriture.EcritureNum}</td>
                <td>{ecriture.EcritureDate}</td>
                <td>{ecriture.CompteNum}</td>
                <td>{ecriture.CompteLib}</td>
                <td>{ecriture.CompAuxNum}</td>
                <td>{ecriture.CompAuxLib}</td>
                <td>{ecriture.PieceRef}</td>
                <td>{ecriture.PieceDate}</td>
                <td>{ecriture.EcritureLib}</td>
                <td>{ecriture.Debit}</td>
                <td>{ecriture.Credit}</td>
                <td>{ecriture.EcritureLet}</td>
                <td>{ecriture.DateLet}</td>
                <td>{ecriture.ValidDate}</td>
                <td>{ecriture.MontantDevise}</td>
                <td>{ecriture.Idevise}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}

      {!loading && filteredEcritures.length === 0 && !error && (
        <p>Aucune écriture trouvée. Veuillez ajuster les filtres ou importer des données.</p>
      )}
      {loading && <p>Chargement...</p>}
    </div>
  );
};

export default EcrituresFECPage;