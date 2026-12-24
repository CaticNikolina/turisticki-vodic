"""Tumačenje korisničkog upita lokalnim LLM modelom."""
import json
import requests

MODEL = "gemma3:4b"

def tumaci(upit, dozvoljene):
    """Vraća (kategorije, tip). Baca izuzetak ako Ollama ne radi ili odgovor nije ispravan."""
    shema = {
        "type": "object",
        "properties": {
            "kategorije": {"type": "array", "items": {"type": "string", "enum": dozvoljene}},
            "tip": {"type": "string", "enum": ["otvoreno", "zatvoreno", "svejedno"]},
        },
        "required": ["kategorije", "tip"],
    }
    sistem = ("Ti si asistent turističkog vodiča. Iz upita odredi tražene kategorije lokacija "
              f"(dozvoljene: {', '.join(dozvoljene)}) i tip prostora. Ako korisnik ne navede "
              "kategoriju, vrati praznu listu. Ako ne navede želi li unutra ili vani, tip je svejedno.")
    r = requests.post("http://localhost:11434/api/chat", timeout=60, json={
        "model": MODEL, "stream": False, "format": shema,
        "options": {"temperature": 0},
        "messages": [{"role": "system", "content": sistem},
                     {"role": "user", "content": upit}]})
    r.raise_for_status()
    odgovor = json.loads(r.json()["message"]["content"])
    kategorije = sorted({k for k in odgovor["kategorije"] if k in dozvoljene})
    tip = odgovor["tip"] if odgovor["tip"] in ("otvoreno", "zatvoreno") else None
    return kategorije, tip
