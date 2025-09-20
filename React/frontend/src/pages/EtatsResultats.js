import React, { useState } from "react";
import api from "../api"; // Assurez-vous que ce fichier est configuré correctement pour Axios ou Fetch API
import "../styles/SituationComp.css";

const EtatResultatTable = () => {
  const [data, setData] = useState([]);
  const [calculs, setCalculs] = useState({});
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const [siren, setSiren] = useState("");
  const [annee, setAnnee] = useState("");

  const currentYear = new Date().getFullYear();

  const fetchData = async () => {
    setLoading(true);
    setError(null);

    try {
      const params = { siren, annee };
      const response = await api.get("/etat-resultats", { params });

      if (response.data && response.data.categories) {
        setData(response.data.categories);
        setCalculs(response.data.calculs);
      } else {
        throw new Error("Les données retournées ne sont pas valides.");
      }
    } catch (err) {
      setError(err.response?.data?.detail || err.message || "Une erreur est survenue.");
    } finally {
      setLoading(false);
    }
  };

  const handleImport = (e) => {
    e.preventDefault();

    if (!siren || !annee) {
      setError("Veuillez renseigner le SIREN et sélectionner une année.");
      setData([]);
      return;
    }

    const sirenRegex = /^\d{9}$/;
    if (!sirenRegex.test(siren)) {
      setError("Le SIREN doit être un numéro de 9 chiffres.");
      setData([]);
      return;
    }

    fetchData();
  };

  const handleSirenChange = (e) => {
    const value = e.target.value;
    if (/^\d*$/.test(value) && value.length <= 9) {
      setSiren(value);
    }
  };

  // Filtrer les catégories pour les produits et les charges
  const produits = data.filter((category) => category.type.includes("Produits"));
  const charges = data.filter((category) => category.type.includes("Charges"));

  return (
    <div className="container">
      {!data.length ? (
        // Formulaire pour importer les données
        <div className="filter-section">
          <form onSubmit={handleImport} className="import-form">
            <div className="form-group">
              <h2>États des Résultats</h2>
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
                {[...Array(10)].map((_, i) => (
                  <option key={i} value={currentYear - i}>
                    {currentYear - i}
                  </option>
                ))}
              </select>
            </div>
            <button type="submit" className="btn-form">
              Importer
            </button>
          </form>
        </div>
      ) : (
        // Affichage des tableaux Produits et Charges
        <div className="table-section">
          {error && <p className="error">{error}</p>}

          {loading && <p>Chargement...</p>}

          {!loading && (
            <div className="etat-resultat-container">
              <div className="etat-resultat-columns">
                {/* Tableau Produits */}
                <div className="etat-resultat-column">
                  <h3>Produits</h3>
                  {produits.map((category, categoryIndex) => (
                    <div key={categoryIndex} className="etat-resultat-section">
                      <h4>{category.type}</h4>
                      {category.subcategories.map((subcategory, subcategoryIndex) => (
                        <div key={subcategoryIndex}>
                          <h5>{subcategory.name || "Non spécifié"} :</h5>
                          <table>
                            <tbody>
                              {subcategory.items.map((item, itemIndex) => (
                                <tr key={itemIndex}>
                                  <td>{item.name || "Nom non disponible"}</td>
                                  <td style={{ textAlign: "right" }}>
                                    {item.montant
                                      ? parseFloat(item.montant).toLocaleString("fr-FR") + " €"
                                      : "Montant non disponible"}
                                  </td>
                                </tr>
                              ))}
                            </tbody>
                          </table>
                        </div>
                      ))}
                      <p className="category-total">
                        TOTAL {category.type.toUpperCase()} :{" "}
                        <span>{parseFloat(category.total).toLocaleString("fr-FR")} €</span>
                      </p>
                    </div>
                  ))}
                  {/* Total des produits */}
                  <p className="grand-total">
                    TOTAL DES PRODUITS :{" "}
                    <span>{parseFloat(calculs.total_produits).toLocaleString("fr-FR")} €</span>
                  </p>
                </div>

                {/* Tableau Charges */}
                <div className="etat-resultat-column">
                  <h3>Charges</h3>
                  {charges.map((category, categoryIndex) => (
                    <div key={categoryIndex} className="etat-resultat-section">
                      <h4>{category.type}</h4>
                      {category.subcategories.map((subcategory, subcategoryIndex) => (
                        <div key={subcategoryIndex}>
                          <h5>{subcategory.name || "Non spécifié"} :</h5>
                          <table>
                            <tbody>
                              {subcategory.items.map((item, itemIndex) => (
                                <tr key={itemIndex}>
                                  <td>{item.name || "Nom non disponible"}</td>
                                  <td style={{ textAlign: "right" }}>
                                    {item.montant
                                      ? parseFloat(item.montant).toLocaleString("fr-FR") + " €"
                                      : "Montant non disponible"}
                                  </td>
                                </tr>
                              ))}
                            </tbody>
                          </table>
                        </div>
                      ))}
                      <p className="category-total">
                        TOTAL {category.type.toUpperCase()} :{" "}
                        <span>{parseFloat(category.total).toLocaleString("fr-FR")} €</span>
                      </p>
                    </div>
                  ))}
                  {/* Total des charges */}
                  <p className="grand-total">
                    TOTAL DES CHARGES :{" "}
                    <span>{parseFloat(calculs.total_charges).toLocaleString("fr-FR")} €</span>
                  </p>
                </div>
              </div>

              {/* Résultats intermédiaires */}
              <div className="resultats-intermediaires">
                <p>
                  <strong>Résultat d'exploitation : </strong>
                  <span>{parseFloat(calculs.resultat_exploitation).toLocaleString("fr-FR")} €</span>
                </p>
                <p>
                  <strong>Résultat financier : </strong>
                  <span>{parseFloat(calculs.resultat_financier).toLocaleString("fr-FR")} €</span>
                </p>
                <p>
                  <strong>Résultat exceptionnel : </strong>
                  <span>{parseFloat(calculs.resultat_exceptionnel).toLocaleString("fr-FR")} €</span>
                </p>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default EtatResultatTable;