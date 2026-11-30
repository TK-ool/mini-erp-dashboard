import time
import streamlit as lit
from services import reset_mit_zufallsdaten

def anzeigen():

    # Dialog zum Zurücksetzen der Datenbank
    @lit.dialog("Datenbank zurücksetzen")
    # UI Funktion, die den Dialoginhalt definiert
    def reset_dialog():
        lit.warning(
            "**Alle Einträge der Lagerhistorie werden gelöscht** und durch zufällige "
            "Testdaten ersetzt. Die Lagerbestände werden dabei überschrieben. "
            "Das kann nicht rückgängig gemacht werden!"
        )

        # Countdown beim ersten Öffnen, nicht bei späteren Fragment-Reruns
        if not lit.session_state.get("reset_bereit", False):
            platzhalter = lit.empty()
            for sekunden in range(10, 0, -1):
                platzhalter.button(f"Neuen Bestand Generieren ({sekunden}s)", disabled=True, key=f"wait_{sekunden}")
                time.sleep(1)
            platzhalter.empty()
            lit.session_state.reset_bereit = True

        col_ok, col_abbruch = lit.columns(2)

        if col_abbruch.button("Abbrechen"):
            lit.session_state.reset_bereit = False
            lit.rerun()  # schließt den Dialog

        if col_ok.button("Neuen Bestand Generieren", type="primary"):
            reset_mit_zufallsdaten()
            lit.session_state.reset_bereit = False
            lit.session_state.reset_fertig = True
            lit.rerun()  # schließt den Dialog und lädt alles neu

    if lit.button("Datenbank zurücksetzen (Testdaten)"):
        lit.session_state.reset_bereit = False
        reset_dialog()

    if lit.session_state.pop("reset_fertig", False):
        lit.toast("Datenbank zurückgesetzt, Testdaten erzeugt!")