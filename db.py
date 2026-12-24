from pathlib import Path
from neo4j import GraphDatabase

driver = GraphDatabase.driver("bolt://localhost:7687", auth=("neo4j", "lozinka123"))


UPIT = """
MATCH (l:Lokacija)-[:PRIPADA]->(k:Kategorija)
USING POINT INDEX l:Lokacija(koordinate)
WHERE point.distance(l.koordinate, point({latitude: $lat, longitude: $lon})) <= $radius
  AND (size($kategorije) = 0 OR k.naziv IN $kategorije)
  AND ($tip IS NULL OR l.tip = $tip)
  AND NOT l.naziv IN $posjeceno
WITH l, k, point.distance(l.koordinate, point({latitude: $lat, longitude: $lon})) AS d
// pješačenje: 75 m/min, faktor 1.3 jer ulice nisu prave linije
WITH l, k, d, $sada + toInteger(ceil(d * 1.3 / 75)) AS dolazak
WHERE dolazak >= l.otvara AND dolazak + l.trajanje <= l.zatvara
RETURN l.naziv AS naziv, k.naziv AS kategorija, l.tip AS tip,
       l.radno_vrijeme AS radno_vrijeme, l.trajanje AS trajanje,
       l.koordinate.latitude AS lat, l.koordinate.longitude AS lon,
       round(d) AS udaljenost_m, dolazak
ORDER BY d
"""

def kandidati(lat, lon, radius, sada, kategorije, tip, posjeceno=()):
    records, _, _ = driver.execute_query(
        UPIT, lat=lat, lon=lon, radius=radius, sada=sada,
        kategorije=kategorije, tip=tip, posjeceno=list(posjeceno))
    return [r.data() for r in records]

def ruta(lat, lon, radius, sada, kraj, kategorije, tip):
    
    plan = []
    while True:
        posjeceno = [s["naziv"] for s in plan]
        sljedeca = next((k for k in kandidati(lat, lon, radius, sada, kategorije, tip, posjeceno)
                         if k["dolazak"] + k["trajanje"] <= kraj), None)
        if not sljedeca:
            return plan
        plan.append(sljedeca)
        lat, lon = sljedeca["lat"], sljedeca["lon"]
        sada = sljedeca["dolazak"] + sljedeca["trajanje"]

if __name__ == "__main__":  
    tekst = Path(__file__).with_name("seed.cypher").read_text(encoding="utf-8")
    for naredba in filter(str.strip, tekst.split(";")):
        driver.execute_query(naredba)
    print("Baza je napunjena.")
