import os
import xml.etree.ElementTree as ET
import pandas as pd

# 1. Pfad zur XML-Datei definieren 
xml_path = os.path.join(os.path.dirname(__file__), "legacy_data.xml")

# 2. XML-Datei laden und parsen 
tree = ET.parse(xml_path)
root = tree.getroot()

# 3. Zugnamen und Verkehrstage-Binärcodes extrahieren 
zug_verkehrstage = []
for tr in root.findall(".//trains/tr"):
    name = tr.attrib.get("name")
    tage_code = tr.attrib.get("d")
    if name and tage_code:
        zug_verkehrstage.append((name, tage_code))

# 4. In DataFrame umwandeln 
df = pd.DataFrame(zug_verkehrstage, columns=["Zugname", "Verkehrstage (Binärcode)"])

# 5. Funktion zur Klartext-Ausgabe der Verkehrstage 
tage = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]
zugname_to_code = dict(zip(df["Zugname"], df["Verkehrstage (Binärcode)"]))

def zeige_gueltigkeit(eingabe: str) -> str:

    if eingabe in zugname_to_code:
        code = zugname_to_code[eingabe]
    else:
        code = eingabe

    if len(code) != 7 or not set(code).issubset({"0", "1"}):
        raise ValueError("Ungültiger Code: Muss 7-stellig und nur aus 0/1 bestehen.")

    tage = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]
    aktiv = [tage[i] for i in range(7) if code[i] == "1"]

    if code == "0000000":
        return "kein Verkehrstag"
    elif code == "1111111":
        return "Mo, Di, Mi, Do, Fr, Sa, So"
    elif code == "0111110":
        return "W"
    elif code == "0111100":
        return "W a Sa"
    elif code == "1111110":
        return "a So"
    elif code == "0000001":
        return "So"
    elif code == "1111100":
        return "Mo, Di, Mi, Do, Fr"
    else:
        return ", ".join(aktiv)

# 6. Testumgebung für alle Zugnamen aus XML 
def xml_testumgebung():
    fehler = 0
    for zugname, bin_code in zugname_to_code.items():
        erwartung = zeige_gueltigkeit(bin_code)
        try:
            ergebnis = zeige_gueltigkeit(zugname)
            if ergebnis == erwartung:
                print(f" {zugname}: korrekt interpretiert als {ergebnis}")
            else:
                print(f" {zugname}: {ergebnis} ≠ {erwartung}")
                fehler += 1
        except Exception as e:
            print(f" Ausnahme bei {zugname}: {e}")
            fehler += 1

    if fehler == 0:
        print("\n Alle XML-Zugtests erfolgreich bestanden.")
    else:
        print(f"\n {fehler} Fehler bei der Verarbeitung von XML-Zügen.")

# 7. Tests ausführen 
print(zeige_gueltigkeit("0010000"))     # ➜ Mi
print(zeige_gueltigkeit("P 1001"))     # ➜ So (aus XML)
print(zeige_gueltigkeit("0111110"))     # ➜ W

xml_testumgebung()



#zeige_gueltigkeit():
#kann entweder eine 7 stellige zeichenkette annehmen und den dazugehörigen Klartext zurückgeben
#oder einen Zugnamen aus der XML-Datei, um die Verkehrstage zu ermitteln.

# xml_testumgebung():  
# Diese Funktion testet alle Züge aus der XML-Datei und gibt die Ergebnisse aus.
# Sie prüft, ob die Funktion zeige_gueltigkeit korrekt arbeitet und gibt eine Zusammenfassung der Ergebnisse.
# Hinweis: Die XML-Datei "legacy_data.xml" muss im gleichen Verzeichnis wie dieses Skript liegen.