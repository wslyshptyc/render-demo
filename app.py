import os
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, abort, flash
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.secret_key = "dev-secret"  # ok for class demo

# --- DB setup: store SQLite in ./instance/blog.db (like teacher demo) ---
os.makedirs(app.instance_path, exist_ok=True)
app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{os.path.join(app.instance_path, 'blog.db')}"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

# --- Model ---
class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), nullable=False)
    author = db.Column(db.String(80), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

with app.app_context():
    db.create_all()

# --- Routes ---

# Home: list posts (newest first)
@app.route("/")
def index():
    posts = Post.query.order_by(Post.created_at.desc()).all()
    return render_template("index.html", posts=posts)

# Create new post (GET form + POST submit)
@app.route("/new", methods=["GET", "POST"])
def new_post():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        author = request.form.get("author", "").strip()
        content = request.form.get("content", "").strip()
        if not title or not author or not content:
            flash("請填寫所有欄位 (title, author, content)", "error")
            return render_template("new_post.html", title=title, author=author, content=content)

        p = Post(title=title, author=author, content=content)
        db.session.add(p)
        db.session.commit()
        flash("文章已新增", "success")
        return redirect(url_for("index"))
    return render_template("new_post.html")

# Read single post (keep endpoint name 'show_post' to match your templates)
@app.route("/post/<int:post_id>")
def show_post(post_id):
    post = Post.query.get_or_404(post_id)
    return render_template("post.html", post=post, post_id=post.id)

# Edit (GET shows edit page, POST saves; matches your edit_post.html/action)
@app.route("/post/<int:post_id>/edit", methods=["GET", "POST"])
def edit_post(post_id):
    post = Post.query.get_or_404(post_id)
    if request.method == "POST":
        post.title = request.form.get("title", "").strip()
        post.author = request.form.get("author", "").strip()
        post.content = request.form.get("content", "").strip()
        db.session.commit()
        flash("文章已更新", "success")
        return redirect(url_for("show_post", post_id=post.id))
    return render_template("edit_post.html", post=post)

# Delete
@app.route("/post/<int:post_id>/delete", methods=["POST"])
def delete_post(post_id):
    post = Post.query.get_or_404(post_id)
    db.session.delete(post)
    db.session.commit()
    flash("文章已刪除", "success")
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=True)
