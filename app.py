"""Our Love, Our Forever ❤️ — Multi-Chapter Romantic Flask Application."""

from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import Any, Dict

from flask import Flask, Response, abort, jsonify, render_template, send_file, send_from_directory

from poster_generator import generate_4k_poster
from services.languages import get_language_entries
from services.outline_generator import generate_multilingual_outline

BASE_DIR = Path(__file__).resolve().parent
CONFIG_PATH = BASE_DIR / "config.json"
MODELS_DIR = BASE_DIR / "models"
GENERATED_DIR = BASE_DIR / "generated"
IMAGES_DIR = BASE_DIR / "static" / "images"
FONTS_DIR = BASE_DIR / "static" / "fonts"
MUSIC_DIR = BASE_DIR / "static" / "music"

for _d in (GENERATED_DIR, IMAGES_DIR, FONTS_DIR, MUSIC_DIR):
    _d.mkdir(parents=True, exist_ok=True)

app = Flask(__name__)


def load_config() -> Dict[str, Any]:
    with CONFIG_PATH.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def load_hotspots() -> list[dict[str, Any]]:
    hp = IMAGES_DIR / "outline_hotspots.json"
    if not hp.exists():
        return []
    with hp.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def _asset_status() -> Dict[str, Any]:
    poster_4k = GENERATED_DIR / "poster_4k_love.png"
    trans_4k = GENERATED_DIR / "outline_4k_transparent.png"
    dark_4k = GENERATED_DIR / "outline_4k_dark.png"
    return {
        "outline_transparent_ready": trans_4k.exists(),
        "outline_dark_ready": dark_4k.exists(),
        "poster_ready": poster_4k.exists(),
        "poster_size_mb": round(poster_4k.stat().st_size / (1024 * 1024), 2) if poster_4k.exists() else 0,
        "cache_bust": int(time.time()),
    }


def _render_chapter(chapter_num: int, template_name: str):
    if chapter_num < 1 or chapter_num > 15:
        abort(404)
    cfg = load_config()
    languages = get_language_entries()
    music_rel = cfg.get("music", {}).get("file", "static/music/padigapulo.mp3")
    music_available = (BASE_DIR / music_rel).exists()
    chapters = cfg.get("chapters_meta", [])
    prev_num = chapter_num - 1 if chapter_num > 1 else None
    next_num = chapter_num + 1 if chapter_num < 15 else None

    return render_template(
        template_name,
        cfg=cfg,
        chapter_num=chapter_num,
        total_chapters=len(chapters) or 15,
        chapters=chapters,
        prev_url=f"/chapter{prev_num}" if prev_num else None,
        next_url=f"/chapter{next_num}" if next_num else None,
        languages=languages,
        hotspots=load_hotspots() if chapter_num == 2 else [],
        music_available=music_available,
        status=_asset_status(),
    )


@app.route("/")
def index():
    return _render_chapter(1, "index.html")


@app.route("/chapter<int:num>")
def chapter_route(num: int):
    if num < 1 or num > 15:
        abort(404)
    return _render_chapter(num, f"chapter{num}.html")


@app.route("/chapter/<int:num>")
def chapter_slash_route(num: int):
    return chapter_route(num)


@app.route("/favicon.ico")
def favicon():
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
        '<path fill="#ff5fa2" d="M32 56C14 42 4 30 4 19 4 10 11 4 19 4c5 0 10 3 13 8'
        ' 3-5 8-8 13-8 8 0 15 6 15 15 0 11-10 23-28 37z"/></svg>'
    )
    return Response(svg, mimetype="image/svg+xml")


@app.route("/health")
def health():
    return jsonify({"status": "ok", "chapters": 15, "languages": len(get_language_entries())})


@app.route("/api/config")
def api_config():
    return jsonify({"config": load_config(), "languages_count": len(get_language_entries()), "status": _asset_status()})


@app.route("/api/languages")
def api_languages():
    entries = get_language_entries()
    return jsonify({"count": len(entries), "languages": entries})


@app.route("/api/hotspots")
def api_hotspots():
    hs = load_hotspots()
    return jsonify({"count": len(hs), "hotspots": hs})


@app.route("/api/generate-outline", methods=["POST"])
def api_generate_outline():
    cfg = load_config()
    source_rel = cfg.get("photos", {}).get("original_couple", "static/images/uploaded-real-photos/original_couple.jpg")
    source_path = BASE_DIR / source_rel
    result = generate_multilingual_outline(source_path, MODELS_DIR, GENERATED_DIR, IMAGES_DIR)
    ts = int(time.time())
    return jsonify(
        {
            "ok": True,
            "result": result,
            "web_dark_url": f"/static/images/outline_web.png?t={ts}",
            "web_transparent_url": f"/static/images/outline_transparent_web.png?t={ts}",
            "hotspots": load_hotspots(),
            "status": _asset_status(),
        }
    )


@app.route("/api/generate-poster", methods=["POST"])
def api_generate_poster():
    cfg = load_config()
    source_rel = cfg.get("photos", {}).get("original_couple", "static/images/uploaded-real-photos/original_couple.jpg")
    source_path = BASE_DIR / source_rel
    outline_trans = GENERATED_DIR / "outline_4k_transparent.png"
    if not outline_trans.exists():
        generate_multilingual_outline(source_path, MODELS_DIR, GENERATED_DIR, IMAGES_DIR)

    poster_cfg = cfg.get("poster", {})
    result = generate_4k_poster(
        original_photo_path=source_path,
        outline_transparent_path=outline_trans,
        fonts_dir=FONTS_DIR,
        generated_dir=GENERATED_DIR,
        web_images_dir=IMAGES_DIR,
        title=poster_cfg.get("title", "MY DAPPU ❤️"),
        subtitle=poster_cfg.get("subtitle", "A Thousand Languages, One Love."),
        footer_quote=poster_cfg.get("footer_quote", "Wherever you are, I will always be there with you."),
    )
    ts = int(time.time())
    return jsonify(
        {
            "ok": True,
            "result": result,
            "poster_preview_url": f"/static/images/poster_preview.png?t={ts}",
            "download_url": "/api/download/poster",
            "status": _asset_status(),
        }
    )


@app.route("/api/download/poster")
def download_poster():
    p = GENERATED_DIR / "poster_4k_love.png"
    if not p.exists():
        api_generate_poster()
    return send_file(p, mimetype="image/png", as_attachment=True, download_name="MY_DAPPU_Our_Love_Our_Forever_4K_Poster.png")


@app.route("/api/download/outline-transparent")
def download_outline_transparent():
    p = GENERATED_DIR / "outline_4k_transparent.png"
    if not p.exists():
        api_generate_outline()
    return send_file(p, mimetype="image/png", as_attachment=True, download_name="MY_DAPPU_Multilingual_Outline_4K_Transparent.png")


@app.route("/api/download/outline-dark")
def download_outline_dark():
    p = GENERATED_DIR / "outline_4k_dark.png"
    if not p.exists():
        api_generate_outline()
    return send_file(p, mimetype="image/png", as_attachment=True, download_name="MY_DAPPU_Multilingual_Outline_4K_Dark.png")


@app.route("/generated/<path:filename>")
def serve_generated(filename: str):
    return send_from_directory(GENERATED_DIR, filename)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5050"))
    app.run(host="0.0.0.0", port=port, debug=False)
