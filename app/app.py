import os
import time
import psycopg2
from flask import Flask, request, redirect

app = Flask(__name__)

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
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            username VARCHAR(50) PRIMARY KEY,
            password VARCHAR(50),
            balance INT
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id SERIAL PRIMARY KEY,
            details TEXT
        )
    """)
    cur.execute("INSERT INTO users VALUES ('arshit', '1234', 50000) ON CONFLICT (username) DO NOTHING")
    cur.execute("INSERT INTO users VALUES ('rahul', '1234', 20000) ON CONFLICT (username) DO NOTHING")
    conn.commit()
    cur.close()
    conn.close()

@app.route("/")
def home():
    return """
    <h1>Secure Digital Bank</h1>
    <form action="/login" method="post">
        Username: <input name="username"><br><br>
        Password: <input name="password" type="password"><br><br>
        <button>Login</button>
    </form>
    <p>Demo Login: arshit / 1234</p>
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
    return "Wrong username or password"

@app.route("/dashboard/<username>")
def dashboard(username):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT balance FROM users WHERE username=%s", (username,))
    balance = cur.fetchone()[0]
    cur.execute("SELECT details FROM transactions ORDER BY id")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    history = "<br>".join([r[0] for r in rows]) if rows else "No transactions yet"
    return f"""
    <h1>Welcome {username}</h1>
    <h2>Balance: Rs. {balance}</h2>
    <h3>Transfer Money</h3>
    <form action="/transfer/{username}" method="post">
        To User: <input name="to_user"><br><br>
        Amount: <input name="amount"><br><br>
        <button>Transfer</button>
    </form>
    <h3>Transaction History</h3>
    <p>{history}</p>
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

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)