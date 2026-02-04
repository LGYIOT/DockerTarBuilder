import os
import re
import sqlite3
from datetime import datetime
from functools import wraps

from flask import (
    Flask,
    abort,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash


def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-secret-key")
    app.config["DATABASE"] = os.path.join(app.instance_path, "blog.db")

    os.makedirs(app.instance_path, exist_ok=True)

    @app.template_filter("nl2br")
    def nl2br(value):
        return value.replace("\n", "<br>\n")

    def get_db():
        if "db" not in g:
            g.db = sqlite3.connect(app.config["DATABASE"])
            g.db.row_factory = sqlite3.Row
        return g.db

    @app.teardown_appcontext
    def close_db(exception):
        db = g.pop("db", None)
        if db is not None:
            db.close()

    def init_db():
        db = get_db()
        db.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS posts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                slug TEXT UNIQUE NOT NULL,
                excerpt TEXT,
                content TEXT NOT NULL,
                cover_url TEXT,
                published INTEGER DEFAULT 0,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS comments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                post_id INTEGER NOT NULL,
                author TEXT NOT NULL,
                content TEXT NOT NULL,
                approved INTEGER DEFAULT 1,
                created_at TEXT NOT NULL,
                FOREIGN KEY (post_id) REFERENCES posts (id)
            );
            """
        )
        db.commit()

    def ensure_admin_user():
        db = get_db()
        admin_username = os.getenv("ADMIN_USERNAME", "admin")
        admin_password = os.getenv("ADMIN_PASSWORD", "admin123")
        row = db.execute("SELECT id FROM users LIMIT 1").fetchone()
        if row is None:
            db.execute(
                "INSERT INTO users (username, password_hash, created_at) VALUES (?, ?, ?)",
                (
                    admin_username,
                    generate_password_hash(admin_password),
                    datetime.utcnow().isoformat(timespec="seconds"),
                ),
            )
            db.commit()

    def slugify(text):
        text = text.lower().strip()
        text = re.sub(r"[^a-z0-9\u4e00-\u9fa5\s-]", "", text)
        text = re.sub(r"[\s-]+", "-", text).strip("-")
        return text or "post"

    def require_login(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if not session.get("user_id"):
                return redirect(url_for("admin_login"))
            return view(*args, **kwargs)

        return wrapped

    @app.before_request
    def before_request():
        init_db()
        ensure_admin_user()

    @app.route("/")
    def index():
        db = get_db()
        posts = db.execute(
            "SELECT id, title, slug, excerpt, cover_url, created_at FROM posts WHERE published = 1 ORDER BY created_at DESC"
        ).fetchall()
        return render_template("index.html", posts=posts)

    @app.route("/post/<slug>")
    def post_detail(slug):
        db = get_db()
        post = db.execute(
            "SELECT * FROM posts WHERE slug = ? AND published = 1", (slug,)
        ).fetchone()
        if post is None:
            abort(404)
        comments = db.execute(
            "SELECT author, content, created_at FROM comments WHERE post_id = ? AND approved = 1 ORDER BY created_at DESC",
            (post["id"],),
        ).fetchall()
        return render_template("post_detail.html", post=post, comments=comments)

    @app.route("/comment/<int:post_id>", methods=["POST"])
    def add_comment(post_id):
        author = request.form.get("author", "").strip()
        content = request.form.get("content", "").strip()
        if not author or not content:
            flash("请填写昵称和评论内容。", "warning")
            return redirect(request.referrer or url_for("index"))
        db = get_db()
        db.execute(
            "INSERT INTO comments (post_id, author, content, created_at) VALUES (?, ?, ?, ?)",
            (
                post_id,
                author,
                content,
                datetime.utcnow().isoformat(timespec="seconds"),
            ),
        )
        db.commit()
        flash("评论已提交！", "success")
        return redirect(request.referrer or url_for("index"))

    @app.route("/admin/login", methods=["GET", "POST"])
    def admin_login():
        if request.method == "POST":
            username = request.form.get("username", "").strip()
            password = request.form.get("password", "").strip()
            db = get_db()
            user = db.execute(
                "SELECT id, password_hash FROM users WHERE username = ?", (username,)
            ).fetchone()
            if user and check_password_hash(user["password_hash"], password):
                session["user_id"] = user["id"]
                flash("登录成功。", "success")
                return redirect(url_for("admin_dashboard"))
            flash("账号或密码错误。", "error")
        return render_template("admin_login.html")

    @app.route("/admin/logout")
    def admin_logout():
        session.clear()
        flash("已退出登录。", "info")
        return redirect(url_for("index"))

    @app.route("/admin")
    @require_login
    def admin_dashboard():
        db = get_db()
        posts = db.execute(
            "SELECT id, title, slug, published, created_at, updated_at FROM posts ORDER BY created_at DESC"
        ).fetchall()
        return render_template("admin_dashboard.html", posts=posts)

    @app.route("/admin/post/new", methods=["GET", "POST"])
    @require_login
    def admin_new_post():
        if request.method == "POST":
            return save_post()
        return render_template("post_form.html", post=None)

    @app.route("/admin/post/<int:post_id>/edit", methods=["GET", "POST"])
    @require_login
    def admin_edit_post(post_id):
        db = get_db()
        post = db.execute("SELECT * FROM posts WHERE id = ?", (post_id,)).fetchone()
        if post is None:
            abort(404)
        if request.method == "POST":
            return save_post(post)
        return render_template("post_form.html", post=post)

    def save_post(existing_post=None):
        title = request.form.get("title", "").strip()
        excerpt = request.form.get("excerpt", "").strip()
        content = request.form.get("content", "").strip()
        cover_url = request.form.get("cover_url", "").strip()
        published = 1 if request.form.get("published") == "on" else 0
        if not title or not content:
            flash("标题和正文不能为空。", "warning")
            return redirect(request.referrer or url_for("admin_dashboard"))

        slug = slugify(request.form.get("slug", "") or title)
        db = get_db()
        now = datetime.utcnow().isoformat(timespec="seconds")

        if existing_post:
            db.execute(
                """
                UPDATE posts
                SET title = ?, slug = ?, excerpt = ?, content = ?, cover_url = ?, published = ?, updated_at = ?
                WHERE id = ?
                """,
                (
                    title,
                    slug,
                    excerpt,
                    content,
                    cover_url,
                    published,
                    now,
                    existing_post["id"],
                ),
            )
            flash("文章已更新。", "success")
        else:
            db.execute(
                """
                INSERT INTO posts (title, slug, excerpt, content, cover_url, published, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (title, slug, excerpt, content, cover_url, published, now, now),
            )
            flash("文章已创建。", "success")

        db.commit()
        return redirect(url_for("admin_dashboard"))

    @app.route("/admin/post/<int:post_id>/delete", methods=["POST"])
    @require_login
    def admin_delete_post(post_id):
        db = get_db()
        db.execute("DELETE FROM posts WHERE id = ?", (post_id,))
        db.execute("DELETE FROM comments WHERE post_id = ?", (post_id,))
        db.commit()
        flash("文章已删除。", "info")
        return redirect(url_for("admin_dashboard"))

    @app.route("/admin/post/<int:post_id>/toggle", methods=["POST"])
    @require_login
    def admin_toggle_post(post_id):
        db = get_db()
        post = db.execute("SELECT published FROM posts WHERE id = ?", (post_id,)).fetchone()
        if post is None:
            abort(404)
        new_status = 0 if post["published"] else 1
        db.execute(
            "UPDATE posts SET published = ?, updated_at = ? WHERE id = ?",
            (
                new_status,
                datetime.utcnow().isoformat(timespec="seconds"),
                post_id,
            ),
        )
        db.commit()
        flash("文章发布状态已更新。", "success")
        return redirect(url_for("admin_dashboard"))

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=5000, debug=True)
