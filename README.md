# EquipHub - Equipment Lending Management System

## Project Overview

EquipHub is a full-stack web application that allows students
to browse, borrow and return equipment. Administrators can
manage equipment records and inventory.

## Technologies

- Python
- Django
- Django REST Framework
- SQLite
- Bootstrap 5
- HTML, CSS and JavaScript
- Django Authentication

## Course

Advanced Web Frameworks - Full-Stack Application Project

## Database Setup

Generate database migrations:

    python manage.py makemigrations

Apply database migrations:

    python manage.py migrate

Populate the database with sample equipment:

    python manage.py seed_data

Create an administrator account:

    python manage.py createsuperuser

The sample database includes five equipment categories
and twelve equipment records. The seeding command can
be rerun without duplicating the initial sample records.

Administrator and student accounts must be created
separately. Passwords are not stored in the source code.