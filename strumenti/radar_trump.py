"""Il radar di Trump: copia gli ultimi post di Donald Trump su Truth Social dall'archivio pubblico
trumpstruth.org (feed RSS ufficiale) in radar-trump.json, tenendo le note già scritte
(mercati, riassunto, contesto, comporta, impatto, fonti). Uso: python3 strumenti/radar_trump.py"""
import html, json, pathlib, re, urllib.request, datetime, email.utils
import xml.etree.ElementTree as E

FEED = "https://www.trumpstruth.org/feed?limit=60"
NS = {"t": "https://www.trumpstruth.org/rss-extensions", "ts": "https://truthsocial.com/ns", "m": "http://search.yahoo.com/mrss/"}
FILE = pathlib.Path(__file__).resolve().parent.parent / "radar-trump.json"
TIENI = 60

def testo(h: str) -> str:
    h = re.sub(r'<span class="invisible">.*?</span>', "", h or "", flags=re.S)
    h = re.sub(r"</p>\s*<p>|<br\s*/?>", "\n", h).replace("</a>", "</a> ")
    t = html.unescape(re.sub(r"<[^>]+>", "", h))
    t = re.sub(r"^\s*View (video|image)\s*$", "", t, flags=re.M | re.I)
    t = re.split(r"\n(?:Reposted|Quoted) ", t)[0]  # la parte finale ripete il post condiviso
    t = re.sub(r"^RT:?\s+", "", t.strip())
    t = re.sub(r"^https://truthsocial\.com/\S+\s*", "", t)  # citazione di un post: il link è già nel pulsante
    return re.sub(r"\n{3,}", "\n\n", t).strip()

req = urllib.request.Request(FEED, headers={"User-Agent": "radar-sito/1.0"})
root = E.fromstring(urllib.request.urlopen(req, timeout=60).read())
vecchi = {}
if FILE.exists():
    vecchi = {p["id"]: p for p in json.loads(FILE.read_text()).get("post", [])}
post = []
for it in root.find("channel").findall("item"):
    pid = it.findtext("ts:originalId", namespaces=NS)
    url = it.findtext("ts:originalUrl", namespaces=NS)
    if not pid or not (url or "").startswith("https://truthsocial.com/"):
        continue
    media = [m.get("medium") for m in it.findall("m:content", NS)]
    p = {
        "id": pid,
        "quando": email.utils.parsedate_to_datetime(it.findtext("pubDate")).astimezone(datetime.timezone.utc).isoformat().replace("+00:00", "Z"),
        "testo": testo(it.findtext("description")),
        "url": url,
        "tipo": it.findtext("t:postType", namespaces=NS) or "original",
        "media": "video" if "video" in media else ("immagine" if "image" in media else None),
        "rimosso": it.findtext("t:removed", namespaces=NS) == "true",
    }
    for k in ("valutato", "mercati", "riassunto", "contesto", "comporta", "impatto", "fonti"):
        if k in vecchi.get(pid, {}):
            p[k] = vecchi[pid][k]
    post.append(p)
post.sort(key=lambda p: p["quando"], reverse=True)
post = post[:TIENI]
FILE.write_text(json.dumps({"aggiornato": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
                            "fonte": "trumpstruth.org", "post": post}, ensure_ascii=False, indent=1))
da_valutare = [p["id"] for p in post if not p.get("valutato")]
print("ok", len(post), "post;", len(da_valutare), "da valutare")
