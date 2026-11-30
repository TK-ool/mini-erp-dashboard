import time
import streamlit as lit
from ansichten import lagerbestand, wareneingang, verlauf, admin
from services import reset_mit_zufallsdaten
#Import der Config
from config import (
    ICON_PATH, FLASCHEN_PRO_KISTE
)

#Import der DB funktionalität
from db import run_query, kunden_vorbelegen, bestandshistorie

# 1.1 Icon der Webapp
lit.set_page_config(
    page_title="ERP Mini Manager",
    page_icon=ICON_PATH,
    layout="wide"
)

# 1.2 Titel der Webapp
lit.title("ERP Mini Retail Manager Dashboard")

# 1.3 Begrüßungsnachricht
lit.write("Willkommen im Logistik- und Stammdaten-Zentrum von Flaschenflug!")

# Session State initialisieren
if "flaschen" not in lit.session_state:
    lit.session_state.flaschen = 0
if "kisten" not in lit.session_state:
    lit.session_state.kisten = 0

# Hilfsfunktion für Berechnungen Kisten/Flaschen
def update_via_flaschen():
    lit.session_state.kisten = lit.session_state.flaschen/FLASCHEN_PRO_KISTE

def reset_inputs():
    lit.session_state.flaschen = 0
    lit.session_state.kisten = 0

kunden_vorbelegen()

# --- BEREICH 1: WARENBESTAND ANZEIGEN ---
lagerbestand.anzeigen()
lit.divider()


# --- BEREICH 2: INTERAKTIVE LOGIK ---
wareneingang.anzeigen()

# Funktion zum Ausliefern einer Bestellung. Bekommt die bestell_id vom Button und bucht den Bestand aus
def liefern(bestell_id):
    # Offene Bestellung aus DB holen
    bestellung = run_query(
        "SELECT produkt_id, menge FROM bestellungen WHERE bestell_id = ? AND status = 'offen'",
        (bestell_id,), fetch=True
    )

    # Bestellung existiert nicht oder wurde schon geliefert/storniert
    if not bestellung:
        lit.toast("Bestellung nicht gefunden oder bereits bearbeitet.")
        lit.session_state.buchung_erfolgreich = False
        return

    pid, menge = bestellung[0]

    # Aktuellen Bestand aus DB holen
    ergebnis = run_query(
        "SELECT gesamt_flaschen FROM produkte WHERE produkt_id = ?",
        (pid,), fetch=True
    )
    alte_flaschen = ergebnis[0][0]

    # Zu wenig Flaschen auf Lager
    if alte_flaschen - menge < 0:
        lit.toast("So viel ist nicht auf Lager. Bitte nachbestellen!")
        lit.session_state.buchung_erfolgreich = False
    else:
        # Update DB mit niedrigerem Bestand
        run_query(
            "UPDATE produkte SET gesamt_flaschen = ? WHERE produkt_id = ?",
            (alte_flaschen - menge, pid)
        )

        # Update Lager Historie Datenbank, mit Verweis auf die Bestellung
        run_query(
            "INSERT INTO lager_historie (produkt_id, aenderung_flaschen, bestell_id) VALUES (?, ?, ?)",
            (pid, -menge, bestell_id)
        )

        # Bestellung als geliefert markieren
        run_query(
            "UPDATE bestellungen SET status = 'geliefert' WHERE bestell_id = ?",
            (bestell_id,)
        )
        lit.session_state.buchung_erfolgreich = True
        lit.toast("Bestellung geliefert und aus dem ERP System ausgebucht!")



# --- BEREICH 3: Grafiken ---
verlauf.anzeigen()
admin.anzeigen()
