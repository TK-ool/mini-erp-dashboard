import altair as alt
import pandas as pd
import streamlit as lit

from db import alle_produkte, bestandshistorie


def anzeigen():
    lit.header("3. Bestandsverlauf")

    produkte = alle_produkte()
    if not produkte:
        return

    produkt_namen = [p[1] for p in produkte]
    plot_produkt = lit.selectbox("Produkt auswählen", produkt_namen, key="plot_auswahl")

    # ID und aktuellen Bestand des gewählten Produkts bestimmen
    plot_id = None
    aktueller_bestand = 0
    for pid, name, sku, preis, gesamt, vpe in produkte:
        if name == plot_produkt:
            plot_id = pid
            aktueller_bestand = gesamt
            break

    historie_raw = bestandshistorie(plot_id)

    if not historie_raw:
        lit.info("Noch keine historischen Daten für dieses Produkt vorhanden")
        return

    # Daten in ein Pandas DataFrame konvertieren
    dataframe = pd.DataFrame(historie_raw, columns=["Datum", "Änderung"])

    # Mehrere Buchungen am selben Tag zusammenfassen
    dataframe = dataframe.groupby("Datum", as_index=False)["Änderung"].sum()
    dataframe["Datum"] = pd.to_datetime(dataframe["Datum"])
    dataframe = dataframe.set_index("Datum")

    # Alle Kalendertage von der ersten bis zur letzten Buchung, fehlende = 0 Änderung
    alle_tage = pd.date_range(dataframe.index.min(), dataframe.index.max(), freq="D")
    dataframe = dataframe.reindex(alle_tage, fill_value=0)

    # Bestandsverlauf aus den Bewegungen berechnen, Startwert gleicht Bestand ohne Historie aus
    dataframe["Lagerbestand (Flaschen)"] = dataframe["Änderung"].cumsum()
    startwert = aktueller_bestand - dataframe["Änderung"].sum()
    dataframe["Lagerbestand (Flaschen)"] += startwert

    # Hier wird geplottet
    df_plot = dataframe.reset_index().rename(columns={"index": "Datum"})
    chart = alt.Chart(df_plot).mark_line(interpolate="step-after", point=True).encode(
        x=alt.X("Datum:T", title="Datum",
                axis=alt.Axis(format="%d.%m.", labelAngle=-45, tickCount="day")),
        y=alt.Y("Lagerbestand (Flaschen):Q", title="Lagerbestand (Flaschen)"),
        tooltip=[
            alt.Tooltip("Datum:T", title="Datum", format="%d.%m.%Y"),
            alt.Tooltip("Lagerbestand (Flaschen):Q", title="Bestand")
        ]
    ).interactive()
    lit.altair_chart(chart, width="stretch")