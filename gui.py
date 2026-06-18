import json
import webbrowser
from pathlib import Path
from app import xml_load, csv_load, generiere_bahnhofsfahrordnung, generiere_aushangfahrplan
from funktion import zeige_gueltigkeit
import os

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <title>Bahnhofsfahrpläne</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 2rem; }
        h1, h2 { color: #333; }
        select, button { margin: 0.5rem 0; padding: 0.5rem; font-size: 1rem; }
        table { border-collapse: collapse; margin-top: 1rem; width: 100%; }
        th, td { border: 1px solid #ccc; padding: 0.5rem; text-align: center; }
        th { background-color: #f2f2f2; }
        .section { margin-top: 2rem; }
        .hidden { display: none; }
    </style>
</head>
<body>
<h1>📋 App G15</h1>

<div class="section">
    <h2>🏬 Bahnhofsfahrordnung anzeigen</h2>
    <select id="bahnhofDropdown"><option value="">-- Bahnhof auswählen --</option></select>
    <div id="fahrordnungTabelle"></div>
</div>

<div class="section">
    <h2>🚆 Fahrplan für Zug anzeigen</h2>
    <select id="zugDropdown"><option value="">-- Zug auswählen --</option></select>
    <div id="zugDetails"></div>
</div>

<div class="section">
    <h2>📜 Anweisungen für Zug anzeigen</h2>
    <select id="anweisungsZugDropdown"><option value="">-- Zug auswählen --</option></select>
    <div id="anweisungenDetails"></div>
</div>

<div class="section">
    <h2>📃 Alle Anweisungen</h2>
    <button onclick="zeigeAlleAnweisungen()">Anzeigen</button>
    <div id="alleAnweisungen" class="hidden"></div>
</div>

<div class="section">
    <h2>📄 Aushangfahrplan anzeigen</h2>
    <select id="aushangDropdown"><option value="">-- Bahnhof auswählen --</option></select>
    <div id="aushangDetails"></div>
</div>

<script>
const fahrordnung = __FAHRORDNUNG__;
const zuege = __ZUEGE__;
const anweisungen = __ANWEISUNGEN__;
const aushang = __AUSHANG__;
const verkehrstage = __VERKEHRSTAGE__;

function initDropdowns() {
    const bahnhofDropdown = document.getElementById("bahnhofDropdown");
    Object.keys(fahrordnung).sort().forEach(b => {
        let opt = document.createElement("option");
        opt.value = b;
        opt.textContent = b;
        bahnhofDropdown.appendChild(opt);
    });

    const zugDropdown = document.getElementById("zugDropdown");
    const anweisungsDropdown = document.getElementById("anweisungsZugDropdown");
    const aushangDropdown = document.getElementById("aushangDropdown");
    zuege.forEach(zug => {
        let opt1 = document.createElement("option");
        opt1.value = zug.name;
        opt1.textContent = zug.name;
        zugDropdown.appendChild(opt1);

        let opt2 = document.createElement("option");
        opt2.value = zug.name;
        opt2.textContent = zug.name;
        anweisungsDropdown.appendChild(opt2);
    });
    Object.keys(aushang).sort().forEach(b => {
        let opt = document.createElement("option");
        opt.value = b;
        opt.textContent = b;
        aushangDropdown.appendChild(opt);
    });
}

function zeigeFahrordnung(bahnhof) {
    const container = document.getElementById("fahrordnungTabelle");
    if (!bahnhof || !fahrordnung[bahnhof]) {
        container.innerHTML = "";
        return;
    }
    let html = "<table><tr><th>Zug</th><th>Ankunft</th><th>Gleis Ankunft</th><th>Abfahrt</th><th>Gleis Abfahrt</th><th>Bemerkung</th></tr>";
    fahrordnung[bahnhof].forEach(e => {
        html += `<tr><td>${e.Zug}</td><td>${e.Ankunft}</td><td>${e["Gleis Ankunft"]}</td><td>${e.Abfahrt}</td><td>${e["Gleis Abfahrt"]}</td><td>${e.Bemerkung || ""}</td></tr>`;
    });
    html += "</table>";
    container.innerHTML = html;
}

function zeigeZugDetails(zugname) {
    const container = document.getElementById("zugDetails");
    if (!zugname) {
        container.innerHTML = "";
        return;
    }
    const zug = zuege.find(z => z.name === zugname);
    if (!zug) {
        container.innerHTML = "<p>❌ Zug nicht gefunden.</p>";
        return;
    }

    const vt = verkehrstage[zugname] || "❌ Keine Verkehrstage bekannt";
    let html = `<p><strong>📆 Verkehrstage:</strong> ${vt}</p>`;
    html += "<table><tr><th>Station</th><th>km</th><th>Ankunft</th><th>Gleis Ankunft</th><th>Abfahrt</th><th>Gleis Abfahrt</th></tr>";
    zug.haltestellen.forEach(h => {
        html += `<tr><td>${h.station}</td><td>${h.km || "-"}</td><td>${h.arrival}</td><td>${h.arrival_track}</td><td>${h.departure}</td><td>${h.departure_track}</td></tr>`;
    });
    html += "</table>";
    container.innerHTML = html;
}

function zeigeAnweisungen(zugname) {
    const container = document.getElementById("anweisungenDetails");
    const gefiltert = anweisungen.filter(a => a.Zugnummer === zugname);
    if (!zugname || gefiltert.length === 0) {
        container.innerHTML = "<p>❌ Keine Anweisungen gefunden.</p>";
        return;
    }
    let html = "<table><tr><th>Betriebsstelle</th><th>Anweisungen</th></tr>";
    gefiltert.forEach(a => {
        html += `<tr><td>${a.Betriebsstelle}</td><td>${a.Anweisungen}</td></tr>`;
    });
    html += "</table>";
    container.innerHTML = html;
}

function zeigeAlleAnweisungen() {
    const container = document.getElementById("alleAnweisungen");
    if (anweisungen.length === 0) {
        container.innerHTML = "<p>❌ Keine Anweisungen verfügbar.</p>";
        return;
    }
    let html = "<table><tr><th>Zugnummer</th><th>Betriebsstelle</th><th>Anweisungen</th></tr>";
    anweisungen.forEach(a => {
        html += `<tr><td>${a.Zugnummer}</td><td>${a.Betriebsstelle}</td><td>${a.Anweisungen}</td></tr>`;
    });
    html += "</table>";
    container.innerHTML = html;
    container.classList.remove("hidden");
}

function zeigeAushang(bahnhof) {
    const container = document.getElementById("aushangDetails");
    if (!bahnhof || !aushang[bahnhof]) {
        container.innerHTML = "<p>Keine Daten vorhanden.</p>";
        return;
    }
    let html = "<h3>Ankunft</h3><table><tr><th>Zug</th><th>Zeit</th><th>Von</th></tr>";
    aushang[bahnhof].ankunft.forEach(e => {
        html += `<tr><td>${e.zug}</td><td>${e.zeit}</td><td>${e.von}</td></tr>`;
    });
    html += "</table><h3>Abfahrt</h3><table><tr><th>Zug</th><th>Zeit</th><th>Nach</th></tr>";
    aushang[bahnhof].abfahrt.forEach(e => {
        html += `<tr><td>${e.zug}</td><td>${e.zeit}</td><td>${e.nach}</td></tr>`;
    });
    html += "</table>";
    container.innerHTML = html;
}

document.getElementById("bahnhofDropdown").addEventListener("change", e => zeigeFahrordnung(e.target.value));
document.getElementById("zugDropdown").addEventListener("change", e => zeigeZugDetails(e.target.value));
document.getElementById("anweisungsZugDropdown").addEventListener("change", e => zeigeAnweisungen(e.target.value));
document.getElementById("aushangDropdown").addEventListener("change", e => zeigeAushang(e.target.value));
window.onload = initDropdowns;
</script>
</body>
</html>
'''

def exportiere_html_gui(xml_path: str, csv_path: str, output_path: str = "fahrplan_gui.html"):
    station_dict, train_list = xml_load(xml_path)
    for station_id, info in station_dict.items():
        if "typ" not in info:
            info["typ"] = ""

    anweisungen = csv_load(csv_path)
    anweisungen_dict = {(a["Zugnummer"], a["Betriebsstelle"]): a["Anweisungen"] for a in anweisungen}
    fahrordnung = generiere_bahnhofsfahrordnung(train_list, anweisungen_dict)
    aushang = generiere_aushangfahrplan(train_list, station_dict)
    verkehrstage_map = {zug["name"]: zeige_gueltigkeit(zug["name"]) for zug in train_list}

    html_content = HTML_TEMPLATE \
        .replace("__FAHRORDNUNG__", json.dumps(fahrordnung, ensure_ascii=False)) \
        .replace("__ZUEGE__", json.dumps(train_list, ensure_ascii=False)) \
        .replace("__ANWEISUNGEN__", json.dumps(anweisungen, ensure_ascii=False)) \
        .replace("__AUSHANG__", json.dumps(aushang, ensure_ascii=False)) \
        .replace("__VERKEHRSTAGE__", json.dumps(verkehrstage_map, ensure_ascii=False))

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html_content)

    print(f"✅ HTML-GUI exportiert nach {output_path}")
    webbrowser.open('file://' + str(Path(output_path).resolve()))

if __name__ == '__main__':
    BASIS_PFAD = os.path.dirname(os.path.abspath(__file__))
    xml_path = os.path.join(BASIS_PFAD, "legacy_data.xml")
    csv_path = os.path.join(BASIS_PFAD, "anweisungen.csv")
    exportiere_html_gui(xml_path, csv_path)
