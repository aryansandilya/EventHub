"""Runs the real app against a temporary SQLite database."""
import datetime
import os
import re
import tempfile
from unittest import TestCase, main

_folder = tempfile.TemporaryDirectory()
os.environ['DATABASE_URL'] = f'sqlite:///{_folder.name}/test.db'
os.environ['SECRET_KEY'] = 'test-only'

from flask import g  # noqa: E402

from app import Event, Order, Ticket, TicketType, User, Venue, app, db  # noqa: E402
from scripts.create_user import create_user  # noqa: E402

PASSWORD = 'correct-horse-1'


class AppTests(TestCase):
    def setUp(self):
        self.context = app.app_context()
        self.context.push()
        db.drop_all()
        db.create_all()
        venue = Venue(name='Hall', city='Chennai', capacity=100)
        db.session.add(venue)
        db.session.flush()
        event = Event(name='Meetup', date=datetime.date(2030, 1, 1), location_id=venue.venue_id)
        db.session.add(event)
        db.session.flush()
        db.session.add(TicketType(event_id=event.event_id, type='General', price=100, quantity=3))
        db.session.commit()
        self.event_id = event.event_id
        create_user('Org', 'org@example.com', PASSWORD, 'organizer')
        create_user('Admin', 'admin@example.com', PASSWORD, 'administrator')
        self.client = app.test_client()

    def tearDown(self):
        db.session.remove()
        db.engine.dispose()
        self.context.pop()

    def post(self, path, page='/login', client=None, **data):
        """Submit a form the way a browser does, with the token from a page."""
        client = client or self.client
        g.pop('csrf_token', None)  # cached per app context, which these tests keep open
        html = client.get(page, follow_redirects=True).get_data(as_text=True)
        token = re.search(r"(?:name=\"csrf_token\" value=\"|X-CSRFToken': ?')([^\"']+)", html).group(1)
        return client.post(path, data={'csrf_token': token, **data})

    def login(self, email):
        response = self.post('/login', email=email, password=PASSWORD)
        self.assertEqual(response.status_code, 302)

    def signup(self, **extra):
        return self.post('/signup', '/signup', name='Asha', email='asha@example.com',
                         password=PASSWORD, confirm_password=PASSWORD, **extra)

    def stock(self):
        db.session.expire_all()
        return TicketType.query.one().quantity

    def test_signup_cannot_choose_a_role(self):
        self.signup(user_type='administrator')
        self.assertEqual(User.query.filter_by(email='asha@example.com').one().user_type, 'attendee')
        self.login('asha@example.com')
        self.assertEqual(self.client.get('/admin/organizers').status_code, 302)
        self.assertEqual(self.client.get('/dashboard').status_code, 302)

    def test_forms_without_a_csrf_token_are_rejected(self):
        response = self.client.post('/login', data={'email': 'admin@example.com', 'password': PASSWORD})
        self.assertEqual(response.status_code, 400)

    def test_every_post_form_contains_a_csrf_token(self):
        folder = os.path.join(app.root_path, 'templates')
        for name in os.listdir(folder):
            with open(os.path.join(folder, name), encoding='utf-8') as file:
                html = file.read()
            forms = len(re.findall(r'method="POST"', html, re.I))
            self.assertEqual(html.count('name="csrf_token"'), forms, name)

    def test_booking_checkin_and_cancellation(self):
        self.signup()
        self.login('asha@example.com')
        page = f'/events/{self.event_id}'
        self.post(f'/book_ticket/{self.event_id}', page, ticket_type='General', quantity=2, payment_method='other')
        self.assertEqual((Ticket.query.count(), self.stock()), (2, 1))

        self.post(f'/book_ticket/{self.event_id}', page, ticket_type='General', quantity=2, payment_method='other')
        self.assertEqual((Ticket.query.count(), self.stock()), (2, 1))

        first, second = Ticket.query.all()
        pass_image = self.client.get(f'/tickets/{first.ticket_id}/pass/download')
        self.assertEqual(pass_image.mimetype, 'image/png')
        checkin = f'/checkin/{first.qr_token}'
        self.assertEqual(self.post(checkin, page).status_code, 302)

        organizer = app.test_client()
        self.post('/login', client=organizer, email='org@example.com', password=PASSWORD)
        self.assertEqual(self.post(checkin, '/scanner', organizer).get_json()['status'], 'success')
        self.assertEqual(self.post(checkin, '/scanner', organizer).get_json()['status'], 'already')

        self.post(f'/tickets/{second.ticket_id}/cancel', '/my-tickets')
        self.assertEqual((Ticket.query.count(), self.stock()), (1, 2))
        self.assertEqual(float(Order.query.one().total_price), 100)

    def test_administrator_can_delete_an_organizer(self):
        self.login('admin@example.com')
        organizer = User.query.filter_by(email='org@example.com').one()
        self.post(f'/admin/organizers/{organizer.user_id}/delete', '/admin/organizers')
        self.assertIsNone(User.query.filter_by(email='org@example.com').first())
        self.assertEqual(Event.query.count(), 1)

    def test_health_check_does_not_list_data(self):
        self.assertEqual(self.client.get('/health').get_json(), {'status': 'healthy', 'database': 'connected'})


if __name__ == '__main__':
    main()
