import React, { useState } from "react";
import api from "../api";
import "../styles/testFec.css";

const TestFecPage = () => {
  const [file, setFile] = useState(null);
  const [planComptable, setPlanComptable] = useState("");
  const [typeRevenus, setTypeRevenus] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [detailedErrors, setDetailedErrors] = useState([]); // Pour gérer les erreurs détaillées

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0];
    if (selectedFile && !selectedFile.name.endsWith(".txt")) {
      alert("Seuls les fichiers .txt sont acceptés !");
      setFile(null); // Réinitialiser le fichier si l'extension n'est pas valide
      e.target.value = ""; // Réinitialiser l'input file
    } else {
      setFile(selectedFile);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!file || !planComptable || !typeRevenus) {
      alert("Veuillez remplir tous les champs !");
      return;
    }

    const formData = new FormData();
    formData.append("file", file);

    // Ajouter les query params à l'URL
    const queryParams = new URLSearchParams({
      plan_comptable: planComptable,
      type_revenus: typeRevenus,
    });

    try {
      setLoading(true);
      setResult(null);
      setDetailedErrors([]); // Réinitialiser les erreurs détaillées

      // Inclure les query params dans l'URL
      const response = await api.post(`/validate?${queryParams.toString()}`, formData, {
        headers: {
          "Content-Type": "multipart/form-data",
        },
      });

      setResult(response.data); // Résultat du serveur
      if (response.data.errors) {
        setDetailedErrors(response.data.errors); // Capturer les erreurs détaillées
      }
    } catch (err) {
      console.error("Erreur API :", err.response?.data || err.message);
      setResult(err.response?.data || { message: "Une erreur s'est produite." }); // Stocker les résultats d'erreur
      setDetailedErrors(err.response?.data?.errors || []); // Capturer les erreurs détaillées
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="testpage">
      <section className="test-fec-page">
        <h1>Test de Conformité</h1>
        <p>
          Validez votre fichier FEC en le téléchargeant et en sélectionnant les
          options nécessaires.
        </p>
        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label htmlFor="fileUpload">Téléchargez votre fichier FEC :</label>
            <input
              type="file"
              id="fileUpload"
              onChange={handleFileChange}
              required
            />
          </div>
          <div className="form-group">
            <label htmlFor="planComptable">Type de plan comptable :</label>
            <select
              id="planComptable"
              value={planComptable}
              onChange={(e) => setPlanComptable(e.target.value)}
              required
            >
              <option value="">Sélectionnez un plan comptable</option>
              <option value="PC Général">PC Général</option>
              <option value="PC Assurance et Capitalisation">
                PC Assurance et Capitalisation
              </option>
              <option value="PC établissement de crédit">
                PC établissement de crédit
              </option>
              <option value="PC établissements d'investissement">
                PC établissements d'investissement
              </option>
            </select>
          </div>
          <div className="form-group">
            <label htmlFor="typeRevenus">Type de revenus :</label>
            <select
              id="typeRevenus"
              value={typeRevenus}
              onChange={(e) => setTypeRevenus(e.target.value)}
              required
            >
              <option value="">Sélectionnez un type de revenus</option>
              <option value="BIC IS">BIC IS</option>
              <option value="BNC ou BA Droit commercial">
                BNC ou BA Droit commercial
              </option>
              <option value="BA Trésorerie">BA Trésorerie</option>
              <option value="BNC trésorerie">BNC trésorerie</option>
            </select>
          </div>
          <button className="btn-test" type="submit" disabled={loading}>
            {loading ? "Validation en cours..." : "Valider"}
          </button>
        </form>

        {/* Affichage des résultats dans une carte */}
        {result && (
          <div
            className={`result-card ${
              result.status === "error" ? "result-card-error" : "result-card-success"
            }`}
          >
            <h2>Résultat :</h2>
            <p>{result.message}</p>
            {detailedErrors.length > 0 && (
              <ul>
                {detailedErrors.map((err, index) => (
                  <li key={index}>{err}</li>
                ))}
              </ul>
            )}
          </div>
        )}
      </section>
    </div>
  );
};

export default TestFecPage;