# Bahnhofs-Fahrplanverwaltung

Ein Kommandozeilen-Tool zur Verwaltung und Anzeige von Zugfahrplänen,
entwickelt als Gruppenproject (4 Personen) im 3. Semester Wirtschaftsinformatik
an der Universität Hohenheim.

## Was das Programm macht

- Liest reale Fahrplandaten aus XML-Dateien ein
- Zeigt Fahrpläne für einzelne Züge an
- Generiert Bahnhofsfahrordnungen sortiert nach Ankunftszeit
- Verarbeitet Betriebsanweisungen aus CSV-Dateien
- Erkennt Durchfahrten automatisch anhand der Zeitdifferenz

## Tech Stack

- Python 3.13
- XML-Parsing (xml.etree.ElementTree)
- CSV-Verarbeitung
- Pandas (Verkehrstaganalyse)

## Starten

```
cd Programm
python app.py
```
