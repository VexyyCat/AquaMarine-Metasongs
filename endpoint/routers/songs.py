from flask import Blueprint, request, jsonify, send_file
from bson import ObjectId
from datetime import datetime
from config import songs_col, searches_col
from routers.auth import require_auth
from services.musicbrainz_service import search_metadata
import os, shutil, zipfile, base64
from mutagen.mp3 import MP3
from mutagen.flac import FLAC

songs_bp = Blueprint("songs", __name__)
TEMP_DIR = "temp_files"
os.makedirs(TEMP_DIR, exist_ok=True)

# ── Helpers ──────────────────────────────────────────────────
def serialize(doc):
    doc["_id"] = str(doc["_id"])
    if "uploaded_by" in doc: doc["uploaded_by"] = str(doc["uploaded_by"])
    if "created_at"  in doc: doc["created_at"]  = str(doc["created_at"])
    return doc

def extract_metadata(filepath):
    ext  = os.path.splitext(filepath)[1].lower()
    meta = {"title": "", "artist": "", "album": "",
            "year": "", "genre": "", "track": "", "cover": None}
    try:
        if ext == ".mp3":
            audio = MP3(filepath)
            tags  = audio.tags
            if tags:
                meta["title"]  = str(tags.get("TIT2", ""))
                meta["artist"] = str(tags.get("TPE1", ""))
                meta["album"]  = str(tags.get("TALB", ""))
                meta["year"]   = str(tags.get("TDRC", ""))
                meta["genre"]  = str(tags.get("TCON", ""))
                meta["track"]  = str(tags.get("TRCK", ""))
                apic = tags.get("APIC:")
                if apic:
                    meta["cover"] = base64.b64encode(apic.data).decode()
        elif ext == ".flac":
            audio = FLAC(filepath)
            meta["title"]  = audio.get("title",  [""])[0]
            meta["artist"] = audio.get("artist", [""])[0]
            meta["album"]  = audio.get("album",  [""])[0]
            meta["year"]   = audio.get("date",   [""])[0]
            meta["genre"]  = audio.get("genre",  [""])[0]
            if audio.pictures:
                meta["cover"] = base64.b64encode(audio.pictures[0].data).decode()
    except Exception as e:
        print(f"Error extrayendo metadatos locales: {e}")
    return meta

# ── Endpoints ────────────────────────────────────────────────
@songs_bp.route("/upload", methods=["POST"])
@require_auth
def upload_audio(current_user):
    if "file" not in request.files:
        return jsonify({"error": "No se envió ningún archivo"}), 400

    file = request.files["file"]
    ext  = os.path.splitext(file.filename)[1].lower()
    if ext not in [".mp3", ".flac", ".ogg"]:
        return jsonify({"error": "Formato no soportado. Usa MP3, FLAC u OGG"}), 400

    # 1. Guardar archivo temporalmente
    filepath = os.path.join(TEMP_DIR, file.filename)
    file.save(filepath)

    # 2. Extraer metadatos locales del archivo
    local_meta = extract_metadata(filepath)
    print(f"Metadatos locales: título={local_meta.get('title')}, artista={local_meta.get('artist')}")

    # 3. Buscar metadatos enriquecidos en MusicBrainz
    title_query  = local_meta.get("title")  or os.path.splitext(file.filename)[0]
    artist_query = local_meta.get("artist") or ""

    print(f"Buscando en MusicBrainz: '{title_query}' - '{artist_query}'")
    web_meta = search_metadata(title_query, artist_query)
    print(f"Metadatos web: {web_meta}")

    # 4. Combinar: los datos web tienen prioridad, pero si faltan se usan los locales
    final_meta = {
        "title":  web_meta.get("title")  or local_meta.get("title")  or os.path.splitext(file.filename)[0],
        "artist": web_meta.get("artist") or local_meta.get("artist") or "",
        "album":  web_meta.get("album")  or local_meta.get("album")  or "",
        "year":   web_meta.get("year")   or local_meta.get("year")   or "",
        "genre":  web_meta.get("genre")  or local_meta.get("genre")  or "",
        "track":  web_meta.get("track")  or local_meta.get("track")  or "",
        "cover":  local_meta.get("cover"),  # La portada siempre del archivo local
        "musicbrainz_id": web_meta.get("musicbrainz_id", ""),
        "country": web_meta.get("country", ""),
        "length":  web_meta.get("length",  ""),
    }

    # 5. Guardar en MongoDB
    song = {
        "title":            final_meta["title"],
        "artist":           final_meta["artist"],
        "album":            final_meta["album"],
        "year":             final_meta["year"],
        "genre":            final_meta["genre"],
        "track":            final_meta["track"],
        "cover_base64":     final_meta["cover"],
        "musicbrainz_id":   final_meta["musicbrainz_id"],
        "country":          final_meta["country"],
        "length":           final_meta["length"],
        "file_format":      ext.replace(".", ""),
        "file_size":        os.path.getsize(filepath),
        "uploaded_by":      current_user["_id"],
        "created_at":       datetime.utcnow()
    }
    result = songs_col.insert_one(song)

    # 6. Registrar en tendencias
    searches_col.update_one(
        {"title": final_meta["title"], "artist": final_meta["artist"]},
        {
            "$inc": {"count": 1},
            "$set": {
                "album":      final_meta["album"],
                "genre":      final_meta["genre"],
                "query":      final_meta["title"].lower(),
                "updated_at": datetime.utcnow()
            },
            "$setOnInsert": {"created_at": datetime.utcnow()}
        },
        upsert=True
    )

    return jsonify({
        "song_id":  str(result.inserted_id),
        "filename": file.filename,
        "metadata": final_meta,
        "source":   "musicbrainz" if web_meta else "local"
    }), 201


@songs_bp.route("/search", methods=["GET"])
def search_songs():
    q     = request.args.get("q", "").strip()
    limit = int(request.args.get("limit", 20))
    if not q:
        return jsonify({"error": "Parámetro q requerido"}), 400

    results = list(songs_col.find(
        {"$or": [
            {"title":  {"$regex": q, "$options": "i"}},
            {"artist": {"$regex": q, "$options": "i"}},
            {"album":  {"$regex": q, "$options": "i"}},
            {"genre":  {"$regex": q, "$options": "i"}}
        ]},
        {"cover_base64": 0}
    ).limit(limit))

    searches_col.update_one(
        {"query": q.lower()},
        {"$inc": {"count": 1},
         "$set": {"updated_at": datetime.utcnow()},
         "$setOnInsert": {"created_at": datetime.utcnow()}},
        upsert=True
    )

    return jsonify([serialize(r) for r in results])


@songs_bp.route("/", methods=["GET"])
def list_songs():
    limit = int(request.args.get("limit", 20))
    skip  = int(request.args.get("skip", 0))
    songs = list(songs_col.find(
        {}, {"cover_base64": 0}
    ).sort("created_at", -1).skip(skip).limit(limit))
    return jsonify([serialize(s) for s in songs])


@songs_bp.route("/<song_id>", methods=["GET"])
def get_song(song_id):
    try:
        song = songs_col.find_one({"_id": ObjectId(song_id)})
    except Exception:
        return jsonify({"error": "ID inválido"}), 400
    if not song:
        return jsonify({"error": "Canción no encontrada"}), 404
    return jsonify(serialize(song))


@songs_bp.route("/download-zip/<song_id>", methods=["GET"])
def download_zip(song_id):
    try:
        song = songs_col.find_one({"_id": ObjectId(song_id)})
    except Exception:
        return jsonify({"error": "ID inválido"}), 400
    if not song:
        return jsonify({"error": "Canción no encontrada"}), 404

    zip_path = os.path.join(TEMP_DIR, f"{song_id}_metadata.zip")
    txt_path = os.path.join(TEMP_DIR, f"{song_id}_metadata.txt")

    with open(txt_path, "w", encoding="utf-8") as f:
        f.write(f"Título:         {song.get('title', '')}\n")
        f.write(f"Artista:        {song.get('artist', '')}\n")
        f.write(f"Álbum:          {song.get('album', '')}\n")
        f.write(f"Año:            {song.get('year', '')}\n")
        f.write(f"Género:         {song.get('genre', '')}\n")
        f.write(f"Pista:          {song.get('track', '')}\n")
        f.write(f"País:           {song.get('country', '')}\n")
        f.write(f"MusicBrainz ID: {song.get('musicbrainz_id', '')}\n")

    with zipfile.ZipFile(zip_path, "w") as zf:
        zf.write(txt_path, "metadata.txt")
        if song.get("cover_base64"):
            cover_path = os.path.join(TEMP_DIR, f"{song_id}_cover.jpg")
            with open(cover_path, "wb") as cf:
                cf.write(base64.b64decode(song["cover_base64"]))
            zf.write(cover_path, "cover.jpg")

    return send_file(zip_path, as_attachment=True,
                     download_name="aquamarine_metadata.zip")