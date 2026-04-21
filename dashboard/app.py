"""Flask analytics dashboard for driver fatigue data."""
from flask import Flask, render_template, jsonify
import sqlite3
import os

app = Flask(__name__)
DB_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "fatigue.db")


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@app.route("/")
def index():
    return render_template("dashboard.html")


@app.route("/api/fatigue-timeline")
def fatigue_timeline():
    db = get_db()
    rows = db.execute(
        "SELECT timestamp, fatigue_score, perclos, ear, mar FROM fatigue_log ORDER BY timestamp DESC LIMIT 500"
    ).fetchall()
    db.close()
    return jsonify([dict(r) for r in reversed(rows)])


@app.route("/api/alerts")
def alerts():
    db = get_db()
    rows = db.execute(
        "SELECT timestamp, level, message, fatigue_score, risk_level FROM alert_log ORDER BY timestamp DESC LIMIT 100"
    ).fetchall()
    db.close()
    return jsonify([dict(r) for r in rows])


@app.route("/api/session-stats")
def session_stats():
    db = get_db()
    stats = db.execute("""
        SELECT
            COUNT(*) as total_records,
            AVG(fatigue_score) as avg_fatigue,
            MAX(fatigue_score) as max_fatigue,
            SUM(alert_triggered) as total_alerts,
            AVG(perclos) as avg_perclos,
            MAX(yawn_count) as total_yawns,
            SUM(CASE WHEN is_distracted = 1 THEN 1 ELSE 0 END) as distraction_events
        FROM fatigue_log
    """).fetchone()
    db.close()
    return jsonify(dict(stats) if stats else {})


@app.route("/api/daily-trends")
def daily_trends():
    db = get_db()
    rows = db.execute("""
        SELECT
            DATE(timestamp) as date,
            AVG(fatigue_score) as avg_fatigue,
            COUNT(CASE WHEN alert_triggered = 1 THEN 1 END) as alerts,
            AVG(perclos) as avg_perclos
        FROM fatigue_log
        GROUP BY DATE(timestamp)
        ORDER BY date DESC
        LIMIT 30
    """).fetchall()
    db.close()
    return jsonify([dict(r) for r in reversed(rows)])


if __name__ == "__main__":
    app.run(debug=True, port=5000)
