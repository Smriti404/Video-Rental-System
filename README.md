# Video Rental System (Django)

A complete full-stack **Video Rental System** web app built with **Django**, **SQLite**, and **Bootstrap**.

## Features

### Customer

- Register / login / logout
- Browse and search movies (title/description) and filter by genre
- Movie details (poster, description, rating, stock, rent & purchase prices)
- Session-based cart
- Rent or purchase movies
- Checkout creates an order and adjusts inventory stock
- Order history + order detail
- In-app notifications for orders and rentals

### Admin (Staff)

- Admin dashboard (staff-only)
- Add/update/delete movies
- Manage genres
- Manage users (toggle active)
- Manage orders (view details, mark rentals returned)
- Inventory audits & stock adjustments
- Automated overdue rental notifications (management command)

## Project Structure

```
templates/
static/
media/
app/
requirements.txt
README.md
manage.py
```

## Setup (VS Code)

### Optional: environment variables

You can copy `.env.example` to `.env` to configure `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, and `DJANGO_ALLOWED_HOSTS`.

### 1) Create and activate a virtual environment

Windows (PowerShell):

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2) Install dependencies

```powershell
pip install -r requirements.txt
```

### 3) Run migrations

```powershell
py manage.py makemigrations
py manage.py migrate
```

### 4) Create an admin user

```powershell
py manage.py createsuperuser
```

### 5) Run the server

```powershell
py manage.py runserver
```

Open: `http://127.0.0.1:8000/`

## Usage Guide

- **Customers**: register, browse movies, add to cart, checkout, view order history.
- **Admins**:
  - Staff dashboard: `http://127.0.0.1:8000/dashboard/`
  - Django admin: `http://127.0.0.1:8000/admin/`

## Automated Notifications

To generate overdue rental notifications:

```powershell
py manage.py send_due_notifications
```

## Screenshots

> Add screenshots here:

- `docs/screenshots/movie-list.png`
- `docs/screenshots/movie-detail.png`
- `docs/screenshots/cart.png`
- `docs/screenshots/admin-dashboard.png`
