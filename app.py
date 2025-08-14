from flask import Flask, render_template, request, redirect, url_for
import sqlite3
from datetime import datetime

app = Flask(__name__)

# Initialize database
def init_db():
    conn = sqlite3.connect('chicken_farm.db')
    c = conn.cursor()
    # Batches table
    c.execute('''CREATE TABLE IF NOT EXISTS batches
                 (id INTEGER PRIMARY KEY, start_date DATE, end_date DATE, num_chicks INTEGER)''')
    # Daily logs for health monitoring (temp/humidity optional)
    c.execute('''CREATE TABLE IF NOT EXISTS daily_logs
                 (id INTEGER PRIMARY KEY, batch_id INTEGER, date DATE, avg_weight REAL, feed_consumed REAL, 
                  water_consumed REAL, mortality INTEGER, symptoms TEXT, temp REAL, humidity REAL)''')
    # Costs table
    c.execute('''CREATE TABLE IF NOT EXISTS costs
                 (id INTEGER PRIMARY KEY, batch_id INTEGER, category TEXT, amount REAL, date DATE)''')
    # Chick arrival inspections
    c.execute('''CREATE TABLE IF NOT EXISTS chick_arrivals
                 (id INTEGER PRIMARY KEY, batch_id INTEGER, healthy_chicks INTEGER, issues TEXT)''')
    # Feed management
    c.execute('''CREATE TABLE IF NOT EXISTS feed_mgmt
                 (id INTEGER PRIMARY KEY, batch_id INTEGER, quality_check TEXT, usage_rate REAL, date DATE)''')
    # Treatments table for vaccinations, deworming, stress packs
    c.execute('''CREATE TABLE IF NOT EXISTS treatments
                 (id INTEGER PRIMARY KEY, batch_id INTEGER, date DATE, type TEXT, description TEXT, cost REAL)''')
    # New: Batch settings for market price
    c.execute('''CREATE TABLE IF NOT EXISTS batch_settings
                 (id INTEGER PRIMARY KEY, batch_id INTEGER, market_price_zmw REAL)''')
    conn.commit()
    conn.close()

init_db()

@app.route('/')
def index():
    return render_template('index.html')

# Batch Management
@app.route('/batches', methods=['GET', 'POST'])
def batches():
    if request.method == 'POST':
        start_date = request.form['start_date']
        num_chicks = request.form['num_chicks']
        conn = sqlite3.connect('chicken_farm.db')
        c = conn.cursor()
        c.execute("INSERT INTO batches (start_date, num_chicks) VALUES (?, ?)", (start_date, num_chicks))
        conn.commit()
        conn.close()
        return redirect(url_for('batches'))
    conn = sqlite3.connect('chicken_farm.db')
    c = conn.cursor()
    c.execute("SELECT * FROM batches")
    batches_list = c.fetchall()
    conn.close()
    return render_template('batches.html', batches=batches_list)

# Daily/Weekly Logs (Health Monitoring) - temp/humidity optional
@app.route('/daily_log/<int:batch_id>', methods=['GET', 'POST'])
def daily_log(batch_id):
    if request.method == 'POST':
        date = request.form['date']
        avg_weight = request.form['avg_weight'] or None
        feed_consumed = request.form['feed_consumed'] or None
        water_consumed = request.form['water_consumed'] or None
        mortality = request.form['mortality'] or 0
        symptoms = request.form['symptoms']
        temp = request.form.get('temp')  # Optional manual entry
        humidity = request.form.get('humidity')  # Optional manual entry
        conn = sqlite3.connect('chicken_farm.db')
        c = conn.cursor()
        c.execute('''INSERT INTO daily_logs (batch_id, date, avg_weight, feed_consumed, water_consumed, 
                     mortality, symptoms, temp, humidity) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                  (batch_id, date, avg_weight, feed_consumed, water_consumed, mortality, symptoms, temp, humidity))
        conn.commit()
        conn.close()
        return redirect(url_for('daily_log', batch_id=batch_id))
    conn = sqlite3.connect('chicken_farm.db')
    c = conn.cursor()
    c.execute("SELECT * FROM daily_logs WHERE batch_id = ? ORDER BY date", (batch_id,))
    logs = c.fetchall()
    conn.close()
    return render_template('daily_log.html', logs=logs, batch_id=batch_id)

# Chick Arrival Inspection Log
@app.route('/chick_arrival/<int:batch_id>', methods=['GET', 'POST'])
def chick_arrival(batch_id):
    if request.method == 'POST':
        healthy_chicks = request.form['healthy_chicks']
        issues = request.form['issues']
        conn = sqlite3.connect('chicken_farm.db')
        c = conn.cursor()
        c.execute("INSERT INTO chick_arrivals (batch_id, healthy_chicks, issues) VALUES (?, ?, ?)",
                  (batch_id, healthy_chicks, issues))
        conn.commit()
        conn.close()
        return redirect(url_for('chick_arrival', batch_id=batch_id))
    conn = sqlite3.connect('chicken_farm.db')
    c = conn.cursor()
    c.execute("SELECT * FROM chick_arrivals WHERE batch_id = ?", (batch_id,))
    arrival = c.fetchone()
    conn.close()
    return render_template('chick_arrival.html', arrival=arrival, batch_id=batch_id)

# Cost Tracking
@app.route('/costs/<int:batch_id>', methods=['GET', 'POST'])
def costs(batch_id):
    if request.method == 'POST':
        category = request.form['category']
        amount = request.form['amount']
        date = request.form['date']
        conn = sqlite3.connect('chicken_farm.db')
        c = conn.cursor()
        c.execute("INSERT INTO costs (batch_id, category, amount, date) VALUES (?, ?, ?, ?)",
                  (batch_id, category, amount, date))
        conn.commit()
        conn.close()
        return redirect(url_for('costs', batch_id=batch_id))
    conn = sqlite3.connect('chicken_farm.db')
    c = conn.cursor()
    c.execute("SELECT * FROM costs WHERE batch_id = ? ORDER BY date", (batch_id,))
    costs_list = c.fetchall()
    conn.close()
    return render_template('costs.html', costs=costs_list, batch_id=batch_id)

# Feed Management Tracker
@app.route('/feed_mgmt/<int:batch_id>', methods=['GET', 'POST'])
def feed_mgmt(batch_id):
    if request.method == 'POST':
        quality_check = request.form['quality_check']
        usage_rate = request.form['usage_rate']
        date = request.form['date']
        conn = sqlite3.connect('chicken_farm.db')
        c = conn.cursor()
        c.execute("INSERT INTO feed_mgmt (batch_id, quality_check, usage_rate, date) VALUES (?, ?, ?, ?)",
                  (batch_id, quality_check, usage_rate, date))
        conn.commit()
        conn.close()
        return redirect(url_for('feed_mgmt', batch_id=batch_id))
    conn = sqlite3.connect('chicken_farm.db')
    c = conn.cursor()
    c.execute("SELECT * FROM feed_mgmt WHERE batch_id = ? ORDER BY date", (batch_id,))
    feeds = c.fetchall()
    conn.close()
    return render_template('feed_mgmt.html', feeds=feeds, batch_id=batch_id)

# Treatments Tracker (vaccinations, deworming, stress packs)
@app.route('/treatments/<int:batch_id>', methods=['GET', 'POST'])
def treatments(batch_id):
    if request.method == 'POST':
        date = request.form['date']
        treatment_type = request.form['type']
        description = request.form['description']
        cost = request.form['cost'] or 0
        conn = sqlite3.connect('chicken_farm.db')
        c = conn.cursor()
        c.execute("INSERT INTO treatments (batch_id, date, type, description, cost) VALUES (?, ?, ?, ?, ?)",
                  (batch_id, date, treatment_type, description, cost))
        conn.commit()
        conn.close()
        return redirect(url_for('treatments', batch_id=batch_id))
    conn = sqlite3.connect('chicken_farm.db')
    c = conn.cursor()
    c.execute("SELECT * FROM treatments WHERE batch_id = ? ORDER BY date", (batch_id,))
    treatments_list = c.fetchall()
    conn.close()
    return render_template('treatments.html', treatments=treatments_list, batch_id=batch_id)

# New: Market Price Setting
@app.route('/market_price/<int:batch_id>', methods=['GET', 'POST'])
def market_price(batch_id):
    if request.method == 'POST':
        market_price_zmw = request.form['market_price_zmw']
        conn = sqlite3.connect('chicken_farm.db')
        c = conn.cursor()
        # Check if a setting exists for this batch
        c.execute("SELECT id FROM batch_settings WHERE batch_id = ?", (batch_id,))
        existing = c.fetchone()
        if existing:
            c.execute("UPDATE batch_settings SET market_price_zmw = ? WHERE batch_id = ?",
                      (market_price_zmw, batch_id))
        else:
            c.execute("INSERT INTO batch_settings (batch_id, market_price_zmw) VALUES (?, ?)",
                      (batch_id, market_price_zmw))
        conn.commit()
        conn.close()
        return redirect(url_for('market_price', batch_id=batch_id))
    conn = sqlite3.connect('chicken_farm.db')
    c = conn.cursor()
    c.execute("SELECT market_price_zmw FROM batch_settings WHERE batch_id = ?", (batch_id,))
    result = c.fetchone()
    current_price = result[0] if result else 115.0  # Default to 115.0 if not set
    conn.close()
    return render_template('market_price.html', batch_id=batch_id, current_price=current_price)

# Welfare/Disease & Profitability Dashboard
@app.route('/dashboard/<int:batch_id>')
def dashboard(batch_id):
    conn = sqlite3.connect('chicken_farm.db')
    c = conn.cursor()
    
    # Fetch data
    c.execute("SELECT * FROM daily_logs WHERE batch_id = ? ORDER BY date", (batch_id,))
    logs = c.fetchall()
    c.execute("SELECT SUM(amount) FROM costs WHERE batch_id = ?", (batch_id,))
    total_costs = c.fetchone()[0] or 0
    c.execute("SELECT SUM(cost) FROM treatments WHERE batch_id = ?", (batch_id,))
    total_treatment_costs = c.fetchone()[0] or 0
    total_costs += total_treatment_costs
    c.execute("SELECT num_chicks FROM batches WHERE id = ?", (batch_id,))
    num_chicks = c.fetchone()[0] or 0
    c.execute("SELECT healthy_chicks FROM chick_arrivals WHERE batch_id = ?", (batch_id,))
    healthy_chicks = c.fetchone()[0] if c.rowcount > 0 else num_chicks
    c.execute("SELECT * FROM treatments WHERE batch_id = ? ORDER BY date", (batch_id,))
    treatments_list = c.fetchall()
    # Fetch market price
    c.execute("SELECT market_price_zmw FROM batch_settings WHERE batch_id = ?", (batch_id,))
    result = c.fetchone()
    market_price_zmw = result[0] if result else 115.0  # Default to 115.0 if not set
    
    # Process logs to handle temp and humidity as floats
    processed_logs = []
    for log in logs:
        # Convert temp and humidity to float or None
        temp = float(log[8]) if log[8] and log[8] != 'None' else None
        humidity = float(log[9]) if log[9] and log[9] != 'None' else None
        processed_logs.append((log[0], log[1], log[2], float(log[3] or 0), float(log[4] or 0), 
                              float(log[5] or 0), int(log[6] or 0), log[7], temp, humidity))
    
    # Calculate daily FCR, WCR, and cumulatives
    daily_fcrs = []
    daily_wcrs = []
    cumulative_feed = 0
    cumulative_water = 0
    cumulative_weight_gain = 0
    cumulative_mortality = 0
    prev_avg_weight = 0  # Assume starting weight is 0 or set initial
    current_birds = healthy_chicks
    
    for i, log in enumerate(processed_logs):
        date = log[2]
        avg_weight = float(log[3] or 0)
        feed_consumed = float(log[4] or 0)
        water_consumed = float(log[5] or 0)
        mortality = int(log[6] or 0)
        
        # Update for this day
        weight_gain_per_bird = avg_weight - prev_avg_weight
        daily_weight_gain = weight_gain_per_bird * current_birds  # Weight gain based on birds at start of day
        daily_fcr = feed_consumed / daily_weight_gain if daily_weight_gain > 0 else 0
        daily_wcr = water_consumed / daily_weight_gain if daily_weight_gain > 0 else 0
        
        daily_fcrs.append((date, daily_fcr))
        daily_wcrs.append((date, daily_wcr))
        
        # Update cumulatives
        cumulative_feed += feed_consumed
        cumulative_water += water_consumed
        cumulative_weight_gain += daily_weight_gain
        cumulative_fcr = cumulative_feed / cumulative_weight_gain if cumulative_weight_gain > 0 else 0
        cumulative_wcr = cumulative_water / cumulative_weight_gain if cumulative_weight_gain > 0 else 0
        
        # Update for next day
        cumulative_mortality += mortality
        current_birds = healthy_chicks - cumulative_mortality
        prev_avg_weight = avg_weight
    
    # Revenue/Profit Projection in ZMW
    projected_final_weight = cumulative_weight_gain  # Total gain in kg
    revenue_zmw = projected_final_weight * market_price_zmw
    profit_zmw = revenue_zmw - total_costs
    roi = (profit_zmw / total_costs * 100) if total_costs else 0
    
    # Alerts (simple examples)
    alerts = []
    if processed_logs and int(processed_logs[-1][6] or 0) > 5:  # Mortality >5
        alerts.append("High mortality alert! Check symptoms.")
    if daily_fcrs and daily_fcrs[-1][1] > 1.8:
        alerts.append("Poor daily FCR - Optimize feed.")
    if daily_wcrs and daily_wcrs[-1][1] > 4.0:  # Example threshold for WCR
        alerts.append("High daily WCR - Check water system or health.")
    
    conn.close()
    return render_template('dashboard.html', logs=processed_logs, daily_fcrs=daily_fcrs, cumulative_fcr=cumulative_fcr, 
                           daily_wcrs=daily_wcrs, cumulative_wcr=cumulative_wcr, total_costs=total_costs, 
                           revenue=revenue_zmw, profit=profit_zmw, roi=roi, alerts=alerts, batch_id=batch_id, 
                           treatments=treatments_list)

if __name__ == '__main__':
    app.run(debug=True)