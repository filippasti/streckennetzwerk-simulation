import xml.etree.ElementTree as ET
from pprint import pprint
import csv
import os
from collections import defaultdict



def xml_load(xml_file: str = 'legacy_data.xml') -> tuple[dict, list]:
    station_dict = {}
    train_list = []

    try:
        context = ET.iterparse(xml_file, events=("start", "end"))
        _, root = next(context)

        current_train = None

        for event, elem in context:
            tag = elem.tag.lower()

            # Stationen sammeln
            if event == "end" and tag == "sta":
                fpl_id = elem.attrib.get("fpl-id")
                name = elem.attrib.get("name")
                km = elem.attrib.get("km", "")  
                if fpl_id and name:
                    typ = elem.attrib.get("fpl-tp", "") #Hier is die Ergänzung für Schritt 6, damit der typ der Station auch gespeichert wird
                    station_dict[fpl_id] = {"name": name, "km": km, "typ": typ}
                elem.clear()

            # Zugstart
            elif event == "start" and tag == "tr":
                current_train = {
                    "id": elem.attrib.get("id", ""),
                    "name": elem.attrib.get("name", ""),
                    "haltestellen": []
                }

            # Haltestellen verarbeiten
            elif event == "end" and tag == "t" and current_train:
                station_id = elem.attrib.get("fpl-id")
                if station_id in station_dict:
                    km_roh = station_dict[station_id]["km"]
                    # Ziffern vor dem Doppelpunkt entfernen, falls vorhanden
                    if ":" in km_roh:
                        km = km_roh.split(":", 1)[1]
                    else:
                        km = km_roh
                    current_train["haltestellen"].append({
                        "station": station_dict[station_id]["name"],
                        "arrival": elem.attrib.get("a", ""),
                        "departure": elem.attrib.get("d", ""),
                        "arrival_track": elem.attrib.get("at", ""),
                        "departure_track": elem.attrib.get("dt", ""),
                        "km": km.strip()
                    })
                elem.clear()

            # Zugende
            elif event == "end" and tag == "tr":
                if current_train and current_train["haltestellen"]:
                    train_list.append(current_train)
                current_train = None
                elem.clear()

        return station_dict, train_list
    except FileNotFoundError:
        print(f"❌ XML-Datei '{xml_file}' nicht gefunden!")
        return {}, []

    except ET.ParseError as e:
        print(f"❌ Fehler beim Parsen der XML-Datei: {e}")
        return {}, []




def csv_load(file_path):
    anweisungen = []
    with open(file_path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f, delimiter='|')
        for row in reader:
            anweisungen.append({
                "Zugnummer": row.get("Zugnummer", "").strip(),
                "Betriebsstelle": row.get("Betriebsstelle", "").strip(),
                "Anweisungen": row.get("Anweisungen", "").strip()
            })
    return anweisungen




def generiere_bahnhofsfahrordnung(train_list, anweisungen):
    from datetime import datetime
    fahrordnung = defaultdict(list)

    def parse_time(t):
        try:
            return datetime.strptime(t, "%H:%M")
        except Exception:
            return None

    for zug in train_list:
        zugname = zug["name"]
        for halt in zug["haltestellen"]:
            ankunft = halt.get("arrival", "")
            abfahrt = halt.get("departure", "")
            ankunft_dt = parse_time(ankunft)
            abfahrt_dt = parse_time(abfahrt)
            durchfahrt = False

            if ankunft and abfahrt and ankunft_dt and abfahrt_dt:
                diff = (abfahrt_dt - ankunft_dt).total_seconds() / 60
                if diff == 0 or diff == 1:
                    durchfahrt = True

            bemerkung = anweisungen.get((zugname, halt["station"]), "")

            eintrag = {
                "Zug": zugname,
                "Ankunft": f"({ankunft})" if durchfahrt and ankunft else ankunft,
                "Abfahrt": f"({abfahrt})" if durchfahrt and abfahrt else abfahrt,
                "Gleis Ankunft": halt.get("arrival_track", ""),
                "Gleis Abfahrt": halt.get("departure_track", ""),
                "Durchfahrt": durchfahrt,
                "km": halt.get("km", ""),
                "Bemerkung": bemerkung
            }
            fahrordnung[halt["station"]].append(eintrag)


    for station, einträge in fahrordnung.items():
        fahrordnung[station] = sorted(einträge, key=lambda x: x["Ankunft"].replace("(", "").replace(")", "") or "99:99")

    return fahrordnung


def generiere_aushangfahrplan(train_list, station_dict):
    aushaenge = {}
    gueltige_typen = {"Bahnhof", "Bf", "Haltepunkt", "Hp"}

    for station_id, info in station_dict.items():
        typ = info.get("typ", "")
        if typ not in gueltige_typen:
            continue
        name = info["name"]
        eintraege = {"ankunft": [], "abfahrt": []}

        for zug in train_list:
            halts = zug["haltestellen"]
            for idx, halt in enumerate(halts):
                if halt["station"] == name:
                    if halt["arrival"]:
                        vorher = halts[idx-1]["station"] if idx > 0 else "-"
                        eintraege["ankunft"].append({
                            "zug": zug["name"],
                            "zeit": halt["arrival"],
                            "von": vorher
                        })
                    if halt["departure"]:
                        nachher = halts[idx+1]["station"] if idx < len(halts)-1 else "-"
                        eintraege["abfahrt"].append({
                            "zug": zug["name"],
                            "zeit": halt["departure"],
                            "nach": nachher
                        })
        eintraege["ankunft"].sort(key=lambda x: x["zeit"])
        eintraege["abfahrt"].sort(key=lambda x: x["zeit"])
        aushaenge[name] = eintraege

    return aushaenge


def zeige_bahnhofsfahrordnungen(fahrordnung):
    for bahnhof, einträge in fahrordnung.items():
        print(f"\n📍 Bahnhof: {bahnhof}")
        for eintrag in einträge:
            print(f"  🚆 Zug: {eintrag['Zug']}")
            print(f"     ➤ Ankunft: {eintrag['Ankunft']} | Gleis: {eintrag['Gleis Ankunft']} | km: {eintrag.get('km', '')}")  
            print(f"     ➤ Abfahrt: {eintrag['Abfahrt']} | Gleis: {eintrag['Gleis Abfahrt']}")


def zeige_fahrordnung_für_bahnhof(bahnhof, fahrordnung):
    einträge = fahrordnung.get(bahnhof)
    if not einträge:
        print(f"❌ Keine Fahrplan-Einträge für Bahnhof '{bahnhof}' gefunden.")
        return

    print(f"\n📍 Bahnhof: {bahnhof}")

    for eintrag in einträge:
      durchfahrt_text = " (Durchfahrt)" if eintrag.get("Durchfahrt") else ""
      print(f"  🚆 Zug: {eintrag['Zug']}{durchfahrt_text}")
      print(f"     ➤ Ankunft: {eintrag['Ankunft']} | Gleis: {eintrag['Gleis Ankunft']}")
      print(f"     ➤ Abfahrt: {eintrag['Abfahrt']} | Gleis: {eintrag['Gleis Abfahrt']}")


  
def zeige_anweisungen_für_zug(zugname: str, anweisungen: list):
    gefiltert = [a for a in anweisungen if a["Zugnummer"] == zugname]
    if gefiltert:
        print(f"\n📜 Anweisungen für Zug {zugname}:")
        pprint(gefiltert)
    else:
        print(f"❌ Keine Anweisungen für Zugnummer '{zugname}' gefunden.")


def zeige_menü(train_list, anweisungen, fahrordnung):
    while True:
        print("\n📋 Menü:")
        print("1. Fahrplan anzeigen")
        print("2. Alle Anweisungen anzeigen")
        print("3. Anweisungen nach Zugnummer anzeigen")
        print("4. Bahnhofsfahrordnung anzeigen (Nach Bahnhofname)")
        print("0. Beenden")

        auswahl = input("👉 Auswahl: ").strip()

        if auswahl == "1":
            print("\n🚆 Verfügbare Züge:")
            for idx, zug in enumerate(train_list, 1):
                print(f"{idx}. {zug['name']}")
            try:
                zug_idx = int(input("\n🔎 Zugnummer auswählen (Nummer eingeben): ").strip())
                zug = train_list[zug_idx-1]
                print(f"\n✅ Fahrplan für {zug['name']}:")
                for halt in zug["haltestellen"]:
                    print(f"  🏫 {halt['station']}: Ankunft {halt['arrival']} | Abfahrt {halt['departure']} | Gleis Ankunft {halt['arrival_track']} | Gleis Abfahrt {halt['departure_track']} | km: {halt.get('km', '')}")
            except (ValueError, IndexError):
                print("❌ Ungültige Auswahl.")

        elif auswahl == "2":
            print("\n📜 Alle Anweisungen:")
            pprint(anweisungen)

        elif auswahl == "3":
            print("\n🚆 Verfügbare Züge:")
            for idx, zug in enumerate(train_list, 1):
                print(f"{idx}. {zug['name']}")
            try:
                zug_idx = int(input("\n🔎 Zugnummer auswählen (Nummer eingeben): ").strip())
                zugnummer = train_list[zug_idx-1]['name']
                zeige_anweisungen_für_zug(zugnummer, anweisungen)
            except (ValueError, IndexError):
                print("❌ Ungültige Auswahl.")

        elif auswahl == "4":
            print("\n🏫 Verfügbare Bahnhöfe:")
            bahnhof_liste = sorted(fahrordnung.keys())
            for idx, bahnhof in enumerate(bahnhof_liste, 1):
                print(f"{idx}. {bahnhof}")
            try:
                bahnhof_idx = int(input("\n🔍 Bahnhof auswählen (Nummer eingeben): ").strip())
                bahnhof_name = bahnhof_liste[bahnhof_idx-1]
                zeige_fahrordnung_für_bahnhof(bahnhof_name, fahrordnung)
            except (ValueError, IndexError):
                print("❌ Ungültige Auswahl.")

        elif auswahl == "0":
            print("👋 Programm beendet.")
            break
        else:
            print("❗ Ungültige Eingabe. Bitte 1, 2, 3 oder 0 wählen.")

if __name__ == '__main__':
    BASIS_PFAD = os.path.dirname(os.path.abspath(__file__))
    xml_path = os.path.join(BASIS_PFAD, "legacy_data.xml")
    csv_path = os.path.join(BASIS_PFAD, "anweisungen.csv")

    station_dict, train_list = xml_load(xml_path)
    anweisungen = csv_load(csv_path)
    fahrordnung = generiere_bahnhofsfahrordnung(train_list)
    zeige_menü(train_list, anweisungen, fahrordnung)

