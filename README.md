# Dati del sito maricaguglielmi.it

Archivio pubblico letto dal sito:

- `notizie.json`: le notizie della pagina Notizie, aggiornate ogni ora (ultime 48 ore).
- `trimestrali.json`: le date delle trimestrali, controllate ogni lunedì.
- `stagionalita.json`: rendimento medio mese per mese di Nasdaq, Nasdaq 100, S&P 500, Dow Jones e Nikkei 225, calcolato con `strumenti/stagionalita.py` dai dati ufficiali FRED (Federal Reserve Bank of St. Louis). Si aggiorna a inizio mese.
- `analisi.json` + `analisi/img/`: l'analisi del mese (la più nuova per prima), con copertina e grafici.
- `riepilogo.json`: «In breve», i 3 fatti più importanti delle ultime 24 ore, scritti mattina e sera partendo da notizie.json. Il sito lo nasconde se ha più di 36 ore.
- `radar-trump.json`: gli ultimi post di Donald Trump su Truth Social, copiati con `strumenti/radar_trump.py` dall'archivio pubblico trumpstruth.org, con le note «mercati» (riassunto in italiano e cosa può muovere). Aggiornato ogni ora. Non è consulenza finanziaria.

Notizie selezionate e riassunte con l'aiuto dell'intelligenza artificiale. Non sono consigli di investimento.
