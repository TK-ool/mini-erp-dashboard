import os

# Ordner, in dem das Projekt liegt (config.py liegt neben app.py)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Pfade
DB_PATH = os.path.join(BASE_DIR, "retail_manager.db")
ICON_PATH = os.path.join(BASE_DIR, "res", "bottle_image.png")

# Lager
FLASCHEN_PRO_KISTE = 24          # Standard-Gebinde, falls ein Produkt keins hat
MINDESTBESTAND_KISTEN = 125      # Meldebestand: darunter wird nachbestellt / gewarnt

# Testdaten-Generator
TESTDATEN_TAGE = 30              # Zeitraum der erzeugten Historie

# Demo-Kunden, passend zu einem Getränkehandel (alle fiktiv)
KUNDEN_DEMO = [
    ("Café Elbblick",          "bestellung@cafe-elbblick.example"),
    ("Restaurant Hafenstern",  "einkauf@hafenstern.example"),
    ("Kiosk am Dammtor",       "kiosk@dammtor.example"),
    ("Bar Nachtschicht",       "team@nachtschicht.example"),
    ("Betriebskantine Nord",   "kantine@nord.example"),
    ("Strandperle Event GmbH", "events@strandperle.example"),
]