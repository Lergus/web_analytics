from flask import Flask, render_template, request, jsonify
import sqlite3
from datetime import datetime
from user_agents import parse
import os

app = Flask(__name__)

DATABASE = 'analytics.db'


def init_db():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS visits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ip_address TEXT,
            browser TEXT,
            operating_system TEXT,
            device TEXT,
            page TEXT,
            timestamp TEXT
        )
    ''')

    conn.commit()
    conn.close()


@app.route('/')
def home():
    return render_template('index.html')


@app.route('/dashboard')
def dashboard():

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute('SELECT COUNT(*) FROM visits')
    total_visits = cursor.fetchone()[0]

    cursor.execute('SELECT COUNT(DISTINCT ip_address) FROM visits')
    unique_visitors = cursor.fetchone()[0]

    cursor.execute('''
        SELECT browser, COUNT(*)
        FROM visits
        GROUP BY browser
    ''')
    browsers = cursor.fetchall()

    cursor.execute('''
        SELECT device, COUNT(*)
        FROM visits
        GROUP BY device
    ''')
    devices = cursor.fetchall()

    conn.close()

    return render_template(
        'dashboard.html',
        total_visits=total_visits,
        unique_visitors=unique_visitors,
        browsers=browsers,
        devices=devices
    )


@app.route('/track', methods=['POST'])
def track_visit():
    data = request.json

    user_agent = parse(request.headers.get('User-Agent'))

    ip_address = request.remote_addr
    browser = user_agent.browser.family
    operating_system = user_agent.os.family

    if user_agent.is_mobile:
        device = 'Mobile'
    elif user_agent.is_tablet:
        device = 'Tablet'
    else:
        device = 'Desktop'

    page = data.get('page')
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute('''
        INSERT INTO visits (
            ip_address, browser, operating_system, device, page, timestamp
        ) VALUES (?, ?, ?, ?, ?, ?)
    ''', (ip_address, browser, operating_system, device, page, timestamp))

    conn.commit()
    conn.close()

    return jsonify({"message": "Visit tracked"})

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))