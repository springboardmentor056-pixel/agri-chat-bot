from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify, send_file
from io import StringIO
import csv
from database import init_db, db, User, ChatHistory
from chatbot_model import get_response
from translator_util import translate_text
import os

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "dev_secret_key")
init_db(app)

# ========== USER ROUTES ==========

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if username == "admin":  # redirect to admin login
            return redirect(url_for("admin_login"))

        user = User.get_by_username(username)
        if user and user.check_password(password):
            session["user_id"] = user.id
            session["username"] = user.username
            return redirect(url_for("chat"))
        flash("Invalid credentials")
    return render_template("index.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        if User.get_by_username(username):
            flash("Username already exists")
        else:
            User.create(username, password)
            flash("Registered successfully! Please login.")
            return redirect(url_for("index"))
    return render_template("register.html")

@app.route("/chat", methods=["GET", "POST"])
def chat():
    if "user_id" not in session:
        return redirect(url_for("index"))

    if request.method == "POST":
        user_input = request.form["message"]
        lang = request.form.get("lang", "en")

        bot_response = get_response(user_input)
        translated_response = translate_text(bot_response, lang)

        ChatHistory.create(session["user_id"], user_input, translated_response)
        return jsonify({"response": translated_response})

    return render_template("chat.html", username=session["username"])

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))

# ========== ADMIN ROUTES ==========

@app.route("/admin", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if username == "admin" and password == "admin123":
            session["admin"] = True
            return redirect(url_for("admin_dashboard"))
        flash("Invalid Admin Credentials")
    return render_template("admin_login.html")

@app.route("/admin/dashboard")
def admin_dashboard():
    if not session.get("admin"):
        return redirect(url_for("admin_login"))

    chats = ChatHistory.query.order_by(ChatHistory.timestamp.desc()).all()
    return render_template("admin_dashboard.html", chats=chats)

@app.route("/admin/download")
def admin_download():
    if not session.get("admin"):
        return redirect(url_for("admin_login"))

    chats = ChatHistory.query.all()
    si = StringIO()
    cw = csv.writer(si)
    cw.writerow(["User ID", "Message", "Response", "Timestamp"])
    for chat in chats:
        cw.writerow([chat.user_id,chat.message, chat.response, chat.timestamp])
    return send_file(
        StringIO(si.getvalue()),
        mimetype="text/csv",
        as_attachment=True,
        download_name="chat_history.csv"
    )

@app.route("/admin/clear_history", methods=["POST"])
def clear_user_history():
    if not session.get("admin"):
        return redirect(url_for("admin_login"))

    ChatHistory.query.delete()
    db.session.commit()
    flash("Chat history cleared successfully!")
    return redirect(url_for("admin_dashboard"))

# ========== RUN APP ==========

if __name__ == "__main__":
    app.run(debug=True)
