import sqlite3
from config import DB_PATH, KUNDEN_DEMO


def run_query(query, params=(), fetch=False):
    # Verbindung zur vorhandenen SQLite-Datei aufbauen
    # 'with' sorgt dafür, dass die Transaktion am Ende abgeschlossen wird
    with sqlite3.connect(DB_PATH) as connection:
        cursor = connection.cursor()

        # SQL-Abfrage ausführen
        cursor.execute(query, params)

        # Alle Ergebnisse abrufen
        if fetch:
            return cursor.fetchall()
        connection.commit()


def alle_produkte():
    # Reihenfolge der Spalten wie bisher: produkt_id, name, sku, preis, gesamt_flaschen, flaschen_pro_kiste
    return run_query(
        "SELECT produkt_id, name, sku, preis, gesamt_flaschen, flaschen_pro_kiste FROM produkte",
        fetch=True
    )


def kunden_vorbelegen():
    # Legt die Demo-Kunden an, wenn die Tabelle noch leer ist
    anzahl = run_query("SELECT COUNT(*) FROM kunden", fetch=True)[0][0]

    if anzahl == 0:
        for name, email in KUNDEN_DEMO:
            run_query(
                "INSERT INTO kunden (name, email) VALUES (?, ?)",
                (name, email)
            )

def bestandshistorie(produkt_id):
    # Liefert (Datum, Änderung in Flaschen) aller Bewegungen eines Produkts, älteste zuerst
    return run_query(
        "SELECT DATE(zeitstempel), aenderung_flaschen FROM lager_historie "
        "WHERE produkt_id = ? ORDER BY zeitstempel ASC",
        (produkt_id,), fetch=True
    )