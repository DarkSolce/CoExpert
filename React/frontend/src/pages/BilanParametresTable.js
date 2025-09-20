import React, { useState, useEffect } from "react";
import api from "../api";
import "../styles/parametres.css";

const BilanParametresTable = () => {
  const [data, setData] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // État pour suivre si une nouvelle ligne est en cours d'ajout
  const [isAdding, setIsAdding] = useState(false);

  // Fonction pour récupérer les données
  const fetchData = async () => {
    setLoading(true);
    setError(null);

    try {
      const response = await api.get("/bilan-parametres"); // Appel API
      setData(response.data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  // Charger les données au montage du composant
  useEffect(() => {
    fetchData();
  }, []);

  // Ajouter une ligne vide pour permettre l'ajout
  const handleAddRow = () => {
    setData([
      ...data,
      {
        id: null, // ID temporaire pour identifier la nouvelle ligne
        code_range: "",
        category: "",
        main_subcategory: "",
        secondary_subcategory: "",
        isNew: true, // Marqueur pour identifier une nouvelle ligne
      },
    ]);
    setIsAdding(true);
  };

  // Gérer les modifications dans une cellule
  const handleCellChange = (e, id, field) => {
    const { value } = e.target;
    setData(
      data.map((item) =>
        item.id === id || item.isNew
          ? { ...item, [field]: value }
          : item
      )
    );
  };

  // Enregistrer une nouvelle ligne ou une modification
  const handleSaveRow = async (item) => {
    try {
      if (item.isNew) {
        // Si c'est une nouvelle ligne, insérez-la dans la base de données
        const response = await api.post("/bilan-parametres", item);
        setData(
          data.map((row) =>
            row.isNew && row === item
              ? { ...response.data, isNew: false }
              : row
          )
        );
      } else {
        // Sinon, mettez à jour l'existant
        const response = await api.put(`/bilan-parametres/${item.id}`, item);
        setData(
          data.map((row) =>
            row.id === item.id ? { ...response.data } : row
          )
        );
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setIsAdding(false);
    }
  };

  // Supprimer une ligne
  const handleDeleteRow = async (id) => {
    if (!id) {
      // Si l'ID est null, c'est une ligne temporaire, donc on la retire sans API
      setData(data.filter((item) => item.id !== id));
      return;
    }
    try {
      await api.delete(`/bilan-parametres/${id}`);
      setData(data.filter((item) => item.id !== id));
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div className="container-bilan-parametres">
      {/* Titre */}
      <h2>Paramètres Bilan</h2>

      {/* Bouton Ajouter */}
      <button onClick={handleAddRow} className="btn-add">
        Ajouter
      </button>

      {error && <p className="error">{error}</p>}

      {/* Tableau des données */}
      {data.length > 0 ? (
        <table className="tableau-style">
          <thead>
            <tr>
              <th>Code Range</th>
              <th>Category</th>
              <th>Main Subcategory</th>
              <th>Secondary Subcategory</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {data.map((item) => (
              <tr key={item.id || Math.random()}>
                <td>
                  <input
                    type="text"
                    value={item.code_range}
                    onChange={(e) => handleCellChange(e, item.id, "code_range")}
                  />
                </td>
                <td>
                  <input
                    type="text"
                    value={item.category}
                    onChange={(e) => handleCellChange(e, item.id, "category")}
                  />
                </td>
                <td>
                  <input
                    type="text"
                    value={item.main_subcategory}
                    onChange={(e) =>
                      handleCellChange(e, item.id, "main_subcategory")
                    }
                  />
                </td>
                <td>
                  <input
                    type="text"
                    value={item.secondary_subcategory}
                    onChange={(e) =>
                      handleCellChange(e, item.id, "secondary_subcategory")
                    }
                  />
                </td>
                <td>
                  <button
                    onClick={() => handleSaveRow(item)}
                    disabled={!item.code_range || !item.category}
                  >
                    {item.isNew ? "Enregistrer" : "Modifier"}
                  </button>
                  <button onClick={() => handleDeleteRow(item.id)}>
                    Supprimer
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      ) : (
        !loading && <p>Aucune donnée trouvée. Cliquez sur "Ajouter" pour commencer.</p>
      )}
      {loading && <p>Chargement...</p>}
    </div>
  );
};

export default BilanParametresTable;