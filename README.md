# EventHub 🎉

> A comprehensive event management platform built with Flask for seamless event organization and ticket booking.
[![Python](https://img.shields.io/badge/Python-3.11+-blue?style=for-the-badge&logo=python)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.0+-black?style=for-the-badge&logo=flask)](https://flask.palletsprojects.com/)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](LICENSE)

There is no live deployment at the moment. Use the local setup below.

## ⚙️ Local setup

```bash
git clone https://github.com/aryansandilya/EventHub.git
cd EventHub
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env           # then set SECRET_KEY

python -m scripts.init_production_db    # tables, sample venues and one event
python -m scripts.create_user --role administrator --name "Your Name" --email you@example.com
python app.py
```

Open http://localhost:5000. Public signup creates attendee accounts only. Add organizers and administrators with `scripts.create_user`. There are no default passwords.

## 🚀 Features

### For Attendees 👥
- 🎫 **Browse Events** - Discover upcoming events with detailed information
- 💳 **Book Tickets** - Stock is checked and reduced at booking. Payment is simulated and no money is charged
- 📱 **Digital Pass** - QR code-based tickets with downloadable passes
- 🔔 **Reminders** - Save reminders for booked events. They are listed in the app, and no email or SMS is sent
- ✅ **Manage Tickets** - View, download, and cancel tickets easily
- 🎟️ **Ticket Types** - Choose from General, VIP, and other ticket categories

### For Organizers 🎪
- 📅 **Event Management** - Create, edit, and delete events
- 🏢 **Venue Management** - Add and manage event venues
- 🎤 **Speaker Management** - Assign speakers to events
- 🎟️ **Ticket Configuration** - Set ticket types, prices, and quantities
- 📊 **Dashboard** - Events, venues, speakers, orders and tickets in one place
- ✓ **QR Scanner** - Verify and check-in attendees with QR codes
- 🗓️ **Event Planner** - Budget split, timeline and venue ideas from fixed rules

### For Administrators 🔐
- 👥 **Organizer Management** - View and remove organizers
- 🛡️ **Ticket types** - Delete ticket types that have no issued tickets

## 🛠️ Tech Stack

**Backend:**
- Python 3.11+
- Flask 3.0+ (Web Framework)
- SQLAlchemy 2.0+ (ORM with eager loading optimization)
- SQLite (Database)
- Flask-Migrate (Database Migrations)
- Bcrypt (Password Hashing)
- QRCode & Pillow (QR Code Generation)

**Frontend:**
- HTML5, CSS3, JavaScript
- Responsive Design
- Modern UI/UX
- Form validation in the browser

**Security and quality:**
- CSRF tokens on every form and check-in request (Flask-WTF)
- Roles are set on the server, never from a form
- Tests run on every push with GitHub Actions

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-000000?style=flat-square&logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-D71F00?style=flat-square&logo=sqlalchemy&logoColor=white)
![Gunicorn](https://img.shields.io/badge/Gunicorn-499848?style=flat-square&logo=gunicorn&logoColor=white)
![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=flat-square&logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-1572B6?style=flat-square&logo=css3&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=flat-square&logo=javascript&logoColor=black)



## 📊 Database Schema

### Core Models

**User**
- user_id (PK)
- name, email, password
- user_type (organizer/attendee/administrator)

**Event**
- event_id (PK)
- name, description, date, time
- location_id (FK → Venue)

**Venue**
- venue_id (PK)
- name, address, capacity, city, state, zip_code

**Ticket**
- ticket_id (PK)
- event_id (FK → Event)
- order_id (FK → Order)
- price, type, seat_number
- qr_token, short_code
- checked_in, checked_in_at

**Order**
- order_id (PK)
- user_id (FK → User)
- date, total_price
- payment_id (FK → Payment)

**Payment**
- payment_id (PK)
- order_id (FK → Order)
- payment_method, transaction_id

**Speaker**
- speaker_id (PK)
- name, bio
- event_id (FK → Event)

**TicketType**
- ticket_type_id (PK)
- event_id (FK → Event)
- type, price, quantity

**Reminder**
- reminder_id (PK)
- user_id (FK → User)
- event_id (FK → Event)
- remind_at, method, message, sent




**Made with ❤️ by Aryan Sandilya**

[![GitHub followers](https://img.shields.io/github/followers/aryansandilya?style=social)](https://github.com/aryansandilya)
[![GitHub stars](https://img.shields.io/github/stars/aryansandilya/EventHub?style=social)](https://github.com/aryansandilya/EventHub)

</div>

## Ticket deletion safeguards

Removing ticket types is restricted to administrators because the current event
schema does not record an owning organizer. Issued tickets are preserved: attempts
to delete a type with associated tickets return HTTP 409. Organizers can continue
managing ticket sales but cannot delete unscoped ticket types. Per-organizer event
ownership requires a database migration before it can be safely enabled.

Run `python -m unittest discover -s tests -v`. The suite starts the real app with a
temporary SQLite database and covers signup roles, CSRF, booking, check-in and cancellation.

## File organization

Maintenance commands are in `scripts/`; run them from the repository root, for example `python -m scripts.check_database`. Historical diagnostics and the old deployment helper are in `archive/`. Application code, templates, static assets and migrations retain their existing locations.

## Walkthrough and local checks

The ticket deletion notes explain which records the deletion checks protect. See the [code walkthrough](docs/ticket-deletion.md) and [local verification guide](docs/ticket-deletion-checks.md).

## Health check

`GET /health` checks the database connection and returns only its status.
