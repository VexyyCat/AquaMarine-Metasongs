from flask import Blueprint, jsonify
from bson import ObjectId
from datetime import datetime
from config import favorites_col, songs_col
from routers.auth import require_auth

favorites_bp = Blueprint("favorites", __name__)

def serialize(doc):
    doc["_id"] = str(doc["_id"])
    if "uploaded_by" in doc: doc["uploaded_by"] = str(doc["uploaded_by"])
    if "created_at"  in doc: doc["created_at"]  = str(doc["created_at"])
    return doc

@favorites_bp.route("/", methods=["GET"])
@require_auth
def get_favorites(current_user):
    favs   = list(favorites_col.find({"user_id": current_user["_id"]}))
    result = []
    for fav in favs:
        song = songs_col.find_one({"_id": fav["song_id"]}, {"cover_base64": 0})
        if song:
            song["favorited_at"] = str(fav["created_at"])
            result.append(serialize(song))
    return jsonify(result)


@favorites_bp.route("/<song_id>", methods=["POST"])
@require_auth
def add_favorite(current_user, song_id):
    try:
        sid = ObjectId(song_id)
    except Exception:
        return jsonify({"error": "ID inválido"}), 400

    if not songs_col.find_one({"_id": sid}):
        return jsonify({"error": "Canción no encontrada"}), 404

    if favorites_col.find_one({"user_id": current_user["_id"], "song_id": sid}):
        return jsonify({"error": "La canción ya está en favoritos"}), 400

    favorites_col.insert_one({
        "user_id":    current_user["_id"],
        "song_id":    sid,
        "created_at": datetime.utcnow()
    })
    return jsonify({"message": "Agregado a favoritos"}), 201


@favorites_bp.route("/<song_id>", methods=["DELETE"])
@require_auth
def remove_favorite(current_user, song_id):
    try:
        sid = ObjectId(song_id)
    except Exception:
        return jsonify({"error": "ID inválido"}), 400

    result = favorites_col.delete_one({
        "user_id": current_user["_id"], "song_id": sid
    })
    if result.deleted_count == 0:
        return jsonify({"error": "Favorito no encontrado"}), 404
    return jsonify({"message": "Eliminado de favoritos"})


@favorites_bp.route("/check/<song_id>", methods=["GET"])
@require_auth
def check_favorite(current_user, song_id):
    try:
        sid = ObjectId(song_id)
    except Exception:
        return jsonify({"error": "ID inválido"}), 400
    exists = favorites_col.find_one({
        "user_id": current_user["_id"], "song_id": sid
    })
    return jsonify({"is_favorite": exists is not None})