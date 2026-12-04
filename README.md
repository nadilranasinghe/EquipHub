# EquipHub – Equipment Lending Management System

## 1. Project Overview

EquipHub is a full-stack web application designed to simplify equipment lending and inventory management. The system allows users to browse available equipment, borrow items, monitor personal loans and return borrowed equipment.

Administrators can manage equipment inventory, equipment categories and monitor borrowing activities through a dedicated administration dashboard.

## 2. Project Information

- **Developer:** Nadil Ranasinghe 9027120
- **Course:** Advanced Web Frameworks
- **Project:** Full-Stack Application Project
- **Application Name:** EquipHub

## 3. Application Features

### Regular User Features

- Account registration.
- Secure login and logout.
- Equipment catalogue.
- Equipment search and filtering.
- Equipment availability checking.
- Equipment borrowing.
- Personal loan management.
- Equipment returns.
- Overdue loan identification.
- Responsive user interface.

### Administrator Features

- Administrator dashboard.
- Equipment creation, retrieval, updating and deletion.
- Equipment category management.
- Inventory monitoring.
- Monitoring active, returned and overdue loans.
- Role-based access control.

### Advanced Features

- Search, filtering, sorting and pagination.
- Role-based authentication and authorization.
- Automatic inventory management.
- Atomic database transactions.
- Server-side and client-side validation.
- Responsive desktop and mobile layouts.
- Automated application testing.

## 4. Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.10 | Programming language |
| Django 5.2 | Web application framework |
| Django REST Framework | REST API development |
| Django Templates | Frontend template rendering |
| Bootstrap 5 | Responsive user interface |
| JavaScript | Client-side interaction and API integration |
| HTML5 | Web page structure |
| CSS3 | Application styling |
| SQLite | Persistent relational database |
| django-filter | API filtering |
| python-dotenv | Environment configuration |
| Git | Version control |
| Django TestCase | Automated testing |

## 5. System Architecture

EquipHub uses a layered architecture consisting of:

1. Presentation Layer – Django Templates, Bootstrap and JavaScript.
2. API Layer – Django REST Framework endpoints.
3. Business Logic Layer – Lending services and validation.
4. Data Access Layer – Django ORM.
5. Database Layer – SQLite.

The frontend communicates with REST API endpoints using HTTP requests and JSON responses.

## 6. Prerequisites

Before installing the application, ensure the following software is available:

- Python 3.10 or a compatible Python version.
- Git.
- A modern web browser.
- Internet access for installing dependencies and loading Bootstrap CDN resources.

Visual Studio Code is recommended but not required.

## 7. Installation Instructions

### Step 1 – Open the Project

Extract the submitted project folder and open a PowerShell terminal inside the EquipHub directory.

### Step 2 – Create a Virtual Environment

```powershell
py -3.10 -m venv venv
```

### Step 3 – Activate the Virtual Environment

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 4 – Install Dependencies

```powershell
python -m pip install -r requirements.txt
```

### Step 5 – Configure Environment Variables

Create a local environment configuration file:

```powershell
Copy-Item .env.example .env
```

Generate a secure Django secret key:

```powershell
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Open the `.env` file and configure the following values:

```text
SECRET_KEY=replace_with_generated_secret_key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
```

Replace the example secret key with the generated value.

The `.env` file must not be committed to version control.

### Step 6 – Initialize the Database

```powershell
python manage.py migrate
```

### Step 7 – Generate Sample Data

```powershell
python manage.py seed_data
```

This command populates the database with sample equipment and categories.

### Step 8 – Create an Administrator Account

```powershell
python manage.py createsuperuser
```

Enter the requested username, email address and password.

### Step 9 – Start the Application

```powershell
python manage.py runserver
```

Open the application using:

http://127.0.0.1:8000/

## 8. User Accounts

### Regular User

Regular users can create an account using the registration page:

http://127.0.0.1:8000/register/

After registration, users can sign in and access equipment lending features.

### Administrator

Administrators can sign in using the account created through the createsuperuser command.

Administrator dashboard:

http://127.0.0.1:8000/admin-dashboard/

Django administration interface:

http://127.0.0.1:8000/admin/

Passwords are not included in the source code or documentation.

## 9. Application Routes

| Route | Description |
|---|---|
| / | Homepage |
| /register/ | User registration |
| /login/ | User login |
| /logout/ | User logout through POST |
| /dashboard/ | User dashboard |
| /catalogue/ | Equipment catalogue |
| /equipment/{id}/ | Equipment details |
| /my-loans/ | Personal loan management |
| /admin-dashboard/ | Administrator dashboard |
| /manage/equipment/ | Equipment management |
| /manage/categories/ | Category management |
| /manage/loans/ | Loan monitoring |
| /admin/ | Django administration |
| /api/ | REST API root |

## 10. REST API

The application provides REST API endpoints for equipment, categories and loans.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /api/categories/ | Retrieve categories |
| POST | /api/categories/ | Create category |
| GET | /api/equipment/ | Retrieve equipment |
| POST | /api/equipment/ | Create equipment |
| PATCH | /api/equipment/{id}/ | Update equipment |
| DELETE | /api/equipment/{id}/ | Delete equipment |
| GET | /api/loans/ | Retrieve permitted loans |
| POST | /api/loans/borrow/ | Borrow equipment |
| POST | /api/loans/{id}/return/ | Return equipment |

Complete endpoint documentation is available in:

[REST API Documentation](docs/API_DOCUMENTATION.md)

## 11. Database Design

The application uses four main database entities:

- User
- Category
- Equipment
- Loan

Three primary one-to-many relationships are implemented:

- Category to Equipment.
- User to Loan.
- Equipment to Loan.

Additional information is available in:

[Database Documentation](docs/DATABASE_DOCUMENTATION.md)

![Entity Relationship Diagram](docs/ER_DIAGRAM.png)

## 12. Business Rules

- Users must authenticate before borrowing equipment.
- Equipment must have available inventory.
- Each borrowing operation decreases available quantity by one.
- The standard borrowing period is 14 days.
- Users can only return their own loans.
- Returned loans cannot be returned again.
- Successful returns restore available inventory.
- Equipment with loan history cannot be deleted.
- Equipment quantity cannot be reduced below the number of borrowed units.
- Administrative operations require staff privileges.

## 13. Security

EquipHub implements:

- Secure password hashing.
- Session-based authentication.
- Role-based authorization.
- CSRF protection.
- Server-side input validation.
- Environment-based secret management.
- Django ORM database operations.
- Protected database relationships.
- Atomic inventory transactions.

## 14. Automated Testing

The automated test suite contains 38 test cases covering:

| Testing Category | Number of Tests |
|---|---:|
| Authentication and authorization | 8 |
| Equipment and category CRUD | 8 |
| Borrowing and returning | 10 |
| Inventory consistency | 4 |
| User registration | 8 |
| Total | 38 |

Execute the automated tests:

```powershell
python manage.py test lending --verbosity=2
```

Execute Django system checks:

```powershell
python manage.py check
```

Testing documentation:

- [Automated Test Results](docs/testing/automated_test_results.txt)
- [Manual Testing Report](docs/testing/manual_testing.md)

## 15. Project Structure

```text
EquipHub/
├── equiphub/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── lending/
│   ├── management/
│   ├── migrations/
│   ├── admin.py
│   ├── api_urls.py
│   ├── api_views.py
│   ├── forms.py
│   ├── models.py
│   ├── permissions.py
│   ├── serializers.py
│   ├── services.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
├── templates/
│   ├── components/
│   ├── lending/
│   ├── registration/
│   └── base.html
├── static/
│   ├── css/
│   └── js/
├── docs/
│   ├── testing/
│   ├── API_DOCUMENTATION.md
│   ├── DATABASE_DOCUMENTATION.md
│   └── ER_DIAGRAM.png
├── .env.example
├── .gitignore
├── manage.py
├── requirements.txt
└── README.md
```

## 16. Known Limitations

- SQLite has limitations when handling high volumes of concurrent database writes.
- Email verification is not implemented.
- Automated email notifications for overdue equipment are not implemented.
- The borrowing period is fixed at 14 days.
- The application is configured for local development and demonstration.
- Bootstrap CDN resources require internet access.

## 17. Future Improvements

- Email verification and password recovery.
- Automated overdue notifications.
- Equipment reservation and waiting lists.
- Configurable borrowing periods.
- Equipment image uploads.
- PostgreSQL integration.
- Production deployment using HTTPS.

## 18. References

1. Python Documentation – https://docs.python.org/3/
2. Django Documentation – https://docs.djangoproject.com/en/5.2/
3. Django REST Framework – https://www.django-rest-framework.org/
4. Bootstrap Documentation – https://getbootstrap.com/docs/5.3/
5. SQLite Documentation – https://www.sqlite.org/docs.html
6. MDN Web Docs – https://developer.mozilla.org/
7. Django Filter – https://django-filter.readthedocs.io/
8. Python Dotenv – https://pypi.org/project/python-dotenv/
9. Git Documentation – https://git-scm.com/doc

## 19. Conclusion

EquipHub demonstrates full-stack web application development through frontend design, REST API integration, relational database management, authentication, authorization, business logic and automated testing.

The application provides an integrated equipment lending workflow while maintaining inventory consistency and restricting access according to user roles.