# EquipHub – REST API Documentation

## 1. Introduction

EquipHub provides a RESTful API for managing equipment, categories and equipment loans. The API is implemented using Django REST Framework and communicates with the frontend using JSON over HTTP.

## 2. API Configuration

| Property | Description |
|---|---|
| Base URL | http://127.0.0.1:8000/api/ |
| Framework | Django REST Framework |
| Data Format | JSON |
| Authentication | Django Session Authentication |
| Authorization | Role-based access control |
| Database | SQLite |
| Pagination | 6 records per page |
| CSRF Protection | Enabled |

## 3. Authentication and Authorization

Users must authenticate through the EquipHub login page before accessing protected API endpoints.

Two user roles are supported:

- **Regular User:** Can browse equipment, view categories, borrow equipment, view personal loans and return borrowed equipment.
- **Administrator:** Can manage equipment and categories, monitor all loans and perform regular borrowing operations.

State-changing API requests require a valid CSRF token when using session authentication.

## 4. Category Endpoints

| Method | Endpoint | Access | Description |
|---|---|---|---|
| GET | /api/categories/ | Authenticated | Retrieve categories |
| GET | /api/categories/{id}/ | Authenticated | Retrieve a specific category |
| POST | /api/categories/ | Admin | Create a category |
| PUT | /api/categories/{id}/ | Admin | Replace a category |
| PATCH | /api/categories/{id}/ | Admin | Update a category |
| DELETE | /api/categories/{id}/ | Admin | Delete an unused category |

### 4.1 Create Category Request

POST /api/categories/

```json
{
    "name": "Audio Equipment"
}
```

Expected status: 201 Created.

### 4.2 Validation and Business Rules

- Category names must not be empty.
- Category names must be unique.
- Categories associated with equipment cannot be deleted.

## 5. Equipment Endpoints

| Method | Endpoint | Access | Description |
|---|---|---|---|
| GET | /api/equipment/ | Authenticated | Retrieve equipment |
| GET | /api/equipment/{id}/ | Authenticated | Retrieve equipment details |
| POST | /api/equipment/ | Admin | Create equipment |
| PUT | /api/equipment/{id}/ | Admin | Replace equipment |
| PATCH | /api/equipment/{id}/ | Admin | Update equipment |
| DELETE | /api/equipment/{id}/ | Admin | Delete unused equipment |

### 5.1 Create Equipment Request

POST /api/equipment/

```json
{
    "category": 1,
    "name": "Dell Latitude 5420",
    "description": "Laptop available for student equipment borrowing.",
    "total_quantity": 5
}
```

Expected status: 201 Created.

### 5.2 Example Equipment Response

```json
{
    "id": 1,
    "category": 1,
    "category_name": "Laptops",
    "name": "Dell Latitude 5420",
    "description": "Laptop available for student equipment borrowing.",
    "total_quantity": 5,
    "available_quantity": 5,
    "is_available": true,
    "created_at": "2026-12-03T10:00:00-05:00"
}
```

### 5.3 Update Equipment Request

PATCH /api/equipment/1/

```json
{
    "total_quantity": 8
}
```

Expected status: 200 OK.

### 5.4 Search, Filtering and Pagination

| Query Parameter | Example | Description |
|---|---|---|
| search | ?search=Arduino | Search equipment |
| category | ?category=1 | Filter by category |
| available | ?available=true | Show available equipment |
| available | ?available=false | Show unavailable equipment |
| ordering | ?ordering=name | Sort by name |
| ordering | ?ordering=-name | Sort by name descending |
| ordering | ?ordering=-available_quantity | Sort by available quantity |
| page | ?page=2 | Retrieve another page |

Multiple query parameters can be combined.

Example:

```text
/api/equipment/?search=Arduino&available=true&page=1
```

### 5.5 Validation and Business Rules

- Equipment names must contain at least three characters.
- Descriptions must contain at least ten characters.
- Total quantity cannot be negative.
- Available quantity cannot exceed total quantity.
- Total quantity cannot be reduced below the number of currently borrowed units.
- Equipment associated with loan history cannot be deleted.
- Available quantity is maintained by the server.

## 6. Loan Endpoints

| Method | Endpoint | Access | Description |
|---|---|---|---|
| GET | /api/loans/ | Authenticated | Retrieve permitted loans |
| GET | /api/loans/{id}/ | Authorized | Retrieve loan details |
| POST | /api/loans/borrow/ | Authenticated | Borrow equipment |
| POST | /api/loans/{id}/return/ | Loan owner | Return equipment |

### 6.1 Borrow Equipment Request

POST /api/loans/borrow/

```json
{
    "equipment_id": 1
}
```

Expected status: 201 Created.

### 6.2 An Example of Borrow Response

```json
{
    "id": 1,
    "user": 2,
    "username": "student",
    "equipment": 1,
    "equipment_name": "Dell Latitude 5420",
    "borrow_date": "2026-12-03T10:00:00-05:00",
    "due_date": "2026-12-17T10:00:00-05:00",
    "return_date": null,
    "status": "active",
    "is_overdue": false
}
```

### 6.3 Return Equipment Request

POST /api/loans/1/return/

```json
{}
```

Expected status: 200 OK.

The loan status changes to returned, the return date is recorded and available inventory is increased by one.

### 6.4 Loan Filtering

| Endpoint | Description |
|---|---|
| /api/loans/?mine=true | Retrieve personal loans |
| /api/loans/?status=active | Retrieve active loans |
| /api/loans/?status=returned | Retrieve returned loans |
| /api/loans/?ordering=-borrow_date | Retrieve newest loans first |

### 6.5 Loan Business Rules

- Users must authenticate before borrowing equipment.
- Equipment must have at least one available unit.
- Each successful borrowing operation decreases inventory by one.
- The standard borrowing period is 14 days.
- Users can only return their own loans.
- Returned loans cannot be returned again.
- Successful returns increase available inventory by one.
- Borrowing and returning operations use atomic database transactions to maintain inventory consistency.

## 7. HTTP Status Codes

| Status Code | Meaning | Usage |
|---|---|---|
| 200 | OK | Successful retrieval, update or return |
| 201 | Created | Successful resource or loan creation |
| 204 | No Content | Successful deletion |
| 400 | Bad Request | Invalid input or validation failure |
| 403 | Forbidden | Authentication, permission or CSRF failure |
| 404 | Not Found | Resource unavailable or inaccessible |
| 405 | Method Not Allowed | Unsupported HTTP method |
| 409 | Conflict | Business rule violation or protected deletion |

## 8. Error Response Examples

### Invalid Input

```json
{
    "total_quantity": [
        "Ensure this value is greater than or equal to 0."
    ]
}
```

### Insufficient Inventory

```json
{
    "detail": "Equipment does not exist or is out of stock."
}
```

### Duplicate Return

```json
{
    "detail": "Loan is unavailable or has already been returned."
}
```

## 9. API Security

The API implements the following security measures:

- Session-based authentication.
- Role-based authorization.
- Server-side input validation.
- CSRF protection.
- Django password hashing.
- Environment-based secret configuration.
- Django ORM database operations.
- Atomic inventory transactions.
- Loan ownership verification.
- Database integrity constraints.

## 10. API Testing

The API is tested using Django's automated testing framework and Django REST Framework's API testing client.

Testing covers successful operations, invalid input, unauthenticated requests, unauthorized requests, CRUD operations, loan processing and inventory consistency.

Detailed automated test results are maintained in:

```text
docs/testing/automated_test_results.txt
```

## 11. References

1. Django REST Framework – API Guide: https://www.django-rest-framework.org/
2. Django REST Framework – Authentication: https://www.django-rest-framework.org/api-guide/authentication/
3. Django REST Framework – Permissions: https://www.django-rest-framework.org/api-guide/permissions/
4. Django REST Framework – Filtering: https://www.django-rest-framework.org/api-guide/filtering/
5. Django REST Framework – Pagination: https://www.django-rest-framework.org/api-guide/pagination/
6. Django REST Framework – Testing: https://www.django-rest-framework.org/api-guide/testing/
7. Django – Database Transactions: https://docs.djangoproject.com/en/5.2/topics/db/transactions/

## 12. Documentation Note

The JSON requests and responses presented in this document are illustrative examples. Actual database identifiers, timestamps and validation messages may vary.