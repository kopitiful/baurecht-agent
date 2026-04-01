# 🏢 NRW Bauordnung Scraping Agent

Ein automatisierter Agenten zur Erfassung von Bauordnungen aller Gemeinden in Nordrhein-Westfalen.

## 🎯 Funktionen

- ✅ Automatisches Durchsuchen von Gemeinde-Websites
- ✅ PDF-Erkennung und Download
- ✅ Fehlerbehandlung & Logging
- ✅ Fortschritts-Dashboard
- ✅ Browser-Automation für komplexe Websites
- ✅ CSV-Export der Ergebnisse

## 📋 Voraussetzungen

```bash
# Python 3.8+
python --version

# Installiere Dependencies
pip install requests playwright
playwright install chromium
```

## 🚀 Verwendung

### Option 1: Einfacher HTTP-basierter Agent

```bash
python bauordnung_agent.py
```

**Ausgang:**
```
============================================================
NRW BAUORDNUNG SCRAPING AGENT
============================================================

▶ Starte Download von 35 Gemeinden...

[1/35] Verarbeite Köln...
  [✓] OK
[2/35] Verarbeite Düsseldorf...
  [✓] OK
...

============================================================
ZUSAMMENFASSUNG
============================================================
✓ Erfolgreich: 28
✗ Fehler: 4
⚠ Nicht gefunden: 2
⊘ Übersprungen: 1

Ausgabeverzeichnis: ./bauordnungen_nrw
✓ Log gespeichert: bauordnungen_nrw/download_log.csv
```

### Option 2: Browser-Automation (für komplexe JS-Websites)

```bash
python bauordnung_agent_advanced.py
```

## 📊 Dashboard

Öffne das interaktive Monitoring-Dashboard:

```bash
open dashboard.html
# oder
firefox dashboard.html
```

**Features:**
- Live-Fortschrittsanzeige
- Status-Tabelle
- Download-Kontrollen
- CSV-Export

## 📁 Ausgabeverzeichnis-Struktur

```
bauordnungen_nrw/
├── Köln_Bauordnung.pdf
├── Düsseldorf_Bauordnung.pdf
├── Dortmund_Bauordnung.pdf
├── ...
└── download_log.csv
```

## 📊 Log-Format

`download_log.csv` enthält:

```csv
timestamp,gemeinde,status,url,filename,error
2024-01-15T10:30:45.123456,Köln,success,https://...,Köln_Bauordnung.pdf,
2024-01-15T10:31:02.456789,Düsseldorf,success,https://...,Düsseldorf_Bauordnung.pdf,
2024-01-15T10:31:15.789012,Essen,error,https://...,,,Connection timeout
```

## 🔧 Konfiguration

Bearbeite die Datei `config.json`:

```json
{
  "timeout": 10,
  "rate_limit_seconds": 1,
  "headless_browser": true,
  "max_retries": 3,
  "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
  "output_directory": "./bauordnungen_nrw",
  "gemeinden": [
    "Köln",
    "Düsseldorf",
    "Dortmund"
  ]
}
```

## 🔍 Wie der Agent funktioniert

### Phase 1: Datenerfassung
```
Gemeinde → Versuche URL Patterns → HTTP Request
           ↓
         PDF gefunden?
           ├─ JA → Download
           └─ NEIN → Nächste URL
```

### Phase 2: Download
```
PDF URL → HTTP GET Request → Speichern zu Datei → Log eintrag
```

### Phase 3: Fehlerbehandlung
```
Fehler auftreten?
  ├─ Timeout → Retry 3x
  ├─ 404 → Skip
  ├─ 500 → Fehler loggen
  └─ Netzwerk → Fallback Browser
```

## 🛠️ Erweiterte Optionen

### Nur bestimmte Gemeinden durchsuchen

```python
gemeinden = ["Köln", "Düsseldorf", "Aachen"]
agent.run_for_cities(gemeinden)
```

### Mit Proxy

```python
agent.session.proxies = {
    'http': 'http://proxy.example.com:8080',
    'https': 'https://proxy.example.com:8080',
}
```

### Headless Browser-Modus

```python
browser = await agent.browser.launch(headless=False)
# Nützlich zum Debuggen
```

## 📈 Beispiel-Ergebnisse

Nach Ausführung sollten ungefähr folgende Ergebnisse erreicht werden:

| Kategorie | Erwartung |
|-----------|-----------|
| Erfolgreich downloaded | 70-80% |
| Nicht auf Website vorhanden | 10-15% |
| Fehler beim Download | 5-10% |
| Timeouts/Netzwerkfehler | 2-5% |

## 🐛 Troubleshooting

### Problem: "Connection timeout"
**Lösung:** Rate Limit erhöhen oder Timeout-Wert vergrößern
```python
agent.timeout = 20  # Statt 10
```

### Problem: "Browser headless=True funktioniert nicht"
**Lösung:** Playwright neu installieren
```bash
pip install --upgrade playwright
playwright install
```

### Problem: "PDF-Links werden nicht gefunden"
**Lösung:** Schalte auf Browser-Automation um
```bash
python bauordnung_agent_advanced.py
```

## 📝 Logging

Detailliertes Logging aktivieren:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 🔐 Rechtliche Hinweise

Beachte beim Scraping:
- ✅ Überprüfe die `robots.txt` der Websites
- ✅ Nutze angemessene Verzögerungen (Rate Limiting)
- ✅ Respektiere die Nutzungsbedingungen
- ✅ Verwende einen aussagekräftigen User-Agent

Die meisten deutschen Behördenseiten erlauben angemessenes Scraping.

## 🎓 Lernpunkte

Dieser Agent demonstriert:

1. **HTTP-Requests & Web Scraping**
   - `requests` Library
   - URL-Handling
   - User-Agent Headers

2. **Async/Await & Browser-Automation**
   - Playwright async API
   - Headless Chrome
   - JavaScript-rendern

3. **Fehlerbehandlung & Logging**
   - Try/Except Blöcke
   - CSV-Logging
   - Retry-Logik

4. **Dateioperationen**
   - PDF-Download
   - Dateisystem-Management
   - Path-Handling

5. **Frontend-Integration**
   - HTML/CSS Dashboard
   - JavaScript Simulation
   - Export-Funktionen

## 📚 Weitere Verbesserungen

- [ ] OCR für gescannte PDFs
- [ ] Text-Extraktion aus PDFs für Volltext-Suche
- [ ] Datenbank-Integration (SQLite, PostgreSQL)
- [ ] Web-Interface mit Flask/FastAPI
- [ ] Scheduled Runs mit Cron/APScheduler
- [ ] Email-Benachrichtigungen
- [ ] Differenzielles Update (nur neue Docs)

## 📞 Support

Bei Fragen oder Problemen:
1. Überprüfe das Log: `bauordnungen_nrw/download_log.csv`
2. Aktiviere Debug-Logging
3. Versuche mit einzelnen Gemeinden
4. Überprüfe die Netzwerkverbindung

---

**Happy Scraping!** 🚀
