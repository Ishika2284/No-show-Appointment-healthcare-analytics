from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import sqlite3, pickle, jwt, datetime, io, bcrypt
from functools import wraps
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

app = Flask(__name__)
CORS(app)

SECRET_KEY = "supersecretkey"

# LOAD MODEL
model = pickle.load(open("model.pkl", "rb"))
scaler = pickle.load(open("scaler.pkl", "rb"))

# ---------------- DATABASE ----------------
def get_db():
    return sqlite3.connect("database.db")

def init_db():
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password BLOB
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS appointments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        age INTEGER,
        sms INTEGER,
        days INTEGER,
        prediction INTEGER
    )
    """)

    conn.commit()
    conn.close()

init_db()

# ---------------- JWT ----------------
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth = request.headers.get("Authorization")

        if not auth:
            return jsonify({"error": "Token missing"}), 401

        try:
            token = auth.split(" ")[1]
            jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        except:
            return jsonify({"error": "Invalid or expired token"}), 401

        return f(*args, **kwargs)

    return decorated

# ---------------- SIGNUP ----------------
@app.route("/api/signup", methods=["POST"])
def signup():
    data = request.json
    username = data["username"]
    password = data["password"]

    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt())

    conn = get_db()
    cur = conn.cursor()

    try:
        cur.execute("INSERT INTO users (username,password) VALUES (?,?)",
                    (username, hashed))
        conn.commit()
    except:
        return jsonify({"error": "User already exists"}), 400

    conn.close()
    return jsonify({"message": "Signup successful"})

# ---------------- LOGIN ----------------
@app.route("/api/login", methods=["POST"])
def login():
    data = request.json
    username = data["username"]
    password = data["password"]

    conn = get_db()
    cur = conn.cursor()

    cur.execute("SELECT password FROM users WHERE username=?", (username,))
    user = cur.fetchone()
    conn.close()

    if not user:
        return jsonify({"error": "User not found"}), 401

    if not bcrypt.checkpw(password.encode(), user[0]):
        return jsonify({"error": "Wrong password"}), 401

    token = jwt.encode({
        "user": username,
        "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=2)
    }, SECRET_KEY, algorithm="HS256")

    return jsonify({"token": token})

# ---------------- PREDICT ----------------
@app.route("/api/predict", methods=["POST"])
@token_required
def predict():
    data = request.json

    age = int(data["age"])
    sms = int(data["sms"])
    days = int(data["days"])

    # 🔥 MODEL PREDICTION
    scaled = scaler.transform([[age, sms, days]])
    pred = int(model.predict(scaled)[0])

    # ✅ MATCHED REASON
    if pred == 1:
        if sms == 0:
            reason = "No SMS reminder → patient likely to miss appointment"
        elif days > 7:
            reason = "Long waiting time → higher chance of no-show"
        else:
            reason = "Model detected pattern similar to past no-show cases"
    else:
        if sms == 1:
            reason = "SMS reminder sent → increases attendance probability"
        elif days <= 3:
            reason = "Short waiting time → patient likely to attend"
        else:
            reason = "Model detected pattern similar to past attended cases"

    # SAVE DATA
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO appointments (age,sms,days,prediction) VALUES (?,?,?,?)",
        (age, sms, days, pred)
    )
    conn.commit()
    conn.close()

    return jsonify({
        "prediction": pred,
        "reason": reason
    })

# ---------------- DASHBOARD ----------------
@app.route("/api/dashboard")
@token_required
def dashboard():
    conn = get_db()
    cur = conn.cursor()

    # ALL DATA
    cur.execute("SELECT * FROM appointments")
    data = cur.fetchall()

    # HISTORY (last 10)
    cur.execute("""
        SELECT age,sms,days,prediction 
        FROM appointments 
        ORDER BY id DESC LIMIT 10
    """)
    rows = cur.fetchall()

    conn.close()

    total = len(data)
    no_show = sum(row[4] for row in data)
    attend = total - no_show
    trend = [row[4] for row in data]

    history = [
        {"age": r[0], "sms": r[1], "days": r[2], "prediction": r[3]}
        for r in rows
    ]

    return jsonify({
        "total": total,
        "no_show": no_show,
        "attend": attend,
        "trend": trend,
        "history": history
    })

# ---------------- PDF REPORT ----------------
@app.route("/api/report")
@token_required
def report():
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
        SELECT age,sms,days,prediction 
        FROM appointments 
        ORDER BY id DESC LIMIT 10
    """)
    rows = cur.fetchall()

    conn.close()

    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)

    c.drawString(200, 750, "Healthcare AI Report")

    y = 700
    for r in rows:
        line = f"Age:{r[0]} SMS:{r[1]} Days:{r[2]} → {'No-show' if r[3] else 'Attend'}"
        c.drawString(50, y, line)
        y -= 20

    c.save()
    buffer.seek(0)

    return send_file(buffer, as_attachment=True, download_name="report.pdf")

# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)