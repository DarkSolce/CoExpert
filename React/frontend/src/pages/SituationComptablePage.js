import React, { useState } from "react";
import BilanTable from "./BilanTable"; // Assurez-vous que BilanTable est bien exporté par défaut
import EtatsResultats from "./EtatsResultats"; // Assurez-vous que EtatsResultats est bien exporté par défaut
import "../styles/SituationComp.css";

const SituationComptablePage = () => {
  const [activeSection, setActiveSection] = useState("bilan"); // Harmoniser avec les valeurs des boutons

  // Fonction pour changer de section
  const handleSectionChange = (section) => {
    setActiveSection(section);
  };

  return (
    <div className="situation-comptable-page">
      <nav className="situation-comptable-nav">
        <ul>
          <li>
            <h3>Situation Comptable</h3>
          </li>
          {/* Navigation pour basculer entre les sections */}
          <li>
            <ul className="nav-list">
              <li>
                <button
                  className={`btn ${activeSection === "bilan" ? "active" : ""}`}
                  onClick={() => handleSectionChange("bilan")}
                >
                  Bilan
                </button>
              </li>
              <li>
                <button
                  className={`btn ${activeSection === "etatsResultats" ? "active" : ""}`}
                  onClick={() => handleSectionChange("etatsResultats")}
                >
                  États de Résultats
                </button>
              </li>
            </ul>
          </li>
        </ul>
      </nav>

      {/* Affichage dynamique de la section active */}
      <div className="situation-comptable-content">
        {activeSection === "bilan" && <BilanTable />} {/* Corrigé pour correspondre à la valeur */}
        {activeSection === "etatsResultats" && <EtatsResultats />}
      </div>
    </div>
  );
};

export default SituationComptablePage;