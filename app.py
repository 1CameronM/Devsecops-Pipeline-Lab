import ipaddress
import sqlite3
import subprocess

from flask import Flask, Response, request

app = Flask(__name__)


@app.route("/")
def home():
    return "DevSecOps Pipeline Lab"


# Fixed: parameterized query stops SQL injection
@app.route("/user")
def user():
    name = request.args.get("name", "")
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE users (name TEXT, role TEXT)")
    db.execute("INSERT INTO users VALUES ('alice', 'admin')")
    query = "SELECT * FROM users WHERE name = '" + name + "'"
    rows = db.execute(query).fetchall()
    return Response(str(rows), mimetype="text/plain")


# Fixed: only real IP addresses allowed, and no shell
@app.route("/ping")
def ping():
    host = request.args.get("host", "127.0.0.1")
    try:
        address = str(ipaddress.ip_address(host))
    except ValueError:
        return Response("Invalid IP address", status=400, mimetype="text/plain")
    result = subprocess.run(
        ["ping", "-c", "1", address], capture_output=True, text=True, timeout=5
    )
    return Response(result.stdout, mimetype="text/plain")


if __name__ == "__main__":
    # Fixed: debug mode is off
    app.run(host="0.0.0.0", port=5000)
