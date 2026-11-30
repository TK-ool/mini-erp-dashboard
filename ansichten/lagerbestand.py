import streamlit as lit

from config import MINDESTBESTAND_KISTEN
from db import alle_produkte


def anzeigen():
    lit.header("1. Aktueller Lagerbestand")

    # Daten aus der DB holen
    produkte = alle_produkte()

    # Keine Produkte vorhanden: Hinweis anzeigen und abbrechen
    if not produkte:
        lit.info("Keine Produkte in der Datenbank vorhanden.")
        return

    # Tabellenkopf
    h1, h2, h3, h4, h5 = lit.columns(5)
    h1.markdown("**Produktname**")
    h2.markdown("**Artikelnummer**")
    h3.markdown("**Gebinde (VPE)**")
    h4.markdown("**Bestand (Volle Kisten)**")
    h5.markdown("**Bestand (Anbruch Einzelflaschen)**")
    lit.divider()

    for produkt_id, name, sku, preis, gesamt_flaschen, vpe in produkte:
        volle_kisten = gesamt_flaschen // vpe
        rest_flaschen = gesamt_flaschen % vpe

        col1, col2, col3, col4, col5 = lit.columns(5)
        col1.text(name)
        col2.text(sku)
        col3.text(f"{vpe}er Kiste ({preis:.2f} €)")

        # Feedback für volle Kisten
        if volle_kisten < MINDESTBESTAND_KISTEN:
            col4.error(f"{volle_kisten} Kisten (Niedrig!)")
        else:
            col4.success(f"{volle_kisten} Kisten")

        # Angebrochene Kisten
        if rest_flaschen > 0:
            col5.warning(f"{rest_flaschen} Einzelflaschen")
        else:
            col5.text("0 Flaschen Anbruch")