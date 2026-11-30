import streamlit as lit

from config import FLASCHEN_PRO_KISTE
from db import alle_produkte
from services import einbuchen, ausbuchen


# Callback für den Button "Bestand in DB verbuchen"
def buchen():
    ok, nachricht = einbuchen(lit.session_state.produkt_auswahl, lit.session_state.kisten_input)
    lit.session_state.buchung_erfolgreich = ok
    lit.toast(nachricht)


# Callback für den Button "Bestand aus DB entfernen"
def entfernen():
    ok, nachricht = ausbuchen(lit.session_state.produkt_auswahl, lit.session_state.kisten_input)
    lit.session_state.buchung_erfolgreich = ok
    lit.toast(nachricht)


def anzeigen():
    lit.header("2. ERP-Aktion: Waren bestellen")

    # Dropdown-Auswahl aller Produkte generieren
    produkte = alle_produkte()
    produkt_namen = [p[1] for p in produkte]
    ausgewaehltes_produkt = lit.selectbox("Produkt auswaehlen:", produkt_namen, key="produkt_auswahl")

    # Gebindegröße des gewählten Produkts bestimmen
    current_vpe = FLASCHEN_PRO_KISTE
    for produkt_id, name, sku, preis, gesamt_flaschen, vpe in produkte:
        if name == ausgewaehltes_produkt:
            current_vpe = vpe
            break

    lit.info(f" INFO: {ausgewaehltes_produkt} wird nur in **{current_vpe}er Kisten** verkauft")

    lit.number_input(
        "Anzahl Kisten:",
        min_value=0,
        value=0,
        step=1,
        key="kisten_input"
    )

    # Buttons zum Speichern und Löschen in der Datenbank
    btn_col1, btn_col2, _ = lit.columns([1, 1, 4])
    btn_col1.button("Bestand in DB verbuchen", on_click=buchen)
    btn_col2.button("Bestand aus DB entfernen", on_click=entfernen)

    if lit.session_state.get("buchung_erfolgreich"):
        lit.session_state.buchung_erfolgreich = False
        lit.rerun()