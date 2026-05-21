from flask import Blueprint, jsonify
from config import searches_col

searches_bp = Blueprint("searches", __name__)

def serialize(doc):
    doc["_id"] = str(doc["_id"])
    if "created_at" in doc: doc["created_at"] = str(doc["created_at"])
    if "updated_at" in doc: doc["updated_at"] = str(doc["updated_at"])
    return doc

@searches_bp.route("/", methods=["GET"])
def list_searches():
    results = list(searches_col.find(
        {}, {"query": 1, "title": 1, "artist": 1, "genre": 1,
             "count": 1, "created_at": 1}
    ).sort("created_at", -1).limit(20))
    return jsonify([serialize(r) for r in results])


@searches_bp.route("/trending", methods=["GET"])
def trending():
    results = list(searches_col.find(
        {}, {"_id": 0, "query": 1, "title": 1, "artist": 1,
             "album": 1, "genre": 1, "count": 1}
    ).sort("count", -1).limit(10))
    return jsonify(results)


@searches_bp.route("/by-genre", methods=["GET"])
def by_genre():
    pipeline = [
        {"$match": {"genre": {"$exists": True, "$ne": ""}}},
        {"$group": {"_id": "$genre", "total": {"$sum": "$count"}}},
        {"$sort": {"total": -1}},
        {"$limit": 6},
        {"$project": {"_id": 0, "genre": "$_id", "total": 1}}
    ]
    return jsonify(list(searches_col.aggregate(pipeline)))


@searches_bp.route("/by-artist", methods=["GET"])
def by_artist():
    pipeline = [
        {"$match": {"artist": {"$exists": True, "$ne": ""}}},
        {"$group": {"_id": "$artist", "total": {"$sum": "$count"}}},
        {"$sort": {"total": -1}},
        {"$limit": 10},
        {"$project": {"_id": 0, "artist": "$_id", "total": 1}}
    ]
    return jsonify(list(searches_col.aggregate(pipeline)))