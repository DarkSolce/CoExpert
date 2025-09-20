import React, { useState } from "react";
import api from "../api"; // Assurez-vous que ce fichier est configuré correctement pour Axios ou Fetch API
import "../styles/SituationComp.css";

const BilanTable = () => {
  const [data, setData] = useState([]);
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
      const response = await api.get("/bilan-structure", { params });

      if (response.data && response.data.categories) {
        setData(response.data.categories);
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

  const actifs = data.find((category) => category.type === "Actifs");
  const passifs = data.find((category) => category.type === "Passifs");

  return (
    <div className="container">
      {!data.length ? (
        <div className="filter-section">
          <form onSubmit={handleImport} className="import-form">
            <div className="form-group">
              <h2>Bilan</h2>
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
        <div className="table-section-bilan">
          {error && <p className="error">{error}</p>}
          {loading && <p>Chargement...</p>}

          {!loading && (
            <>
              <div className="bilan-tables">
                <div className="bilan-columns">
                  {/* Colonne des Actifs */}
                  <div className="bilan-column">
                    <h3>Actifs</h3>
                    {actifs?.principal_categories.map((principalCategory, principalIndex) => (
                      <div key={principalIndex} className="bilan-principal-category">
                        <h4>{principalCategory.name || "Non spécifié"} :</h4>
                        {principalCategory.subcategories.map((subcategory, subcategoryIndex) => (
                          <div key={subcategoryIndex} className="bilan-section">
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
                                    <td style={{ textAlign: "right" }}>
                                      {item.montant_n_1
                                        ? parseFloat(item.montant_n_1).toLocaleString("fr-FR") + " €"
                                        : "Montant N-1 non disponible"}
                                    </td>
                                  </tr>
                                ))}
                              </tbody>
                            </table>
                          </div>
                        ))}
                      </div>
                    ))}
                  </div>

                  {/* Colonne des Passifs */}
                  <div className="bilan-column">
                    <h3>Passifs</h3>
                    {passifs?.principal_categories.map((principalCategory, principalIndex) => (
                      <div key={principalIndex} className="bilan-principal-category">
                        <h4>{principalCategory.name || "Non spécifié"} :</h4>
                        {principalCategory.subcategories.map((subcategory, subcategoryIndex) => (
                          <div key={subcategoryIndex} className="bilan-section">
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
                                    <td style={{ textAlign: "right" }}>
                                      {item.montant_n_1
                                        ? parseFloat(item.montant_n_1).toLocaleString("fr-FR") + " €"
                                        : "Montant N-1 non disponible"}
                                    </td>
                                  </tr>
                                ))}
                              </tbody>
                            </table>
                          </div>
                        ))}
                      </div>
                    ))}
                  </div>
                </div>
              </div>

              {/* Totaux des Actifs et Passifs en dessous */}
              <div className="totaux-ligne">
                <div className="totaux-item">
                  <ul>
                  <li><p>TOTAL ACTIFS : <span>{parseFloat(actifs?.total.current).toLocaleString("fr-FR")} €</span></p></li>
                  <li><p>TOTAL ACTIFS N-1 : <span>{parseFloat(actifs?.total.previous).toLocaleString("fr-FR")} €</span></p></li>  
                  </ul>
                </div>
                <div className="totaux-item">
                  <ul>
                  <li> <p>TOTAL PASSIFS : <span>{parseFloat(passifs?.total.current).toLocaleString("fr-FR")} €</span></p></li> 
                  <li> <p>TOTAL PASSIFS N-1 : <span>{parseFloat(passifs?.total.previous).toLocaleString("fr-FR")} €</span></p></li>  
                  </ul>
                </div>
              </div>
            </>
          )}
        </div>
      )}
    </div>
  );
};

export default BilanTable;