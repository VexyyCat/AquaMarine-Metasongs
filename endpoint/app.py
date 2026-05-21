from flask import Flask
from flask_cors import CORS
from routers.auth      import auth_bp
from routers.songs     import songs_bp
from routers.searches  import searches_bp
from routers.favorites import favorites_bp
from routers.trends    import trends_bp

app = Flask(__name__)
CORS(app, origins=["http://localhost:4200"])

app.register_blueprint(auth_bp,      url_prefix="/auth")
app.register_blueprint(songs_bp,     url_prefix="/songs")
app.register_blueprint(searches_bp,  url_prefix="/searches")
app.register_blueprint(favorites_bp, url_prefix="/favorites")
app.register_blueprint(trends_bp,    url_prefix="/trends")

@app.route("/")
def root():
    return {"message": "AquAPI", "status": "running"}

#if __name__ == "__main__":
#    app.run(debug=True, port=8000)
if __name__ == "__main__":
    app.run(debug=False, host='0.0.0.0', port=8000)