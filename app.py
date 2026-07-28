import asyncio
import io

from flask import Flask, request, send_file, jsonify
from flask_cors import CORS
import edge_tts

app = Flask(__name__)
CORS(app)

VOCES = {
    "en": "en-US-JennyNeural",
    "fr": "fr-FR-DeniseNeural",
    "pt-BR": "pt-BR-FranciscaNeural",
    "es": "es-ES-ElviraNeural",
}


async def generar_audio(texto, voz_id):
    comunicar = edge_tts.Communicate(texto, voz_id)
    buffer = io.BytesIO()
    async for trozo in comunicar.stream():
        if trozo["type"] == "audio":
            buffer.write(trozo["data"])
    buffer.seek(0)
    return buffer


@app.route("/voz", methods=["POST"])
def voz():
    data = request.get_json(force=True)
    texto = (data.get("texto") or "").strip()
    idioma = data.get("idioma", "en")

    if not texto:
        return jsonify({"error": "Falta el texto a convertir en audio"}), 400

    voz_id = VOCES.get(idioma, VOCES["en"])

    try:
        buffer = asyncio.run(generar_audio(texto, voz_id))
        return send_file(buffer, mimetype="audio/mpeg")
    except Exception as e:
        return jsonify({"error": f"No se pudo generar el audio: {e}"}), 500


@app.route("/")
def home():
    return "Backend de audio funcionando. Envía un POST a /voz con {texto, idioma}."


if __name__ == "__main__":
    app.run(debug=True, port=5000)
