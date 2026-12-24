# Pametni turistički vodič s prostorno-vremenskim ograničenjima (tema 13)

Planira pješačku rutu po Banjaluci na osnovu položaja korisnika, radnog vremena i trenutnog vremena.
Tehnologije: Neo4j 5, Python, Streamlit, Ollama (gemma3:4b), Open-Meteo API.

## Pokretanje
    # 1. U Neo4j Desktop napraviti i pokrenuti instancu (korisnik neo4j, lozinka lozinka123)
    ollama pull gemma3:4b       # lokalni LLM
    pip install -r requirements.txt
    python db.py                # puni bazu (30 lokacija)
    streamlit run app.py

## Model podataka
`(:Lokacija {naziv, koordinate: point, radno_vrijeme, otvara, zatvara, tip, trajanje})-[:PRIPADA]->(:Kategorija {naziv})`

`otvara` i `zatvara` su minute od ponoći, radi bržeg poređenja.

## Napredni DB koncepti
- Tip `point` (WGS-84) i funkcija `point.distance()` (rezultat u metrima).
- `POINT INDEX` nad koordinatama, uz hint `USING POINT INDEX`.
- Prostorni, vremenski i kontekstualni filter u jednom Cypher upitu (`db.py`).
- Jedinstvenost naziva pomoću constrainta.


## Logika
1. LLM (Ollama) iz upita određuje kategorije i tip, uz JSON shemu. Ako LLM nije dostupan, koriste se ključne riječi. LLM ne piše Cypher, njegov izlaz se provjerava i prosljeđuje kao parametar.
2. Po kiši, temperaturi ispod 5 °C ili jakom vjetru biraju se samo zatvorene lokacije.
3. Ruta se gradi pohlepno: najbliža lokacija koja je otvorena pri dolasku i tokom posjete.

## Ograničenja
Udaljenost je vazdušna (uz faktor 1.3), ruta nije globalno optimalna, a radno vrijeme ne razlikuje dane u sedmici.
Koordinate i radno vrijeme su približni, demonstracioni podaci.
