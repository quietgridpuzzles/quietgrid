"""Large print word searches: 12x12, words run only across (left to right) or down, 10-11 words each."""
import sys, os, json, random
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "gen"))
import ws as W
THEMES = {
 "Seaside Holiday": "PIER BEACH DECKCHAIR ICECREAM BUCKET SPADE SANDCASTLE SEAGULL PROMENADE CHIPS ROCKPOOL",
 "Sunday Roast": "GRAVY POTATOES CARROTS PARSNIPS STUFFING CHICKEN PUDDING CABBAGE CUSTARD BEEF PEAS",
 "Knitting and Sewing": "NEEDLE THREAD THIMBLE BUTTON WOOL PATTERN SCARF CARDIGAN STITCH BOBBIN PINS",
 "Village Fete": "RAFFLE TOMBOLA BUNTING MARQUEE CAKES JAM BANDSTAND STALLS PRIZES DOGSHOW MAYPOLE",
 "Dance Hall": "WALTZ FOXTROT TANGO QUICKSTEP RUMBA JIVE CHARLESTON PARTNER ORCHESTRA BALLROOM SWING",
 "Garden Flowers": "ROSES TULIPS DAFFODIL PANSY LUPIN DAHLIA SWEETPEA POPPY LAVENDER PEONY ASTER",
 "Weather Words": "SUNSHINE RAINBOW DRIZZLE THUNDER BREEZE FROST CLOUDS SNOWFLAKE FOG HAIL STORM",
 "At the Railway Station": "PLATFORM TICKET GUARD WHISTLE TRAIN CARRIAGE SIGNAL PORTER CLOCK LUGGAGE STEAM",
}
rng = random.Random(1212)
out = []
for name, s in THEMES.items():
    words = W.clean_words(s.split(), 12, 11)
    r = W.make(words, [(1, 0), (0, 1)], rng, N=12)
    assert r, name
    g, place = r
    out.append(dict(theme=name, N=12, grid=g, place=place, words=words))
json.dump(out, open(os.path.join(ROOT, "data", "ws_large.json"), "w"), separators=(",", ":"))
print([(p["theme"], len(p["words"])) for p in out])
