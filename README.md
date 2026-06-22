# BookHub

A Django web application for discovering, tracking, and reviewing books, with Open Library API integration.

## Features

- User registration, login, and role-based access (admin / regular user)
- Browse and search books via the Open Library API
- Add books to a personal reading list with status tracking
- Write and manage book reviews
- Admin dashboard for managing users and content
- REST API endpoints (`/api/`)
- AWS-ready deployment configuration

## Tech Stack

- **Backend:** Django 6.x, Python
- **Database:** SQLite (dev) / configurable via env vars
- **Auth:** Custom user model with bcrypt password hashing
- **External API:** Open Library
- **Storage:** Local media / AWS S3-compatible

## Setup

```bash
# 1. Clone the repo
git clone https://github.com/mahmoudsameershalayel/BookHub.git
cd BookHub

# 2. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Apply migrations
python manage.py migrate

# 5. Seed the admin user
python manage.py seed_admin

# 6. Run the development server
python manage.py runserver
```

## Default Admin Credentials

| Field    | Value               |
|----------|---------------------|
| Email    | admin@bookhub.com   |
| Password | admin123456         |

> Change these credentials immediately in any non-local environment.

## Environment Variables

| Variable                | Default                        | Description                  |
|-------------------------|--------------------------------|------------------------------|
| `DJANGO_SECRET_KEY`     | insecure dev key               | Django secret key            |
| `DJANGO_DEBUG`          | `True`                         | Debug mode                   |
| `DJANGO_ALLOWED_HOSTS`  | `localhost 127.0.0.1`          | Space-separated allowed hosts|

## Apps

| App             | Purpose                              |
|-----------------|--------------------------------------|
| `accounts_app`  | Custom user model, auth, profiles    |
| `books_app`     | Book model, Open Library integration |
| `reading_app`   | Reading list and status tracking     |
| `review_app`    | Book reviews                         |
| `core_app`      | Home page, contact, shared views     |
| `api_app`       | REST API                             |
