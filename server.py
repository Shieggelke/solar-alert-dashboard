from flask import Flask, request, jsonify, render_template
import sqlite3
import os

app = Flask(__name__)
with app.app_context():
    init_db()
def init_db():
    conn = sqlite3.connect('solar.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS reports (
        id        INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        energy_wh REAL,
        samples   INTEGER
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS alerts (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp       DATETIME DEFAULT CURRENT_TIMESTAMP,
        inactive_samples INTEGER
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS tests (
        id        INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        message   TEXT
    )''')
    conn.commit()
    conn.close()
with app.app_context():
    init_db()
@app.route('/')
def index():
    conn = sqlite3.connect('solar.db')
    c = conn.cursor()
    c.execute('SELECT * FROM reports ORDER BY timestamp DESC LIMIT 10')
    reports = c.fetchall()
    c.execute('SELECT * FROM alerts ORDER BY timestamp DESC LIMIT 10')
    alerts = c.fetchall()
    c.execute('SELECT * FROM tests ORDER BY timestamp DESC LIMIT 10')
    tests = c.fetchall()
    conn.close()
    return render_template('index.html', reports=reports, alerts=alerts, tests=tests)

@app.route('/report', methods=['POST'])
def receive_report():
    data = request.get_json()
    if not data or 'energy_wh' not in data or 'samples' not in data:
        return jsonify({'error': 'invalid data'}), 400
    conn = sqlite3.connect('solar.db')
    c = conn.cursor()
    c.execute('INSERT INTO reports (energy_wh, samples) VALUES (?, ?)',
              (data['energy_wh'], data['samples']))
    conn.commit()
    conn.close()
    return jsonify({'status': 'ok'}), 200

@app.route('/alert', methods=['POST'])
def receive_alert():
    data = request.get_json()
    if not data or 'inactive_samples' not in data:
        return jsonify({'error': 'invalid data'}), 400
    conn = sqlite3.connect('solar.db')
    c = conn.cursor()
    c.execute('INSERT INTO alerts (inactive_samples) VALUES (?)',
              (data['inactive_samples'],))
    conn.commit()
    conn.close()
    return jsonify({'status': 'ok'}), 200

@app.route('/test', methods=['POST'])
def receive_test():
    data = request.get_json()
    if not data or 'test' not in data:
        return jsonify({'error': 'invalid data'}), 400
    conn = sqlite3.connect('solar.db')
    c = conn.cursor()
    c.execute('INSERT INTO tests (message) VALUES (?)',
              (data['test'],))
    conn.commit()
    conn.close()
    return jsonify({'status': 'ok'}), 200

if __name__ == '__main__':
    init_db()
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=8080)