from flask import Blueprint, jsonify
from config import searches_col, songs_col

trends_bp = Blueprint("trends", __name__)

def serialize(doc):
    doc["_id"] = str(doc["_id"])
    if "created_at" in doc: doc["created_at"] = str(doc["created_at"])
    return doc

@trends_bp.route("/", methods=["GET"])
def get_trends():
    top_searches = list(searches_col.find(
        {}, {"_id": 0, "title": 1, "artist": 1,
             "album": 1, "genre": 1, "count": 1}
    ).sort("count", -1).limit(10))

    genre_pipeline = [
        {"$match": {"genre": {"$exists": True, "$ne": ""}}},
        {"$group": {"_id": "$genre", "total": {"$sum": "$count"}}},
        {"$sort": {"total": -1}},
        {"$limit": 6},
        {"$project": {"_id": 0, "genre": "$_id", "total": 1}}
    ]

    artist_pipeline = [
        {"$match": {"artist": {"$exists": True, "$ne": ""}}},
        {"$group": {"_id": "$artist", "total": {"$sum": "$count"}}},
        {"$sort": {"total": -1}},
        {"$limit": 5},
        {"$project": {"_id": 0, "artist": "$_id", "total": 1}}
    ]

    recent_songs = list(songs_col.find(
        {}, {"title": 1, "artist": 1, "genre": 1, "created_at": 1}
    ).sort("created_at", -1).limit(5))
    
    return jsonify({
        "stats": {
            "total_songs":    songs_col.count_documents({}),
            "total_searches": searches_col.count_documents({}),
            "total_artists":  len(searches_col.distinct("artist")),
            "total_genres":   len(searches_col.distinct("genre")),
        },
        "top_searches": top_searches,
        "top_genres":   list(searches_col.aggregate(genre_pipeline)),
        "top_artists":  list(searches_col.aggregate(artist_pipeline)),
        "recent_songs": [serialize(s) for s in recent_songs]
    })


@trends_bp.route("/stats", methods=["GET"])
def get_stats():
    return jsonify({
        "total_songs":    songs_col.count_documents({}),
        "total_searches": searches_col.count_documents({}),
        "total_artists":  len(searches_col.distinct("artist")),
        "total_genres":   len(searches_col.distinct("genre")),
    })