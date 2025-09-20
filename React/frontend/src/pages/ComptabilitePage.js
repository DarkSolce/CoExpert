import React, { useState } from "react";
import Balance from "./Balance";
import BalanceAuxiliaire from "./BalanceAuxiliaire";
import Journal from "./Journal";
import GrandLivre from "./GrandLivre";
import EcrituresFECPage from "./EcrituresFECPage";
import "../styles/navigFec.css"; // Assurez-vous que le chemin est correct


const ComptabilitePage = () => {
  const [activeSection, setActiveSection] = useState("balance");

  // Fonction pour changer de section
  const handleSectionChange = (section) => {
    setActiveSection(section);
  };

  return (
    <div className="comptabilite-page">
      <nav className="comptabilite-nav">
      <ul>
      <li> <h3>Naviguer dans le FEC</h3> </li>
      {/* Navigation pour basculer entre les sections */}
      <li>
      <ul className="nav-list">
       {/* <li> <button className="btn" onClick={() => handleSectionChange("ecrituresFECPage")}>
          Écritures FEC
        </button></li> */}
        <li> <button className="btn" onClick={() => handleSectionChange("balance")}>
          Balance
        </button></li>
        <li> <button className="btn" onClick={() => handleSectionChange("balanceAuxiliaire")}>
          Balance Auxiliaire
        </button></li>
        <li> <button className="btn" onClick={() => handleSectionChange("journal")}>
          Journal
        </button></li>
        <li> <button className="btn" onClick={() => handleSectionChange("grandLivre")}>
          Grand Livre
        </button></li>
        </ul>
        </li>
        </ul>
      </nav>

      {/* Affichage dynamique de la section active */}
      <div className="comptabilite-content">
       {/*  {activeSection === "ecrituresFECPage" && <EcrituresFECPage />} */}
        {activeSection === "balance" && <Balance />}
        {activeSection === "balanceAuxiliaire" && <BalanceAuxiliaire />}
        {activeSection === "grandLivre" && <GrandLivre />}
        {activeSection === "journal" && <Journal />}
      </div>
    </div>
  );
};

export default ComptabilitePage;