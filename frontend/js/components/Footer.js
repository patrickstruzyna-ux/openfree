/**
 * Footer-Komponente für die Anwendung
 * Enthält Copyright-Hinweis, Impressum und Datenschutzlinks
 * @param {Object} props - Komponenteneigenschaften
 * @param {string} [props.companyName="Meine Firma GmbH"] - Firmenname für Copyright
 * @param {number} [props.startYear=2023] - Erstveröffentlichungsjahr
 * @returns {JSX.Element} Footer-Element
 */
function Footer({ 
  companyName = "Meine Firma GmbH", 
  startYear = 2023 
}) {
  const currentYear = new Date().getFullYear();
  const copyrightYear = currentYear > startYear 
    ? `${startYear} - ${currentYear}` 
    : startYear;

  return (
    <footer className="footer bg-gray-100 py-6 px-4 border-t border-gray-200">
      <div className="container mx-auto flex flex-col md:flex-row justify-between items-center">
        <div className="mb-4 md:mb-0">
          <p className="text-gray-600 text-sm">
            &copy; {copyrightYear} {companyName}. Alle Rechte vorbehalten.
          </p>
        </div>
        
        <nav className="flex flex-wrap justify-center gap-4">
          <a 
            href="/imprint" 
            className="text-gray-700 hover:text-blue-600 text-sm transition-colors duration-200"
            aria-label="Impressum"
          >
            Impressum
          </a>
          <a 
            href="/privacy" 
            className="text-gray-700 hover:text-blue-600 text-sm transition-colors duration-200"
            aria-label="Datenschutzerklärung"
          >
            Datenschutz
          </a>
          <a 
            href="/contact" 
            className="text-gray-700 hover:text-blue-600 text-sm transition-colors duration-200"
            aria-label="Kontakt"
          >
            Kontakt
          </a>
        </nav>
      </div>
    </footer>
  );
}

export default Footer;