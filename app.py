import os
from flask import Flask, render_template, request, jsonify
from translation import TranslatorService

app = Flask(__name__, static_folder="static", template_folder="templates")
translator_service = TranslatorService(models_dir=os.path.join(os.path.dirname(__file__), "models"))

@app.route("/")
def index():
	return render_template("index.html")

@app.route("/api/languages", methods=["GET"])
def api_languages():
	languages = translator_service.get_supported_languages()
	return jsonify({"languages": languages})

@app.route("/api/translate", methods=["POST"])
def api_translate():
	data = request.get_json(silent=True) or {}
	text = data.get("text", "")
	source = data.get("source", "auto")
	target = data.get("target", "zh")
	if not text.strip():
		return jsonify({"ok": False, "error": "Empty text"}), 400
	try:
		translated = translator_service.translate(text=text, source_lang=source, target_lang=target)
		return jsonify({"ok": True, "result": translated})
	except Exception as exc:
		return jsonify({"ok": False, "error": str(exc)}), 500

if __name__ == "__main__":
	# Bind to all interfaces so mobile devices on the LAN can access
	app.run(host="0.0.0.0", port=9198, debug=True)
