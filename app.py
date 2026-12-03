import os
import unicodedata
from pathlib import Path

from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

app.config["MAX_CONTENT_LENGTH"] = 32 * 1024

AAA_KEY = os.environ.get("AAA", "")

BASE_DIR = Path(__file__).resolve().parent
DOCUMENTATION_PATH = BASE_DIR / "doc" / "podpora.md"

try:
    documentation = DOCUMENTATION_PATH.read_text(encoding="utf-8")
except FileNotFoundError:
    documentation = ""


def normalize(text):
    return "".join(
        c for c in unicodedata.normalize("NFD", text.lower())
        if not unicodedata.combining(c)
    )


@app.get("/")
def home():
    return "VDF Support Backend is running"


@app.get("/health")
def health():
    return jsonify({
        "status": "ok",
        "documentation": bool(documentation.strip()),
        "aaa_configured": bool(AAA_KEY)
    })


@app.post("/chat")
def chat():
    data = request.get_json(silent=True) or {}
    message = data.get("message", "")

    if not isinstance(message, str) or not message.strip():
        return jsonify({"error": "Dotaz je prázdný."}), 400

    if not documentation.strip():
        return jsonify({"error": "Chybí dokumentace doc/podpora.md."}), 500

    dotaz = normalize(message.strip())

    temata = {
        "e104": "2. Chyba E104",
        "aktualizaci": "3. Hra se po aktualizaci nespustí",
        "nespusti": "1. Instalace a první spuštění",
        "instalace": "1. Instalace a první spuštění",
        "pada": "4. Hra padá během hraní",
        "fps": "5. Problémy s výkonem",
        "seka": "5. Problémy s výkonem",
        "vykon": "5. Problémy s výkonem",
        "prihlas": "6. Přihlášení do účtu",
        "heslo": "6. Přihlášení do účtu",
        "dlc": "8. DLC",
        "knihovn": "7. Zakoupená hra se nezobrazuje",
        "penize": "9. Vrácení platby",
        "refund": "9. Vrácení platby",
        "vraceni": "9. Vrácení platby"
    }

    reply = "Dokumentace neobsahuje řešení tohoto problému."

    for slovo, nadpis in temata.items():
        if slovo in dotaz:
            zacatek = documentation.find("## " + nadpis)
            if zacatek != -1:
                konec = documentation.find("\n---", zacatek)
                if konec == -1:
                    konec = len(documentation)
                reply = documentation[zacatek:konec].replace("## ", "").replace("**", "").strip()
                break

    return jsonify({"reply": reply})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    app.run(host="0.0.0.0", port=port, debug=False)
