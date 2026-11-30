import random
import sqlite3
from datetime import datetime, timedelta

from config import DB_PATH, MINDESTBESTAND_KISTEN, TESTDATEN_TAGE
from db import run_query


# Bucht neue Ware ein. Gibt (erfolgreich Nachricht) zurück, die Anzeige übernimmt die Oberfläche
def einbuchen(produkt_name, kisten):
    ergebnis = run_query(
        "SELECT produkt_id, gesamt_flaschen, flaschen_pro_kiste FROM produkte WHERE name = ?",
        (produkt_name,), fetch=True
    )

    if not ergebnis:
        return False, "Produkt nicht gefunden."

    pid, alte_flaschen, vpe = ergebnis[0]
    zubuchende_flaschen = kisten * vpe

    # Update DB mit höherem Bestand
    run_query(
        "UPDATE produkte SET gesamt_flaschen = ? WHERE produkt_id = ?",
        (alte_flaschen + zubuchende_flaschen, pid)
    )

    # Update Lager Historie
    run_query(
        "INSERT INTO lager_historie (produkt_id, aenderung_flaschen) VALUES (?, ?)",
        (pid, zubuchende_flaschen)
    )
    return True, "Daten erfolgreich in das ERP-System verbucht!"


# Bucht Ware aus. Gibt (erfolgreich Nachricht) zurück
def ausbuchen(produkt_name, kisten):
    ergebnis = run_query(
        "SELECT produkt_id, gesamt_flaschen, flaschen_pro_kiste FROM produkte WHERE name = ?",
        (produkt_name,), fetch=True
    )

    if not ergebnis:
        return False, "Produkt nicht gefunden."

    pid, alte_flaschen, vpe = ergebnis[0]
    zuentfernende_flaschen = kisten * vpe

    # Zu wenig Flaschen auf Lager
    if alte_flaschen - zuentfernende_flaschen < 0:
        return False, "So viel ist nicht auf Lager. Bitte nachbestellen!"

    # Update DB mit niedrigerem Bestand
    run_query(
        "UPDATE produkte SET gesamt_flaschen = ? WHERE produkt_id = ?",
        (alte_flaschen - zuentfernende_flaschen, pid)
    )

    # Update Lager Historie
    run_query(
        "INSERT INTO lager_historie (produkt_id, aenderung_flaschen) VALUES (?, ?)",
        (pid, -zuentfernende_flaschen)
    )
    return True, "Daten erfolgreich aus dem ERP System entfernt!"


# Löscht die Historie und erzeugt zufällige Testdaten
def reset_mit_zufallsdaten(tage=TESTDATEN_TAGE):
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.cursor()
        cur.execute("DELETE FROM lager_historie")

        produkte_db = cur.execute(
            "SELECT produkt_id, flaschen_pro_kiste FROM produkte"
        ).fetchall()

        heute = datetime.now()

        for pid, vpe in produkte_db:
            bestand = 0  # in Flaschen

            for tage_zurueck in range(tage, -1, -1):
                buchungsdatum = heute - timedelta(days=tage_zurueck)

                # Sonntags ruht der Betrieb
                if buchungsdatum.weekday() == 6:
                    continue

                buchungszeit = buchungsdatum.replace(
                    hour=random.randint(7, 17), minute=random.randint(0, 59), second=0
                )
                zeit = buchungszeit.strftime("%Y-%m-%d %H:%M:%S")

                kisten_im_lager = bestand // vpe

                if bestand == 0:
                    # Erstbefüllung (erster Werktag im Zeitraum)
                    aenderung = random.randint(150, 300) * vpe

                elif kisten_im_lager < MINDESTBESTAND_KISTEN:
                    # Meldebestand unterschritten -> nachbestellen
                    aenderung = random.randint(150, 250) * vpe

                elif random.random() < 0.3:
                    continue  # an diesem Tag keine Bewegung

                else:
                    # Normaler Warenausgang
                    kisten_raus = min(random.randint(5, 40), kisten_im_lager)
                    aenderung = -kisten_raus * vpe

                bestand += aenderung
                cur.execute(
                    "INSERT INTO lager_historie (produkt_id, aenderung_flaschen, zeitstempel) VALUES (?, ?, ?)",
                    (pid, aenderung, zeit)
                )

            cur.execute(
                "UPDATE produkte SET gesamt_flaschen = ? WHERE produkt_id = ?",
                (bestand, pid)
            )
        conn.commit()