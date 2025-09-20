import React, { useState, useEffect } from 'react';

const PowerBIEmbed = () => {
  const [loading, setLoading] = useState(true);

  const handleLoad = () => {
    setLoading(false);
  };

  return (
    <div style={styles.container}>
      {/* Main Content */}
      <main style={styles.pageContainer}>
        <header style={styles.header}>
        </header>

        <div style={styles.iframeWrapper}>
          {loading && <div style={styles.loader}>Chargement du rapport...</div>}
          <iframe
            title="Power BI Report"
            src="https://app.powerbi.com/reportEmbed?reportId=ba571c8b-745a-41fe-b9aa-08631aca9839&autoAuth=true&ctid=dbd6664d-4eb9-46eb-99d8-5c43ba153c61"
            frameBorder="0"
            allowFullScreen={true}
            onLoad={handleLoad}
            style={styles.iframe}
          />
        </div>
        <footer style={styles.footer}>
          <p>© 2025 CoExpert.com — Tous droits réservés</p>
        </footer>
      </main>
    </div>
  );
};

const styles = {
  container: {
    display: 'flex',
    minHeight: '100vh',
    backgroundColor: '#f0f4f8',
    fontFamily: "'Segoe UI', Tahoma, Geneva, Verdana, sans-serif",
  },
  sidebar: {
    width: 240,
    backgroundColor: '#0078d4',
    color: '#fff',
    padding: '20px 15px',
    display: 'flex',
    flexDirection: 'column',
  },
  logo: {
    fontSize: '1.8rem',
    fontWeight: 'bold',
    marginBottom: 30,
    color: '#fff',
    textAlign: 'center',
  },
  menu: {
    listStyleType: 'none',
    padding: 0,
    margin: 0,
    flex: 1,
  },
  menuItem: {
    display: 'flex',
    alignItems: 'center',
    padding: '12px 10px',
    marginBottom: 12,
    borderRadius: 8,
    cursor: 'pointer',
    backgroundColor: 'transparent',
    transition: 'background-color 0.3s',
    color: '#fff',
  },
  icon: {
    marginRight: 10,
    display: 'flex',
    alignItems: 'center',
  },
  menuItemHover: {
    backgroundColor: 'rgba(255,255,255,0.2)',
  },
  pageContainer: {
    flex: 1,
    display: 'flex',
    flexDirection: 'column',
    padding: '20px 40px',
  },
  header: {
    marginBottom: 20,
    textAlign: 'center',
  },
  title: {
    margin: 0,
    color: '#0078d4',
    fontSize: '2.5rem',
  },
  subtitle: {
    marginTop: 8,
    color: '#555',
    fontSize: '1.2rem',
  },
  iframeWrapper: {
    position: 'relative',
    width: '100%',
    maxWidth: 1300,
    paddingTop: '47.5%',
    boxShadow: '0 4px 20px rgba(0,0,0,0.1)',
    borderRadius: 13,
    overflow: 'hidden',
    backgroundColor: '#fff',
    alignSelf: 'center',
  },
  iframe: {
    position: 'absolute',
    top: 0,
    left: 0,
    width: '100%',
    height: '100%',
    border: 'none',
    borderRadius: 12,
  },
  loader: {
    position: 'absolute',
    top: '50%',
    left: '50%',
    transform: 'translate(-50%, -50%)',
    fontSize: '1.1rem',
    color: '#0078d4',
    fontWeight: '600',
  },
  footer: {
    marginTop: 40,
    color: '#999',
    fontSize: '0.9rem',
    textAlign: 'center',
  },
};

// Inline SVG Icons
const icons = {
  dashboard: (
    <svg width="20" height="20" fill="white" viewBox="0 0 24 24">
      <path d="M3 13h8V3H3v10zm0 8h8v-6H3v6zm10 0h8v-10h-8v10zm0-18v6h8V3h-8z" />
    </svg>
  ),
  report: (
    <svg width="20" height="20" fill="white" viewBox="0 0 24 24">
      <path d="M3 13h2v-2H3v2zm0 4h2v-2H3v2zm0-8h2V7H3v2zm4 4h14v-2H7v2zm0 4h14v-2H7v2zm0-10v2h14V7H7z" />
    </svg>
  ),
  settings: (
    <svg width="20" height="20" fill="white" viewBox="0 0 24 24">
      <path d="M19.14,12.94a7.39,7.39,0,0,0,.05-.94,7.39,7.39,0,0,0-.05-.94l2.11-1.65a.5.5,0,0,0,.12-.64l-2-3.46a.5.5,0,0,0-.6-.22L16.9,6.14a7.37,7.37,0,0,0-1.63-.94L15,2.5a.5.5,0,0,0-.5-.5H9.5A.5.5,0,0,0,9,2.5L8.73,5.2A7.37,7.37,0,0,0,7.1,6.14L4.33,5.03a.5.5,0,0,0-.6.22l-2,3.46a.5.5,0,0,0,.12.64L3.9,11.06a7.39,7.39,0,0,0-.05.94,7.39,7.39,0,0,0,.05.94l-2.11,1.65a.5.5,0,0,0-.12.64l2,3.46a.5.5,0,0,0,.6.22l2.77-1.11a7.37,7.37,0,0,0,1.63.94L9,21.5a.5.5,0,0,0,.5.5h5a.5.5,0,0,0,.5-.5l.27-2.7a7.37,7.37,0,0,0,1.63-.94l2.77,1.11a.5.5,0,0,0,.6-.22l2-3.46a.5.5,0,0,0-.12-.64ZM12,15.5A3.5,3.5,0,1,1,15.5,12,3.5,3.5,0,0,1,12,15.5Z" />
    </svg>
  ),
};

export default PowerBIEmbed;
