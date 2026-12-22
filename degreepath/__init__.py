"""مسارك (DegreePath AI) - application factory."""
import os
import threading

from flask import Flask, abort, jsonify, request, send_from_directory


def create_app(test_config=None):
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    app = Flask(__name__, static_folder=os.path.join(base, "static"), static_url_path="")
    app.config["DATABASE"] = os.environ.get("DATABASE_URL") or os.path.join(
        base, "degreepath.sqlite3"
    )
    app.config["ADMIN_PASSWORD"] = os.environ.get("ADMIN_PASSWORD", "")
    # the feed can be switched off from the environment: during a demo the bulk
    # refresh holds the database write lock long enough to stall sign-in
    app.config["FEED_AUTO"] = os.environ.get("FEED_AUTO", "1") not in ("0", "false", "False")
    app.config["JSON_AS_ASCII"] = False
    if test_config:
        app.config.update(test_config)

    app.json.ensure_ascii = False
    app.config["MAX_CONTENT_LENGTH"] = 1024 * 1024
    # never run the debugger/reloader in a deployed process, whatever the env says
    app.config["DEBUG"] = False

    # Render terminates TLS at a proxy: trust exactly one hop for the client IP.
    if os.environ.get("RENDER") or os.environ.get("TRUST_PROXY") == "1":
        from werkzeug.middleware.proxy_fix import ProxyFix

        app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=0)

    from . import security

    app.after_request(security.add_headers)

    from . import db

    db.init_app(app)

    from . import feed

    # The schema, the seed and the feed check all talk to the database. Doing that
    # during import means a slow or unreachable database keeps the process from
    # binding its port, and the deploy is killed with no traceback in the log.
    # So it runs in the background (and on the first request as a fallback) while
    # the server is already listening.
    state = {"ready": False, "error": None}
    boot_lock = threading.Lock()

    def bootstrap_locked():
        """Runs while the caller already holds boot_lock."""
        if state["ready"]:
            return
        app.logger.warning("bootstrap: init_db start")
        db.init_db(app)
        app.logger.warning("bootstrap: init_db done")
        state["ready"] = True
        state["error"] = None

    def bootstrap():
        if state["ready"]:
            return
        with boot_lock:
            bootstrap_locked()

    def post_boot():
        """Feed refresh and the old-session purge: slow, and nothing waits on them."""
        try:
            with app.app_context():
                feed.maybe_refresh(app, db.get_db())
                security.purge_old()
        except Exception:
            app.logger.exception("post-boot tasks failed")

    def bootstrap_safe():
        try:
            bootstrap()
            threading.Thread(target=post_boot, name="post-boot", daemon=True).start()
        except Exception as exc:  # keep the process up and make the failure visible
            state["error"] = str(exc)[:300]
            app.logger.exception("database bootstrap failed")

    if test_config:
        # tests create the app and use the database straight away: run it inline
        bootstrap_safe()
    # In production nothing runs here: gunicorn forks its workers after importing
    # the app, so a thread started now would die in the fork and leave the copied
    # lock permanently held. The first API request does the setup instead.

    @app.before_request
    def _ensure_db_ready():
        if state["ready"]:
            return None
        if request.path == "/health" or not request.path.startswith("/api"):
            return None
        # never queue a request behind the bootstrap: wait a moment, then say so
        if boot_lock.acquire(timeout=15):
            try:
                if not state["ready"]:
                    try:
                        bootstrap_locked()
                        threading.Thread(target=post_boot, name="post-boot", daemon=True).start()
                    except Exception as exc:
                        state["error"] = str(exc)[:300]
                        app.logger.exception("database bootstrap failed")
            finally:
                boot_lock.release()
        if state["ready"]:
            return None
        return jsonify({"error": "قاعدة البيانات لسه بتجهز، جرّب تاني بعد لحظات."}), 503

    from .admin import bp as admin_bp
    from .api import bp as api_bp
    from .api_v2 import bp as api_v2_bp

    app.register_blueprint(api_bp)
    app.register_blueprint(api_v2_bp)
    app.register_blueprint(admin_bp)

    from . import keepalive

    keepalive.maybe_start(app)

    @app.get("/")
    def index():
        return send_from_directory(app.static_folder, "index.html")

    # The owner dashboard is served only from a secret path read from the
    # environment (ADMIN_PATH). Without that variable the page does not exist
    # at all, and the guessable names (/admin, /admin.html) stay 404, so a
    # stranger cannot even find the login form. The data behind it still needs
    # the admin password: every /api/admin route checks the bearer token.
    admin_path = (os.environ.get("ADMIN_PATH") or app.config.get("ADMIN_PATH") or "").strip()
    if admin_path and not admin_path.startswith("/"):
        admin_path = "/" + admin_path
    app.config["ADMIN_PATH"] = admin_path
    if admin_path:

        def admin_page():
            return send_from_directory(app.static_folder, "admin.html")

        app.add_url_rule(admin_path, "admin_page", admin_page)

    @app.before_request
    def _hide_admin_shell():
        if request.path in ("/admin", "/admin.html"):
            abort(404)
        return None

    @app.get("/health")
    def health():
        return {"status": "ok"}

    return app
