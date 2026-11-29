import sqlite3
import subprocess
from flask import Flask, request

app = Flask(__name__)


@app.route("/")
def home():
    return "DevSecOps Pipeline Lab"


# Planted flaw: SQL injection
@app.route("/user")
def user():
    name = request.args.get("name", "")
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE users (name TEXT, role TEXT)")
    db.execute("INSERT INTO users VALUES ('alice', 'admin')")
    query = "SELECT * FROM users WHERE name = '" + name + "'"
    return str(db.execute(query).fetchall())


# Planted flaw: command injection
@app.route("/ping")
def ping():
    host = request.args.get("host", "127.0.0.1")
    return subprocess.check_output("ping -c 1 " + host, shell=True)


if __name__ == "__main__":
    # Planted flaw: debug mode on
    app.run(host="0.0.0.0", port=5000, debug=True)
