"""Add an organizer or administrator.

Usage: python -m scripts.create_user --role administrator --name "Asha" --email asha@example.com
"""
import argparse
import getpass

from app import User, app, db, hash_password


def create_user(name, email, password, role):
    if len(password) < 10:
        raise ValueError('Use at least 10 characters for the password')
    if User.query.filter_by(email=email).first():
        raise ValueError(f'{email} already has an account')
    db.session.add(User(name=name, email=email, password=hash_password(password).decode(), user_type=role))
    db.session.commit()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--role', choices=['organizer', 'administrator'], required=True)
    parser.add_argument('--name', required=True)
    parser.add_argument('--email', required=True)
    args = parser.parse_args()
    password = getpass.getpass('Password (10 characters or more): ')
    with app.app_context():
        db.create_all()
        try:
            create_user(args.name, args.email, password, args.role)
        except ValueError as error:
            raise SystemExit(f'Error: {error}')
    print(f'Created {args.role} {args.email}')


if __name__ == '__main__':
    main()
