from flask import Blueprint, request, jsonify
from passlib.context import CryptContext
from bson import ObjectId
from datetime import datetime, timedelta
from config import users_col
import jwt
import functools

auth_bp = Blueprint("auth", __name__)
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

SECRET_KEY = "aquamarine_secret_key_2025"
ALGORITHM  = "HS256"
TOKEN_EXPIRE_MINUTES = 60

# ── Helpers ──────────────────────────────────────────────────
def create_token(data: dict) -> str:
    payload = data.copy()
    payload["exp"] = datetime.utcnow() + timedelta(minutes=TOKEN_EXPIRE_MINUTES)
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

def get_current_user():
    auth_header = request.headers.get("Authorization", "")
    if not auth_header.startswith("Bearer "):
        return None, (jsonify({"error": "Token requerido"}), 401)
    token = auth_header.split(" ")[1]
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user = users_col.find_one({"_id": ObjectId(payload["sub"])})
        if not user:
            return None, (jsonify({"error": "Usuario no encontrado"}), 401)
        return user, None
    except jwt.ExpiredSignatureError:
        return None, (jsonify({"error": "Token expirado"}), 401)
    except jwt.InvalidTokenError:
        return None, (jsonify({"error": "Token inválido"}), 401)

def require_auth(f):
    @functools.wraps(f)
    def decorated(*args, **kwargs):
        user, error = get_current_user()
        if error:
            return error
        return f(current_user=user, *args, **kwargs)
    return decorated

# ── Endpoints ────────────────────────────────────────────────
@auth_bp.route("/register", methods=["POST"])
def register():
    body = request.get_json()
    if not body:
        return jsonify({"error": "Body requerido"}), 400

    username = body.get("username", "").strip()
    email    = body.get("email", "").strip()
    password = body.get("password", "")

    if not username or not email or not password:
        return jsonify({"error": "Todos los campos son requeridos"}), 400
    if users_col.find_one({"email": email}):
        return jsonify({"error": "El email ya está registrado"}), 400
    if users_col.find_one({"username": username}):
        return jsonify({"error": "El nombre de usuario ya está en uso"}), 400

    user = {
        "username":   username,
        "email":      email,
        "password":   pwd_context.hash(password[:72]),
        "avatar":     None,
        "is_active":  True,
        "created_at": datetime.utcnow(),
        "last_login": None
    }
    result = users_col.insert_one(user)
    return jsonify({"message": "Usuario creado exitosamente", "id": str(result.inserted_id)}), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    body = request.get_json()
    if not body:
        return jsonify({"error": "Body requerido"}), 400

    email    = body.get("email", "").strip()
    password = body.get("password", "")

    user = users_col.find_one({"email": email})
    if not user or not pwd_context.verify(password, user["password"]):
        return jsonify({"error": "Credenciales incorrectas"}), 401

    users_col.update_one(
        {"_id": user["_id"]},
        {"$set": {"last_login": datetime.utcnow()}}
    )
    token = create_token({"sub": str(user["_id"]), "username": user["username"]})
    return jsonify({
        "access_token": token,
        "token_type":   "bearer",
        "username":     user["username"]
    })

@auth_bp.route("/me", methods=["GET"])
@require_auth
def get_me(current_user):
    from config import songs_col, favorites_col
    uploads_count   = songs_col.count_documents({"uploaded_by": current_user["_id"]})
    favorites_count = favorites_col.count_documents({"user_id": current_user["_id"]})
    return jsonify({
        "id":          str(current_user["_id"]),
        "username":    current_user["username"],
        "email":       current_user["email"],
        "avatar":      current_user.get("avatar"),
        "description": current_user.get("description", ""),
        "created_at":  str(current_user["created_at"]),
        "last_login":  str(current_user.get("last_login")),
        "uploads_count":   uploads_count,
        "favorites_count": favorites_count
    })


@auth_bp.route("/me", methods=["PUT"])
@require_auth
def update_me(current_user):
    body = request.get_json() or {}
    updates = {}

    if "username" in body:
        if users_col.find_one({"username": body["username"],
                                "_id": {"$ne": current_user["_id"]}}):
            return jsonify({"error": "Nombre de usuario ya en uso"}), 400
        updates["username"] = body["username"]
    if "avatar" in body:
        updates["avatar"] = body["avatar"]

    if updates:
        users_col.update_one({"_id": current_user["_id"]}, {"$set": updates})
    return jsonify({"message": "Perfil actualizado"})

@auth_bp.route("/me/avatar", methods=["PUT"])
@require_auth
def update_avatar(current_user):
    body = request.get_json() or {}
    avatar = body.get("avatar", "").strip()
    if not avatar:
        return jsonify({"error": "Avatar requerido"}), 400
    users_col.update_one(
        {"_id": current_user["_id"]},
        {"$set": {"avatar": avatar}}
    )
    return jsonify({"message": "Avatar actualizado", "avatar": avatar})


@auth_bp.route("/me/profile", methods=["PUT"])
@require_auth
def update_profile(current_user):
    body = request.get_json() or {}
    updates = {}
    if "username"    in body: updates["username"]    = body["username"].strip()
    if "description" in body: updates["description"] = body["description"].strip()[:200]
    if "avatar"      in body: updates["avatar"]      = body["avatar"].strip()
    if not updates:
        return jsonify({"error": "Nada que actualizar"}), 400
    if "username" in updates:
        if users_col.find_one({"username": updates["username"],
                               "_id": {"$ne": current_user["_id"]}}):
            return jsonify({"error": "Nombre de usuario ya en uso"}), 400
    users_col.update_one({"_id": current_user["_id"]}, {"$set": updates})
    return jsonify({"message": "Perfil actualizado"})