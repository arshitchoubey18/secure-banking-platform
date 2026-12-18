import os
import time
import psycopg2
from flask import Flask, request, redirect
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST


app = Flask(__name__)
REQUEST_COUNT = Counter("banking_requests_total", "Total banking app requests", ["endpoint"])

@app.before_request
def count_request():
    REQUEST_COUNT.labels(endpoint=request.path).inc()

def get_db():
    for i in range(10):
        try:
            return psycopg2.connect(
                host=os.environ.get("DB_HOST", "db"),
                database=os.environ.get("DB_NAME", "bankdb"),
                user=os.environ.get("DB_USER", "bankuser"),
                password=os.environ.get("DB_PASSWORD", "bankpass")
            )
        except Exception as e:
            print("Waiting for database...", e)
            time.sleep(2)
    raise Exception("Database not available")

def init_db():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS users (username VARCHAR(50) PRIMARY KEY, password VARCHAR(50), balance INT)")
    cur.execute("CREATE TABLE IF NOT EXISTS transactions (id SERIAL PRIMARY KEY, details TEXT)")
    cur.execute("INSERT INTO users VALUES ('arshit', '1234', 50000) ON CONFLICT (username) DO NOTHING")
    cur.execute("INSERT INTO users VALUES ('rahul', '1234', 20000) ON CONFLICT (username) DO NOTHING")
    conn.commit()
    cur.close()
    conn.close()

STYLE = """
<style>
* { margin:0; padding:0; box-sizing:border-box; font-family: Arial, sans-serif; }
body { background: linear-gradient(135deg, #0f2a5c, #1565c0); min-height:100vh; display:flex; align-items:center; justify-content:center; padding:20px; }
.card { background:white; width:100%; max-width:430px; border-radius:16px; padding:36px; box-shadow:0 20px 50px rgba(0,0,0,0.3); }
.logo { font-size:34px; text-align:center; }
h1 { text-align:center; color:#0f2a5c; margin:10px 0 6px; font-size:26px; }
.sub { text-align:center; color:#666; margin-bottom:26px; font-size:14px; }
label { display:block; font-size:14px; font-weight:bold; color:#333; margin:16px 0 6px; }
input { width:100%; padding:13px; border:1px solid #ccc; border-radius:9px; font-size:15px; }
input:focus { outline:none; border-color:#1565c0; }
button { width:100%; padding:14px; margin-top:22px; background:#1565c0; color:white; border:none; border-radius:9px; font-size:16px; font-weight:bold; cursor:pointer; }
button:hover { background:#0f2a5c; }
.demo { text-align:center; margin-top:18px; background:#eef4ff; color:#0f2a5c; padding:10px; border-radius:8px; font-size:14px; }
.balance { background:linear-gradient(135deg,#0f2a5c,#1e88e5); color:white; border-radius:14px; padding:24px; margin:20px 0; }
.balance p { opacity:0.85; font-size:14px; }
.balance h2 { font-size:34px; margin-top:6px; }
.section { margin-top:26px; color:#0f2a5c; font-size:18px; }
.tx { background:#f5f7fa; border-left:4px solid #1565c0; padding:12px; border-radius:8px; margin-top:10px; font-size:14px; color:#333; }
.welcome { text-align:left; }
</style>
"""

@app.route("/")
def home():
    return STYLE + """
    <div class="card">
        <div class="logo">🏦</div>
        <h1>Secure Digital Bank</h1>
        <p class="sub">Safe. Fast. Reliable Banking</p>
        <form action="/login" method="post">
            <label>Username</label>
            <input name="username" placeholder="Enter username" required>
            <label>Password</label>
            <input name="password" type="password" placeholder="Enter password" required>
            <button>Login Securely</button>
        </form>
        <div class="demo">Demo Login: <b>arshit / 1234</b></div>
    </div>
    """

@app.route("/login", methods=["POST"])
def login():
    username = request.form["username"]
    password = request.form["password"]
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE username=%s AND password=%s", (username, password))
    user = cur.fetchone()
    cur.close()
    conn.close()
    if user:
        return redirect(f"/dashboard/{username}")
    return STYLE + '<div class="card"><h1>Login Failed</h1><p class="sub">Wrong username or password</p><a href="/"><button>Try Again</button></a></div>'

@app.route("/dashboard/<username>")
def dashboard(username):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT balance FROM users WHERE username=%s", (username,))
    balance = cur.fetchone()[0]
    cur.execute("SELECT details FROM transactions ORDER BY id DESC")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    if rows:
        history = "".join([f'<div class="tx">✅ {r[0]}</div>' for r in rows])
    else:
        history = '<div class="tx">No transactions yet</div>'
    return STYLE + f"""
    <div class="card">
        <h1 class="welcome">Welcome, {username} 👋</h1>
        <div class="balance">
            <p>Available Balance</p>
            <h2>₹ {balance:,}</h2>
            <p style="margin-top:10px;">Account: XXXX XXXX 2640</p>
        </div>
        <h3 class="section">💸 Transfer Money</h3>
        <form action="/transfer/{username}" method="post">
            <label>To User</label>
            <input name="to_user" placeholder="Example: rahul" required>
            <label>Amount (₹)</label>
            <input name="amount" type="number" placeholder="Example: 1000" required>
            <button>Transfer Now</button>
        </form>
        <h3 class="section">🧾 Transaction History</h3>
        {history}
        <a href="/"><button style="background:#eceff1;color:#0f2a5c;">Logout</button></a>
    </div>
    """

@app.route("/transfer/<username>", methods=["POST"])
def transfer(username):
    to_user = request.form["to_user"]
    amount = int(request.form["amount"])
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT balance FROM users WHERE username=%s", (username,))
    balance = cur.fetchone()[0]
    cur.execute("SELECT balance FROM users WHERE username=%s", (to_user,))
    receiver = cur.fetchone()
    if not receiver:
        return "User not found"
    if balance < amount:
        return "Insufficient balance"
    cur.execute("UPDATE users SET balance = balance - %s WHERE username=%s", (amount, username))
    cur.execute("UPDATE users SET balance = balance + %s WHERE username=%s", (amount, to_user))
    cur.execute("INSERT INTO transactions (details) VALUES (%s)", (f"{username} sent Rs.{amount} to {to_user}",))
    conn.commit()
    cur.close()
    conn.close()
    return redirect(f"/dashboard/{username}")

@app.route("/health")
def health():
    return "OK"

@app.route("/metrics")
def metrics():
    return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)