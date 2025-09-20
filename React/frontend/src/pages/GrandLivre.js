import React, { useState, useEffect } from "react";
import api from "../api";
import "../styles/navigFec.css";

const GrandLivre = () => {
  const [data, setData] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // États pour les filtres d'importation
  const [siren, setSiren] = useState("");
  const [annee, setAnnee] = useState("");

  // États pour la recherche et le filtrage
  const [globalSearch, setGlobalSearch] = useState("");
  const [filterCompteNum, setFilterCompteNum] = useState("");
  const [dateFrom, setDateFrom] = useState("");
  const [dateTo, setDateTo] = useState("");

  // Générer une liste d'années (par exemple, des 10 dernières années jusqu'à l'année en cours)
  const currentYear = new Date().getFullYear();
  const annees = Array.from({ length: 10 }, (_, i) => currentYear - i);

  // Fonction pour récupérer les données
  const fetchData = async () => {
    setLoading(true);
    setError(null);

    try {
      const params = { SIREN: siren, Annee: annee };
      const response = await api.get("/grand_livre", { params }); // Appel API avec filtres
      setData(response.data);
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
      setData([]);
      return;
    }

    // Vérifier que le SIREN est un numéro de 9 chiffres
    const sirenRegex = /^\d{9}$/;
    if (!sirenRegex.test(siren)) {
      setError("Le SIREN doit être un numéro de 9 chiffres.");
      setData([]);
      return;
    }

    fetchData();
  };

  // Gérer la saisie du SIREN pour limiter à 9 chiffres
  const handleSirenChange = (e) => {
    const value = e.target.value;

    // Autoriser uniquement les chiffres et empêcher plus de 9 caractères
    if (/^\d*$/.test(value) && value.length <= 9) {
      setSiren(value);
    }
  };

  // Filtrer les données en fonction du texte de recherche global et des dates
  const filteredData = data.filter((item) => {
    const globalSearchLower = globalSearch.toLowerCase();
    const matchesGlobalSearch = Object.values(item).some((value) =>
      value?.toString().toLowerCase().includes(globalSearchLower)
    );

    const matchesCompteNum =
      filterCompteNum === "" ||
      item.CompteNum?.toString() === filterCompteNum;

    const matchesDateFrom =
      dateFrom === "" || new Date(item.EcritureDate) >= new Date(dateFrom);

    const matchesDateTo =
      dateTo === "" || new Date(item.EcritureDate) <= new Date(dateTo);

    return (
      matchesGlobalSearch && matchesCompteNum && matchesDateFrom && matchesDateTo
    );
  });

  return (
    <div className="container">

      {/* Formulaire d'importation */}
      {data.length === 0 && (
        <form onSubmit={handleImport} className="import-form">
          <div className="form-group">
          <h2>Grand Livre</h2>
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
          <button type="submit" className="btn-form">Importer</button>
        </form>
      )}

      {error && <p className="error">{error}</p>}

      {/* Barre de recherche globale, filtre CompteNum et sélecteurs de date */}
      {!loading && data.length > 0 && (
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
          <input
            type="date"
            value={dateFrom}
            onChange={(e) => setDateFrom(e.target.value)}
            className="date-picker"
            placeholder="Date de début"
          />
          <input
            type="date"
            value={dateTo}
            onChange={(e) => setDateTo(e.target.value)}
            className="date-picker"
            placeholder="Date de fin"
          />
        </div>
      )}

      {/* Tableau des données */}
      {!loading && filteredData.length > 0 && (
        <table className="tableau-style">
          <thead>
            <tr>
              <th>EcritureDate</th>
              <th>JournalCode</th>
              <th>EcritureNum</th>
              <th>CompteNum</th>
              <th>PieceRef</th>
              <th>CompteLib</th>
              <th>EcritureLib</th>
              <th>Débit</th>
              <th>Crédit</th>
              <th>Solde</th>
            </tr>
          </thead>
          <tbody>
            {filteredData.map((item) => (
              <tr key={item.id}>
                <td>{item.EcritureDate}</td>
                <td>{item.JournalCode}</td>
                <td>{item.EcritureNum}</td>
                <td>{item.CompteNum}</td>
                <td>{item.PieceRef}</td>
                <td>{item.CompteLib}</td>
                <td>{item.EcritureLib}</td>
                <td>{item.SommeDebit}</td>
                <td>{item.SommeCredit}</td>
                <td>{item.Solde}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}

      {!loading && filteredData.length === 0 && !error && (
        <p>Aucune donnée trouvée. Veuillez ajuster les filtres ou importer des données.</p>
      )}
      {loading && <p>Chargement...</p>}
    </div>
  );
};

export default GrandLivre;