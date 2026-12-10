from flask import Flask

from authentication.google_auth import init_google
from config.db import init_db
from config.settings import S


def create_app():
    app = Flask(__name__, template_folder=str(S.BASE_DIR / "templates"), static_folder=str(S.BASE_DIR / "static"))
    app.config.update(SECRET_KEY=S.SECRET_KEY, MAX_CONTENT_LENGTH=5 * 1024 * 1024,
                      SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax",
                      SESSION_COOKIE_SECURE=S.COOKIE_SECURE)
    init_db(app)
    init_google(app)
    from backend.routes import api, pages
    app.register_blueprint(pages)
    app.register_blueprint(api)
    return app
