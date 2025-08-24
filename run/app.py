from flask import Flask, render_template, redirect, url_for, session
from api.auth import auth_bp
from api.transactions import transaction_bp
from config import get_db_connection

app = Flask(__name__)
app.secret_key = "your_secret_key"

# Register Blueprints
app.register_blueprint(auth_bp)
app.register_blueprint(transaction_bp)

@app.route("/")
def home():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    # Fetch username and balance for welcome dashboard
    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT username, balance FROM users WHERE id=%s", (session["user_id"],))
    user = cur.fetchone()
    conn.close()

    # keep username in session for quick access
    session["username"] = user["username"]
    return render_template("home.html", username=user["username"], balance=user["balance"])

if __name__ == "__main__":
    app.run(debug=True)
