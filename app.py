from flask import Flask, render_template, request, redirect, flash, url_for, session
from flask_mysqldb import MySQL
from werkzeug.security import generate_password_hash, check_password_hash
import MySQLdb.cursors
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)

app = Flask(__name__)
app.secret_key = 'your_secret_key'   # 🔒 move to env variable in production

# ===================== MySQL CONFIG =====================
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'Chitra@143'
app.config['MYSQL_DB'] = 'cruise_management'

mysql = MySQL(app)

# ===================== ROUTES ===========================

@app.route('/')
def home():
    return render_template('home.html')


# -------- Passenger Login ----------
@app.route('/passenger_login', methods=['GET', 'POST'])
def passenger_login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cur.execute("SELECT * FROM register WHERE email = %s", (email,))
        user = cur.fetchone()
        cur.close()

        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['user_name'] = user['name']
            return redirect(url_for('passenger'))
        else:
            flash('Invalid email or password')
            return redirect(url_for('passenger_login'))

    return render_template('passenger_login.html')


# -------- Admin Login ----------
@app.route('/admin_login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        admin_id = request.form['admin_id']
        admin_password = request.form['admin_password']

        cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cur.execute("SELECT * FROM admin_login WHERE id = %s", (admin_id,))
        admin = cur.fetchone()
        cur.close()

        # ⚠️ Hash admin passwords in DB; for now plain comparison is used
        if admin and admin['password'] == admin_password:
            session['admin_id'] = admin['id']
            return redirect(url_for('cruise'))
        else:
            flash('Invalid Admin ID or Password')
            return redirect(url_for('admin_login'))

    return render_template('admin_login.html')


# -------- Passenger Registration ----------
@app.route('/register', methods=['POST', 'GET'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form['confirm_password']

        if password != confirm_password:
            flash('Passwords do not match!')
            return redirect(url_for('register'))

        hashed_password = generate_password_hash(password)

        cur = mysql.connection.cursor()
        cur.execute(
            "INSERT INTO register (name, email, password) VALUES (%s, %s, %s)",
            (name, email, hashed_password)
        )
        mysql.connection.commit()
        cur.close()

        flash('Registration successful. Please login.')
        return redirect(url_for('passenger_login'))

    return render_template('register.html')


# -------- Passenger Details ----------
@app.route('/passenger', methods=['GET', 'POST'])
def passenger():
    if request.method == 'POST':
        name = request.form['name']
        passport_number = request.form['passport_number']
        country = request.form['country']
        phone_number = request.form.get('phone_number', '')
        gender = request.form['gender']

        try:
            cur = mysql.connection.cursor()
            cur.execute("""
                INSERT INTO Passenger (name, passport_number, country, phone_number, gender)
                VALUES (%s, %s, %s, %s, %s)
            """, (name, passport_number, country, phone_number, gender))
            mysql.connection.commit()
            cur.close()
            flash('Passenger added successfully!')
        except Exception as e:
            flash(f'Error adding passenger: {str(e)}')

        return redirect(url_for('passenger'))

    return render_template('passenger.html')


# -------- Booking ----------
@app.route('/booking', methods=['GET', 'POST'])
def booking():
    cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cur.execute("""
        SELECT
            c.cruise_id,
            c.cruisename,
            dp.port_name AS departure_port,
            ap.port_name AS arrival_port,
            c.departure_date,
            c.arrival_date,
            c.duration_of_days
        FROM cruise c
        LEFT JOIN port dp ON c.departure_port_id = dp.port_id
        LEFT JOIN port ap ON c.arrival_port_id = ap.port_id
    """)
    cruises = cur.fetchall()
    cur.close()
    return render_template('booking.html', cruises=cruises)


# -------- Payment ----------
@app.route('/payment', methods=['POST'])
def payment():
    cruise_id = request.form.get('cruise_id')
    cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)

    cur.execute("""
        SELECT
            c.cruise_id,
            c.cruisename,
            dp.port_name AS departure_port,
            ap.port_name AS arrival_port,
            c.departure_date,
            c.arrival_date,
            c.duration_of_days,
            c.cost
        FROM cruise c
        LEFT JOIN port dp ON c.departure_port_id = dp.port_id
        LEFT JOIN port ap ON c.arrival_port_id = ap.port_id
        WHERE c.cruise_id = %s
    """, (cruise_id,))
    cruise = cur.fetchone()

    cur.execute("SELECT passenger_id, name FROM passenger")
    passengers = cur.fetchall()
    cur.close()

    return render_template('payment.html', cruise=cruise, passengers=passengers)


# -------- Confirm Payment ----------
@app.route('/confirm_payment', methods=['POST'])
def confirm_payment():
    try:
        passenger_id = request.form.get('passenger_id')
        cruise_id = request.form.get('cruise_id')
        passengers = int(request.form.get('passengers'))
        total_amount = float(request.form.get('total_amount'))
        payment_method = request.form.get('payment_method')

        if not passenger_id:
            flash("Passenger ID is required")
            return redirect(url_for('booking'))

        cur = mysql.connection.cursor()
        cur.execute("""
            INSERT INTO booking
            (passenger_id, cruise_id, booking_date, num_passengers,
             total_amount, payment_method, status)
            VALUES (%s, %s, CURDATE(), %s, %s, %s, %s)
        """, (passenger_id, cruise_id, passengers,
              total_amount, payment_method, 'CONFIRMED'))
        mysql.connection.commit()
        cur.close()

        flash("Booking Confirmed! Enjoy your trip.")
        return redirect(url_for('home'))

    except Exception as e:
        flash(f"Payment Error: {str(e)}")
        return redirect(url_for('booking'))


# -------- My Bookings ----------
@app.route('/my_bookings')
def my_bookings():
    passenger_id = session.get('user_id')
    if not passenger_id:
        flash("Please login to view bookings.")
        return redirect(url_for('passenger_login'))

    cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cur.execute("""
        SELECT 
            b.booking_id,
            b.num_passengers,
            b.status,
            b.total_amount,
            c.cruisename,
            c.departure_date,
            c.arrival_date
        FROM booking b
        JOIN cruise c ON b.cruise_id = c.cruise_id
        WHERE b.passenger_id = %s
    """, (passenger_id,))
    bookings = cur.fetchall()
    cur.close()

    return render_template('my_bookings.html', bookings=bookings)


# -------- Cancel Booking ----------
@app.route('/cancel_booking', methods=['POST'])
def cancel_booking():
    booking_id = request.form.get('booking_id')

    cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cur.execute("""
        SELECT c.departure_date
        FROM booking b
        JOIN cruise c ON b.cruise_id = c.cruise_id
        WHERE b.booking_id = %s
    """, (booking_id,))
    result = cur.fetchone()

    if result:
        departure_date = result['departure_date']
        # ensure date object
        if isinstance(departure_date, str):
            departure_date = datetime.strptime(departure_date, "%Y-%m-%d").date()
        today = datetime.today().date()

        if today < departure_date:
            cur.execute("UPDATE booking SET status = 'CANCELLED' WHERE booking_id = %s", (booking_id,))
            mysql.connection.commit()
            flash("Booking cancelled successfully.")
        else:
            flash("Cannot cancel a cruise that has already started or departed.")
    else:
        flash("Booking not found.")

    cur.close()
    return redirect(url_for('my_bookings'))


# -------- Feedback ----------
@app.route('/feedback', methods=['GET', 'POST'])
def feedback():
    if request.method == 'POST':
        passenger_id = request.form['passenger_id']
        message = request.form['message']
        rating = request.form['rating']

        if not passenger_id or not message or not rating:
            flash('All fields are required.')
            return redirect(url_for('feedback'))

        try:
            cur = mysql.connection.cursor()
            cur.execute("""
                INSERT INTO feedback (passenger_id, feedback, rating)
                VALUES (%s, %s, %s)
            """, (passenger_id, message, rating))
            mysql.connection.commit()
            cur.close()
            flash('Thank you for your feedback!')
        except Exception as e:
            flash(f'Error submitting feedback: {str(e)}')

        return redirect(url_for('feedback'))

    return render_template('feedback.html')


# -------- Cruise Management (Admin) ----------
@app.route('/cruise', methods=['GET', 'POST'])
def cruise():
    cur = mysql.connection.cursor()
    cur.execute("SELECT port_id, port_name FROM port")
    ports = cur.fetchall()
    cur.close()

    port_names = [port[1] for port in ports]

    if request.method == 'POST':
        cruise_name = request.form['cruise_name']
        departure_port_name = request.form['departure_port']
        arrival_port_name = request.form['arrival_port']
        departure_date = request.form['departure_date']
        arrival_date = request.form['arrival_date']
        duration_days = request.form['duration_days']
        cost = request.form['cost']

        try:
            cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
            cur.execute("SELECT port_id FROM port WHERE port_name = %s", (departure_port_name,))
            departure_port = cur.fetchone()

            cur.execute("SELECT port_id FROM port WHERE port_name = %s", (arrival_port_name,))
            arrival_port = cur.fetchone()

            if not departure_port or not arrival_port:
                flash('Invalid port selection.')
                return redirect(url_for('cruise'))

            cur.execute("""
                INSERT INTO cruise
                (cruisename, departure_port_id, arrival_port_id,
                 departure_date, arrival_date, duration_of_days, cost)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (cruise_name,
                  departure_port['port_id'],
                  arrival_port['port_id'],
                  departure_date,
                  arrival_date,
                  duration_days,
                  cost))
            mysql.connection.commit()
            cur.close()

            flash('Cruise added successfully!')
            return redirect(url_for('cruise'))

        except Exception as e:
            flash(f'Error adding cruise: {str(e)}')
            return redirect(url_for('cruise'))

    return render_template('cruise.html', port_names=port_names)


# -------- Port Management ----------
@app.route('/port', methods=['GET', 'POST'])
def port():
    if request.method == 'POST':
        port_name = request.form['port_name']
        country = request.form['country']

        cur = mysql.connection.cursor()
        cur.execute("INSERT INTO port (port_name, country) VALUES (%s, %s)", (port_name, country))
        mysql.connection.commit()
        cur.close()

        flash('Port added successfully!')
        return redirect(url_for('port'))

    return render_template('port.html')


@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')


@app.route('/logout')
def logout():
    session.clear()
    flash("Logged out successfully.")
    return redirect(url_for('home'))


# ===================== RUN APP ===========================
if __name__ == '__main__':
    app.run(debug=True)
