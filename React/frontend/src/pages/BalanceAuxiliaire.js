import React, { useState, useEffect } from "react";
import api from "../api";
import "../styles/navigFec.css";

const BalanceAuxiliaire = () => {
  const [data, setData] = useState([]);
  const [totals, setTotals] = useState(null); // Pour les totaux
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // États pour les filtres d'importation
  const [siren, setSiren] = useState("");
  const [annee, setAnnee] = useState("");

  // États pour la recherche et le filtrage
  const [globalSearch, setGlobalSearch] = useState("");
  const [filterCompAuxNum, setFilterCompAuxNum] = useState("");

  // Générer une liste d'années (par exemple, des 10 dernières années jusqu'à l'année en cours)
  const currentYear = new Date().getFullYear();
  const annees = Array.from({ length: 10 }, (_, i) => currentYear - i);

  // Fonction pour récupérer les données
  const fetchData = async () => {
    setLoading(true);
    setError(null);

    try {
      const params = { SIREN: siren, Annee: annee };
      const response = await api.get("/balance_aux", { params }); // Appel API avec filtres
      setData(response.data.data); // Données principales
      setTotals(response.data.totals); // Totaux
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
      setTotals(null);
      return;
    }

    // Vérifier si le SIREN est un numéro de 9 chiffres
    const sirenRegex = /^\d{9}$/;
    if (!sirenRegex.test(siren)) {
      setError("Le SIREN doit être un numéro de 9 chiffres.");
      setData([]);
      setTotals(null);
      return;
    }

    fetchData();
  };

  // Gérer la saisie du SIREN (limiter à 9 chiffres maximum)
  const handleSirenChange = (e) => {
    const value = e.target.value;

    // Autoriser uniquement les chiffres et empêcher plus de 9 caractères
    if (/^\d*$/.test(value) && value.length <= 9) {
      setSiren(value);
    }
  };

  // Filtrer les données en fonction du texte de recherche global
  const filteredData = data.filter((item) => {
    const globalSearchLower = globalSearch.toLowerCase();
    const matchesGlobalSearch = Object.values(item).some((value) =>
      value?.toString().toLowerCase().includes(globalSearchLower)
    );

    const matchesCompAuxNum =
      filterCompAuxNum === "" ||
      item.CompAuxNum?.toString() === filterCompAuxNum;

    return matchesGlobalSearch && matchesCompAuxNum;
  });

  return (
    <div className="container">

      {/* Formulaire d'importation */}
      {data.length === 0 && (
        <form onSubmit={handleImport} className="import-form">
          <div className="form-group">
            <h2>Balance Auxiliaire</h2>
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

      {/* Gestion des erreurs */}
      {error && <p className="error">{error}</p>}

      {/* Barre de recherche globale et filtre spécifique */}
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
            value={filterCompAuxNum}
            onChange={(e) => setFilterCompAuxNum(e.target.value)}
            placeholder="Filtrer par CompAuxNum"
            className="filter-bar"
          />
        </div>
      )}

      {/* Tableau des données */}
      {!loading && filteredData.length > 0 && (
        <table className="tableau-style">
          <thead>
            <tr>
              <th>CompAuxNum</th>
              <th>CompAuxLib</th>
              <th>Somme Débit</th>
              <th>Somme Crédit</th>
              <th>Solde</th>
              <th>Somme Débit Préc.</th>
              <th>Somme Crédit Préc.</th>
              <th>Solde Préc.</th>
            </tr>
          </thead>
          <tbody>
            {filteredData.map((item) => (
              <tr key={item.Id}>
                <td>{item.CompAuxNum}</td>
                <td>{item.CompAuxLib}</td>
                <td>{item.SommeDebit !== null ? item.SommeDebit.toFixed(2) : ""}</td>
                <td>{item.SommeCredit !== null ? item.SommeCredit.toFixed(2) : ""}</td>
                <td>{item.Solde !== null ? item.Solde.toFixed(2) : ""}</td>
                <td>
                  {item.SommeDebitPrec !== null
                    ? item.SommeDebitPrec.toFixed(2)
                    : ""}
                </td>
                <td>
                  {item.SommeCreditPrec !== null
                    ? item.SommeCreditPrec.toFixed(2)
                    : ""}
                </td>
                <td>
                  {item.SoldePrec !== null ? item.SoldePrec.toFixed(2) : ""}
                </td>
              </tr>
            ))}

            {/* Ligne pour les totaux */}
            {totals && (
              <tr className="totals-row">
                <td colSpan={2}><strong>Totaux</strong></td>
                <td>
                  {totals.total_debit !== null
                    ? totals.total_debit.toFixed(2)
                    : ""}
                </td>
                <td>
                  {totals.total_credit !== null
                    ? totals.total_credit.toFixed(2)
                    : ""}
                </td>
                <td></td>
                <td>
                  {totals.total_debit_previous !== null
                    ? totals.total_debit_previous.toFixed(2)
                    : ""}
                </td>
                <td>
                  {totals.total_credit_previous !== null
                    ? totals.total_credit_previous.toFixed(2)
                    : ""}
                </td>
                <td></td>
              </tr>
            )}
          </tbody>
        </table>
      )}

      {/* Message si aucune donnée n'est trouvée */}
      {!loading && filteredData.length === 0 && !error && (
        <p>Aucune donnée trouvée. Veuillez ajuster les filtres ou importer des données.</p>
      )}

      {/* Indicateur de chargement */}
      {loading && <p>Chargement...</p>}
    </div>
  );
};

export default BalanceAuxiliaire;