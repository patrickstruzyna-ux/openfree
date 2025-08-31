// frontend/js/app.js
// Haupt-JavaScript-Datei für die UI-Logik der Anwendung

// Warte bis das DOM vollständig geladen ist
document.addEventListener('DOMContentLoaded', () => {
    // DOM-Elementreferenzen
    const greetingBtn = document.getElementById('getGreetingBtn');
    const greetingResult = document.getElementById('greetingResult');
    const metricsBtn = document.getElementById('getMetricsBtn');
    const metricsResult = document.getElementById('metricsResult');
    const apiStatus = document.getElementById('apiStatus');

    // Basis-URL für API-Endpunkte (angepasst an Entwicklung/Produktion)
    const API_BASE_URL = window.location.origin;

    /**
     * Aktualisiert den API-Statusindikator
     * @param {boolean} isOnline - Status der API-Verbindung
     */
    function updateApiStatus(isOnline) {
        apiStatus.textContent = isOnline ? 'API: Verbunden' : 'API: Fehler';
        apiStatus.className = isOnline ? 'status-online' : 'status-offline';
    }

    /**
     * Verarbeitet API-Antworten und gibt das JSON-Ergebnis zurück
     * @param {Response} response - Fetch-API Response-Objekt
     * @returns {Promise<Object>} Geparste JSON-Daten
     * @throws {Error} Bei nicht erfolgreicher Antwort
     */
    async function handleResponse(response) {
        if (!response.ok) {
            const error = await response.text();
            throw new Error(`API-Fehler: ${response.status} - ${error}`);
        }
        return response.json();
    }

    /**
     * Ruft die Begrüßungsnachricht vom Backend ab
     */
    async function fetchGreeting() {
        try {
            const response = await fetch(`${API_BASE_URL}/`);
            const data = await handleResponse(response);
            greetingResult.textContent = data.message;
            updateApiStatus(true);
        } catch (error) {
            console.error('Fehler beim Abrufen der Begrüßung:', error);
            greetingResult.textContent = 'Fehler: ' + error.message;
            updateApiStatus(false);
        }
    }

    /**
     * Ruft Prometheus-Metriken vom Backend ab
     */
    async function fetchMetrics() {
        try {
            const response = await fetch(`${API_BASE_URL}/metrics`);
            if (!response.ok) throw new Error(`Status ${response.status}`);
            
            const metrics = await response.text();
            metricsResult.textContent = metrics;
            updateApiStatus(true);
        } catch (error) {
            console.error('Fehler beim Abrufen der Metriken:', error);
            metricsResult.textContent = 'Fehler: ' + error.message;
            updateApiStatus(false);
        }
    }

    // Event-Listener für UI-Interaktionen
    if (greetingBtn) {
        greetingBtn.addEventListener('click', fetchGreeting);
    }

    if (metricsBtn) {
        metricsBtn.addEventListener('click', fetchMetrics);
    }

    // Initialer API-Verbindungscheck
    fetchGreeting().catch(() => updateApiStatus(false));
});