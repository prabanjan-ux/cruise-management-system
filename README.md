# Cruise Management and Booking System

[![Python](https://img.shields.io/badge/Python-3.x-blue)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-2.x-orange)](https://flask.palletsprojects.com/)
[![MySQL](https://img.shields.io/badge/MySQL-8.x-green)](https://www.mysql.com/)

## Project Overview

The **Cruise Management and Booking System** is a full-stack web application designed to manage cruise bookings efficiently. It provides an easy-to-use interface for passengers to explore and book cruises, while administrators and cruise managers can manage cruise details, ports, and monitor bookings through a dedicated dashboard.

**Technologies Used:**

* **Frontend:** HTML, CSS, JavaScript
* **Backend:** Flask (Python)
* **Database:** MySQL

---

## Key Features

### Passenger Features

* Secure registration and login
* Browse and search available cruises
* Book cruises quickly
* View and manage booking history

### Admin / Cruise Manager Features

* Login-only access (no registration)
* Add, edit, or delete cruise details
* Manage port information
* View all passenger bookings
* Dashboard for booking statistics and monitoring

---

## Project Structure

```
cruise_management_system/
│
├── app.py                  # Main Flask application
├── requirements.txt        # Python dependencies
├── templates/              # HTML templates
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   └── ...additional templates
├── static/
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   └── script.js
│   └── images/
├── database.sql            # MySQL database creation script with tables and sample data
└── README.md               # Project documentation
```

---

## Installation & Setup

### Prerequisites

* Python 3.x installed
* MySQL Server installed and running
* `pip` package manager

### Steps

1. **Clone the repository:**

```bash
git clone <repository_url>
cd cruise_management_system
```

2. **Install Python dependencies:**

```bash
pip install -r requirements.txt
```

3. **Create the MySQL database:**

* Open MySQL and execute the commands in `database.sql` to create the database, tables, and insert sample data.

4. **Configure database connection in `app.py`:**

```python
app.config['MYSQL_USER'] = 'your_username'
app.config['MYSQL_PASSWORD'] = 'your_password'
app.config['MYSQL_DB'] = 'your_database_name'
app.config['MYSQL_HOST'] = 'localhost'
```

5. **Run the Flask application:**

```bash
python app.py
```

6. **Access the application in your browser:**

```
http://127.0.0.1:5000
```

---

## How to Use

* **Passenger Workflow:**

  1. Register → Login
  2. Browse cruises → Select cruise → Book
  3. View booking history

* **Admin / Cruise Manager Workflow:**

  1. Login
  2. Add/Edit/Delete cruises
  3. Manage ports
  4. Monitor all passenger bookings through the dashboard

---



## Dependencies

* Flask
* Flask-MySQLdb or mysql-connector-python
* HTML, CSS, JavaScript

---

## Future Enhancements

* Integration of payment gateway for online bookings
* Real-time booking notifications
* Advanced role-based access control
* Cruise search and filtering options
* Mobile-friendly responsive design
* Analytics and reporting for cruise managers

---

## Contributing

1. Fork the repository
2. Create a feature or bug-fix branch
3. Commit your changes
4. Push the branch and create a Pull Request

---

## License

This project is licensed under the **MIT License**.

---

## Author

**Prabanjan R** – [GitHub Profile](https://github.com/prabanjan-ux)


