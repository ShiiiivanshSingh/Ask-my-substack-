from flask import Flask, request, jsonify, render_template

import os
from pipeline import Pipeline
from gemini_client import GeminiClient
from article_loader import load_substack_kb, load_author_chunk
from article_kb import build_article_kb

app = Flask(__name__)

pipeline = Pipeline(api_client=GeminiClient(), cache_threshold=0.85, store_dir="store_shelf")

chunks = load_substack_kb("data/posts.csv")

extra_entries = {}
author_chunk = load_author_chunk("data/profile.csv")
if author_chunk:
    extra_entries["Author Profile"] = author_chunk

pipeline.kb = build_article_kb(chunks, extra_entries=extra_entries)
print(f"loaded {len(chunks)} article(s), {len(extra_entries)} extra entries")

ADMIN_TOKEN = os.environ.get("ADMIN_TOKEN")


@app.route("/")
def index():
    return render_template("index.html", article_count=len(chunks))


@app.route("/ask", methods=["POST"])
def ask():
    query = request.json.get("query", "").strip()
    if not query:
        return jsonify({"error": "empty query"}), 400
    try:
        result = pipeline.ask(query)
        return jsonify(result)
    except Exception as exc:
        err_str = str(exc)
        if "429" in err_str or "quota" in err_str.lower() or "resource" in err_str.lower():
            msg = "Gemini rate limit or quota hit — please wait a few seconds and try again."
        else:
            msg = f"Something went wrong on the server: {err_str[:120]}"
        return jsonify({"error": msg}), 502



@app.route("/clear-cache", methods=["POST"])
def clear_cache():
    if not ADMIN_TOKEN or request.headers.get("X-Admin-Token") != ADMIN_TOKEN:
        return jsonify({"error": "unauthorized"}), 403
    cleared = pipeline.clear_cache()
    return jsonify({"cleared": cleared, "cache_size": pipeline.cache_size()})


@app.route("/stats")
def stats():
    return jsonify({"cache_size": pipeline.cache_size(), "article_count": len(chunks)})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5051)))
