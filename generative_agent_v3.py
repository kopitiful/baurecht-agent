#!/usr/bin/env python3
"""
Generativer KI-Agent für Architekten - VERSION 3
Mit einfachem CLI-Interface
"""

import json
import sys
import argparse
from pathlib import Path
from typing import Dict, List, Optional
from dataclasses import dataclass
from datetime import datetime

# Importiere Gemeinde-Scraper
try:
    from gemeinde_scraper import GemeindeDataScraper
    GEMEINDE_SCRAPER_AVAILABLE = True
except ImportError:
    GEMEINDE_SCRAPER_AVAILABLE = False

@dataclass
class Projekt:
    """Definiert ein Bauprojekt"""
    name: str
    bundesland: str
    stadt: Optional[str] = None
    bauland_kategorie: str = "WA"
    
    grundstueck_flaeche: float = 0.0
    bau_flaeche: float = 0.0
    grunriss_flaeche: float = 0.0
    nutz_flaeche: float = 0.0
    geschosse: int = 0
    max_hoehe: float = 0.0
    
    grz_erlaubt: float = 0.4
    gfz_erlaubt: float = 1.2
    bpl_firsthoehe: float = 12.0
    
    wohneinheiten: int = 0
    gewerbe_flaeche: float = 0.0
    einzelhandel_flaeche: float = 0.0

class GenerativerAgent:
    """KI-Agent mit Gemeindedaten-Integration"""
    
    def __init__(self):
        if GEMEINDE_SCRAPER_AVAILABLE:
            self.gemeinde_scraper = GemeindeDataScraper()
        else:
            self.gemeinde_scraper = None
    
    def pruefe_projekt(self, projekt: Projekt) -> Dict:
        """Umfassende Prüfung"""
        
        print(f"\n{'='*70}")
        print(f"🔍 PRÜFE PROJEKT: {projekt.name}")
        print(f"{'='*70}\n")
        
        pruef_results = {
            "projekt": projekt.name,
            "bundesland": projekt.bundesland,
            "stadt": projekt.stadt,
            "timestamp": datetime.now().isoformat(),
            "pruefungen": [],
            "fehler": [],
            "optimierungsvorschlaege": [],
            "gemeindedaten": {},
            "kostenfolgen": {},
            "stellplatzbilanz": {}
        }
        
        # Prüfungen
        grz_actual = projekt.bau_flaeche / projekt.grundstueck_flaeche if projekt.grundstueck_flaeche > 0 else 0
        gfz_actual = projekt.grunriss_flaeche / projekt.grundstueck_flaeche if projekt.grundstueck_flaeche > 0 else 0
        
        pruef_results["pruefungen"].extend([
            self._pruefe_grz(projekt, grz_actual),
            self._pruefe_gfz(projekt, gfz_actual),
            self._pruefe_hoehe(projekt),
            self._pruefe_geschosse(projekt)
        ])
        
        # Gemeindedaten
        if projekt.stadt and self.gemeinde_scraper:
            self._lade_gemeindedaten(projekt, pruef_results)
        
        # Stellplatzbilanz
        self._berechne_stellplatzbilanz(projekt, pruef_results)
        
        # Kostenfolgen
        self._berechne_kostenfolgen(projekt, pruef_results)
        
        # Optimierungen
        pruef_results["optimierungsvorschlaege"] = self._generiere_vorschlaege(projekt, pruef_results)
        
        # Fehler sammeln
        for pruef in pruef_results["pruefungen"]:
            if not pruef.get("bestanden", True):
                pruef_results["fehler"].append(pruef["pruefung"])
        
        return pruef_results
    
    def _lade_gemeindedaten(self, projekt: Projekt, results: Dict):
        try:
            gemeinde_daten = self.gemeinde_scraper.get_gemeinde_daten(projekt.stadt)
            if "error" not in gemeinde_daten:
                results["gemeindedaten"] = {
                    "stadt": projekt.stadt,
                    "stellplatzsatzung": gemeinde_daten.get("stellplatzsatzung", {}),
                    "besonderheiten": gemeinde_daten.get("besonderheiten", []),
                    "genehmigungsdauer_wochen": gemeinde_daten.get("genehmigungsdauer_wochen", 6),
                    "gebühren": gemeinde_daten.get("gebühren", {})
                }
        except Exception as e:
            results["gemeindedaten"] = {"error": str(e)}
    
    def _berechne_stellplatzbilanz(self, projekt: Projekt, results: Dict):
        bilanz = {
            "gesamt": 0,
            "wohnen": 0,
            "gewerbe": 0,
            "einzelhandel": 0,
            "kostenfolge_tiefgarage": 0,
            "kosten_pro_stellplatz": 15000
        }
        
        gemeinde_sp = results.get("gemeindedaten", {}).get("stellplatzsatzung", {})
        sp_wohnen = gemeinde_sp.get("wohnen", 1.5)
        sp_gewerbe = gemeinde_sp.get("gewerbe", 1.0)
        sp_einzelhandel = gemeinde_sp.get("einzelhandel", 3.0)
        
        bilanz["wohnen"] = int(projekt.wohneinheiten * sp_wohnen)
        bilanz["gewerbe"] = int((projekt.gewerbe_flaeche / 40) * sp_gewerbe) if projekt.gewerbe_flaeche > 0 else 0
        bilanz["einzelhandel"] = int((projekt.einzelhandel_flaeche / 25) * sp_einzelhandel) if projekt.einzelhandel_flaeche > 0 else 0
        bilanz["gesamt"] = bilanz["wohnen"] + bilanz["gewerbe"] + bilanz["einzelhandel"]
        bilanz["kostenfolge_tiefgarage"] = bilanz["gesamt"] * bilanz["kosten_pro_stellplatz"]
        
        results["stellplatzbilanz"] = bilanz
    
    def _berechne_kostenfolgen(self, projekt: Projekt, results: Dict):
        kosten = {
            "aufzug": 0,
            "rettungswege": 0,
            "stellplaetze": 0,
            "denkmalschutz": 0,
            "total": 0
        }
        
        if projekt.geschosse >= 3:
            kosten["aufzug"] = 120000
            kosten["rettungswege"] = 50000
        
        kosten["stellplaetze"] = results.get("stellplatzbilanz", {}).get("kostenfolge_tiefgarage", 0)
        
        besonderheiten = results.get("gemeindedaten", {}).get("besonderheiten", [])
        if any("Denkmal" in b for b in besonderheiten):
            kosten["denkmalschutz"] = 50000
        
        kosten["total"] = sum(kosten.values())
        results["kostenfolgen"] = kosten
    
    def _pruefe_grz(self, projekt: Projekt, grz_actual: float) -> Dict:
        bestanden = grz_actual <= projekt.grz_erlaubt
        return {
            "pruefung": "GRZ (Grundflächenzahl)",
            "bestanden": bestanden,
            "anforderung": f"GRZ ≤ {projekt.grz_erlaubt}",
            "festgestellt": f"GRZ = {grz_actual:.2f}"
        }
    
    def _pruefe_gfz(self, projekt: Projekt, gfz_actual: float) -> Dict:
        bestanden = gfz_actual <= projekt.gfz_erlaubt
        return {
            "pruefung": "GFZ (Geschossflächenzahl)",
            "bestanden": bestanden,
            "anforderung": f"GFZ ≤ {projekt.gfz_erlaubt}",
            "festgestellt": f"GFZ = {gfz_actual:.2f}"
        }
    
    def _pruefe_hoehe(self, projekt: Projekt) -> Dict:
        bestanden = projekt.max_hoehe <= projekt.bpl_firsthoehe
        return {
            "pruefung": "Gebäudehöhe (Firsthöhe)",
            "bestanden": bestanden,
            "anforderung": f"Höhe ≤ {projekt.bpl_firsthoehe}m",
            "festgestellt": f"Höhe = {projekt.max_hoehe}m"
        }
    
    def _pruefe_geschosse(self, projekt: Projekt) -> Dict:
        return {
            "pruefung": "Anzahl Geschosse & Rettungswege",
            "bestanden": True,
            "festgestellt": f"{projekt.geschosse} Geschosse"
        }
    
    def _generiere_vorschlaege(self, projekt: Projekt, results: Dict) -> List[Dict]:
        vorschlaege = []
        
        if projekt.geschosse >= 3:
            vorschlaege.append({
                "typ": "Aufzug erforderlich",
                "kostenfolge": "120.000€"
            })
        
        stellplaetze = results.get("stellplatzbilanz", {}).get("gesamt", 0)
        sp_kosten = results.get("stellplatzbilanz", {}).get("kostenfolge_tiefgarage", 0)
        
        if sp_kosten > 0:
            vorschlaege.append({
                "typ": "Stellplatz-Optimierung",
                "problem": f"{stellplaetze} Stellplätze erforderlich",
                "kostenfolge": f"{sp_kosten:,.0f}€"
            })
        
        return vorschlaege
    
    def print_pruefbericht(self, results: Dict):
        """Schöner Prüfbericht"""
        
        print("\n" + "="*70)
        print("📋 PRÜFBERICHT")
        print("="*70)
        print(f"Projekt: {results.get('projekt')}")
        print(f"Stadt: {results.get('stadt', 'Unbekannt')}")
        print(f"Bundesland: {results.get('bundesland')}\n")
        
        # Gemeindedaten
        if results.get("gemeindedaten") and "error" not in results["gemeindedaten"]:
            gd = results["gemeindedaten"]
            print("📍 GEMEINDEDATEN:")
            print(f"  Genehmigungsdauer: {gd.get('genehmigungsdauer_wochen')} Wochen")
            if gd.get("besonderheiten"):
                print("  Besonderheiten:")
                for b in gd.get("besonderheiten", [])[:3]:
                    print(f"    • {b}")
            print()
        
        # Prüfungen
        print("✓ RECHTSKONFORMITÄT:")
        for p in results.get("pruefungen", []):
            status = "✅" if p.get("bestanden", True) else "❌"
            print(f"  {status} {p.get('pruefung')}")
        print()
        
        # Stellplatzbilanz
        if results.get("stellplatzbilanz"):
            sb = results["stellplatzbilanz"]
            print("🚗 STELLPLATZBILANZ:")
            print(f"  Wohnen: {sb.get('wohnen')} | Gewerbe: {sb.get('gewerbe')} | Einzelhandel: {sb.get('einzelhandel')}")
            print(f"  TOTAL: {sb.get('gesamt')} Stellplätze = {sb.get('kostenfolge_tiefgarage'):,.0f}€\n")
        
        # Kostenfolgen
        if results.get("kostenfolgen"):
            kf = results["kostenfolgen"]
            print("💰 KOSTENFOLGEN:")
            print(f"  TOTAL: {kf.get('total', 0):,.0f}€\n")
        
        # Optimierungen
        if results.get("optimierungsvorschlaege"):
            print("💡 OPTIMIERUNGSVORSCHLÄGE:")
            for v in results.get("optimierungsvorschlaege", [])[:3]:
                print(f"  • {v.get('typ')}")

def beispiel_projekt(stadt: str = "Köln") -> Projekt:
    """Standard Test-Projekt"""
    
    bundeslaender = {
        "Köln": "NW",
        "Hamburg": "HH",
        "München": "BY",
        "Berlin": "BE",
        "Frankfurt": "HE",
        "Stuttgart": "BW",
        "Düsseldorf": "NW"
    }
    
    return Projekt(
        name=f"Wohnblock {stadt}",
        bundesland=bundeslaender.get(stadt, "NW"),
        stadt=stadt,
        bauland_kategorie="WA",
        grundstueck_flaeche=2000,
        bau_flaeche=800,
        grunriss_flaeche=2400,
        nutz_flaeche=2000,
        geschosse=4,
        max_hoehe=14.5,
        grz_erlaubt=0.40,
        gfz_erlaubt=1.20,
        bpl_firsthoehe=12.0,
        wohneinheiten=18,
        gewerbe_flaeche=450
    )

def main():
    parser = argparse.ArgumentParser(
        description="🏗️  Baurecht-Agent für Architekten",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
BEISPIELE:
  python3 generative_agent_v3.py --stadt Hamburg
  python3 generative_agent_v3.py --stadt München --geschosse 5
  python3 generative_agent_v3.py --stadt Berlin --we 25
        """
    )
    
    parser.add_argument("--stadt", default="Köln", 
                       help="Stadt (Standard: Köln)")
    parser.add_argument("--we", type=int, default=18,
                       help="Wohneinheiten (Standard: 18)")
    parser.add_argument("--geschosse", type=int, default=4,
                       help="Geschosse (Standard: 4)")
    parser.add_argument("--hoehe", type=float, default=14.5,
                       help="Gebäudehöhe in m (Standard: 14.5)")
    parser.add_argument("--gewerbe", type=float, default=450,
                       help="Gewerbefläche in m² (Standard: 450)")
    parser.add_argument("--json", action="store_true",
                       help="JSON-Output speichern")
    
    args = parser.parse_args()
    
    # Erstelle Projekt
    projekt = beispiel_projekt(args.stadt)
    projekt.wohneinheiten = args.we
    projekt.geschosse = args.geschosse
    projekt.max_hoehe = args.hoehe
    projekt.gewerbe_flaeche = args.gewerbe
    
    # Prüfe
    agent = GenerativerAgent()
    ergebnis = agent.pruefe_projekt(projekt)
    
    # Zeige Report
    agent.print_pruefbericht(ergebnis)
    
    # Speichere optional
    if args.json:
        output_path = Path(f"bericht_{args.stadt.lower()}.json")
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(ergebnis, f, indent=2, ensure_ascii=False)
        print(f"\n✓ Bericht gespeichert: {output_path}")

if __name__ == "__main__":
    main()
