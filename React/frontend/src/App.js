import './styles/App.css';
import logo from './assets/2logoo.png';
import photo from './assets/photoPrin.png';
import { Route, Routes, useNavigate } from "react-router-dom";
import ComptabilitePage from "./pages/ComptabilitePage";
import TestFecPage from "./pages/TestFecPage";
import SituationComptablePage from "./pages/SituationComptablePage";
import BilanParametresTable from './pages/BilanParametresTable';
import PowerBIEmbed from './powerbi';  // adapte le chemin selon où tu l'as mis


function App() {
  const navigate = useNavigate();

  // Navigation function for clicking the logo
  const handleLogoClick = () => {
    navigate("/"); // Redirect to the homepage
  };

  const handleSelectChange = (value) => {
    if (value === "3") {
      navigate("/comptabilite"); // Redirect to the FEC page
    } else if (value === "2") {
      navigate("/testfec"); // Redirect to the TestFec page
    } else if (value === "4") {
      navigate("/situation-comptable"); // Redirect to the Situation Comptable page
    }
  };

  const handleParametresChange = (value) => {
    if (value === "1") {
      navigate("/bilan-parametres"); // Redirect to BilanParametresTable
    } else if (value === "2") {
      navigate("/resultats-parametres"); // Redirect to another page for "Paramètres États de Résultats"
    }
  };

  return (
    <div className="App">
      <div className="main">
        {/* Navigation bar */}
        <nav className='navbar'>
          <img
            src={logo}
            alt="title"
            height="60"
            width="200"
            className="logo"
            onClick={handleLogoClick} // ✅ Use as an event handler
            style={{ cursor: "pointer" }} // Optional: Show clickable cursor
          />
          <ul>
            <li>
              <a href="#">ABOUT US</a>
            </li>
            <li>
              <a>
                <select
                  name="SOLUTIONS"
                  id="solutionSelect"
                  className="solution-select"
                  onChange={(e) => handleSelectChange(e.target.value)}
                >
                  <option value="1">SOLUTIONS</option>
                  <option value="2">TEST DE CONFORMITÉ</option>
                  <option value="3">NAVIGUER DANS LE FEC</option>
                  <option value="4">SITUATION COMPTABLE</option>
                </select>
              </a>
            </li>
            <li>
              <a href="#">SERVICES</a>
              
            </li>
            <li>
              <a>
                <select
                  name="PARAMETRES"
                  id="parametresSelect"
                  className=".nav-buttonn"
                  onChange={(e) => handleParametresChange(e.target.value)}
                >
                  <option value="">PARAMETRES</option>
                  <option value="1">Paramètres Bilan</option>
                 
                </select>
              </a>
            </li>
          </ul>
                 <li>   
                   <button
                    onClick={() => navigate("/dashboard")}
                     className="nav-button"
                      aria-label="Accéder au Dashboard Power BI"
                     >
                    Dashboard Financier
                    </button>
                  </li>
                  
        </nav>

        {/* Routes */}
        <Routes>
          <Route
            path="/"
            element={
              <div>
                <div className="text-content">
                  <h1>
                    Révélez l'ingéniosité <br /> cachée du FEC
                  </h1>
                  <div className="text">
                    <p>
                      CoExpert.com est une plateforme dédiée à l'Intelligence
                      Comptable,
                      <br /> spécialement conçue pour les experts du secteur
                      financier.
                      <br /> Elle permet d'analyser en profondeur le Fichier des
                      Ecritures Comptables
                      <br /> afin de sécuriser et améliorer les processus
                      comptables, la gestion
                      <br /> fiscale et les ressources financières des
                      entreprises, tout en optimisant
                      <br /> les prises de décision et les investissements.
                      <br />
                    </p>
                    <a href="#" className="contact-btn">
                      CONTACT US
                    </a>
 

                  </div>
                </div>

                <div>
                  <img
                    src={photo}
                    alt="Hero Image"
                    height="380"
                    width="560"
                    className="hero-image"
                    
                  />
                </div>
              </div>
            }
          />
          <Route path="/comptabilite" element={<ComptabilitePage />} />
          <Route path="/testfec" element={<TestFecPage />} />
          <Route path="/situation-comptable" element={<SituationComptablePage />} />
          <Route path="/bilan-parametres" element={<BilanParametresTable />} />
          <Route path="/dashboard" element={<PowerBIEmbed />} />

          {/* Add another route for "Paramètres États de Résultats" when needed */}
        </Routes>
      </div>
    </div>
  );
  
}

export default App;