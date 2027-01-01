"""Calcola la stagionalità mensile di indici e mercati dai dati ufficiali FRED (Federal Reserve Bank of St. Louis).
Uso: python3 strumenti/stagionalita.py  -> scrive stagionalita.json nella cartella principale."""
import csv, io, json, statistics, urllib.request, datetime, pathlib

INDICI = [
    ("nasdaq100", "Nasdaq 100", "NASDAQ100", "indici"),
    ("sp500", "S&P 500", "SP500", "indici"),
    ("dow", "Dow Jones", "DJIA", "indici"),
    ("nikkei", "Nikkei 225", "NIKKEI225", "indici"),
    ("vix", "VIX", "VIXCLS", "altri"),
    ("petrolio", "Petrolio WTI", "DCOILWTICO", "altri"),
    ("eurusd", "Euro/Dollaro", "DEXUSEU", "altri"),
    ("bitcoin", "Bitcoin", "CBBTCUSD", "altri"),
    ("dollaro", "Dollaro USA", "DTWEXBGS", "altri"),
]

def scarica(serie):
    url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={serie}"
    with urllib.request.urlopen(url, timeout=60) as r:
        testo = r.read().decode()
    righe = []
    for d, v in csv.reader(io.StringIO(testo)):
        try: righe.append((datetime.date.fromisoformat(d), float(v)))
        except ValueError: pass
    return righe

def calcola(righe):
    fine = {}  # (anno, mese) -> ultima chiusura del mese
    for d, v in righe: fine[(d.year, d.month)] = v
    chiavi = sorted(fine)
    oggi = datetime.date.today()
    rend = {}  # anno -> [12 valori o None]
    for i in range(1, len(chiavi)):
        (a, m), (pa, pm) = chiavi[i], chiavi[i - 1]
        if (a * 12 + m) - (pa * 12 + pm) != 1: continue
        if (a, m) == (oggi.year, oggi.month): continue  # mese non ancora chiuso
        rend.setdefault(a, [None] * 12)[m - 1] = round((fine[(a, m)] / fine[(pa, pm)] - 1) * 100, 2)
    mesi = []
    for m in range(12):
        v = [r[m] for r in rend.values() if r[m] is not None]
        mesi.append({
            "media": round(statistics.mean(v), 2), "mediana": round(statistics.median(v), 2),
            "positivi": sum(x > 0 for x in v), "anni": len(v),
            "migliore": max(v), "peggiore": min(v),
        })
    anni = sorted(rend)
    return {"da": anni[0], "a": anni[-1], "mesi": mesi, "anni": {str(a): rend[a] for a in anni}}

out = {"aggiornato": datetime.date.today().isoformat(),
       "fonte": "FRED, Federal Reserve Bank of St. Louis", "indici": []}
for id_, nome, serie, gruppo in INDICI:
    out["indici"].append({"id": id_, "nome": nome, "serie": serie, "gruppo": gruppo, **calcola(scarica(serie))})
pathlib.Path(__file__).resolve().parent.parent.joinpath("stagionalita.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")))
print("ok", [(i["nome"], i["da"], i["a"]) for i in out["indici"]])
