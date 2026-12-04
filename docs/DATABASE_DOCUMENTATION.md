# EquipHub – Database Documentation

## 1. Database Overview

EquipHub uses SQLite as its relational database management system. Database operations are performed through the Django Object-Relational Mapper (ORM), which provides model management, query execution, migrations and transaction management.

SQLite was selected because it is lightweight, requires minimal configuration and is suitable for the development and demonstration of the EquipHub application.

## 2. Database Entities

The application consists of four main entities:

- User
- Category
- Equipment
- Loan

### 2.1 User – auth_user

Stores registered users and administrators using Django's built-in authentication model.

| Field | Data Type | Constraint |
|---|---|---|
| id | Integer | Primary Key |
| username | Varchar(150) | Unique |
| first_name | Varchar(150) | Optional |
| last_name | Varchar(150) | Optional |
| email | Varchar(254) | Email validation |
| password | Varchar(128) | Hashed password |
| is_staff | Boolean | Staff authorization |
| is_superuser | Boolean | Superuser authorization |
| is_active | Boolean | Account status |
| date_joined | DateTime | Registration date |
| last_login | DateTime | Nullable |

### 2.2 Category – lending_category

Stores equipment classifications.

| Field | Data Type | Constraint |
|---|---|---|
| id | Integer | Primary Key |
| name | Varchar(100) | Unique, required |

### 2.3 Equipment – lending_equipment

Stores equipment information and inventory quantities.

| Field | Data Type | Constraint |
|---|---|---|
| id | Integer | Primary Key |
| category_id | Integer | Foreign Key |
| name | Varchar(150) | Required |
| description | Text | Required |
| total_quantity | Integer | Non-negative |
| available_quantity | Integer | Non-negative |
| created_at | DateTime | Automatically generated |

### 2.4 Loan – lending_loan

Stores equipment borrowing and returning records.

| Field | Data Type | Constraint |
|---|---|---|
| id | Integer | Primary Key |
| user_id | Integer | Foreign Key |
| equipment_id | Integer | Foreign Key |
| borrow_date | DateTime | Required |
| due_date | DateTime | Required |
| return_date | DateTime | Nullable |
| status | Varchar(10) | Active or returned |

## 3. Database Relationships

| Parent Entity | Child Entity | Relationship |
|---|---|---|
| Category | Equipment | One-to-Many |
| User | Loan | One-to-Many |
| Equipment | Loan | One-to-Many |

A category can contain multiple equipment records. A user can create multiple loans, and an equipment record can be associated with multiple historical loans.

The Loan entity also represents the relationship between users and borrowed equipment.

## 4. Database Integrity Constraints

The following constraints maintain database consistency:

- Category names must be unique.
- Usernames must be unique.
- Foreign keys maintain referential integrity.
- Total equipment quantity cannot be negative.
- Available equipment quantity cannot be negative.
- Available quantity cannot exceed total quantity.
- Loan due dates must occur after borrowing dates.
- Return dates cannot occur before borrowing dates.
- Active loans must not contain a return date.
- Returned loans must contain a return date.
- Protected foreign keys prevent deletion of records associated with dependent records.

## 5. Database Normalization

The application separates user information, equipment classifications, equipment inventory and loan transactions into independent entities.

The design follows normalization principles by:

- Maintaining atomic field values.
- Assigning primary keys to each entity.
- Reducing unnecessary duplication of user and category information.
- Using foreign keys to represent relationships.
- Separating inventory information from loan transaction records.

Available quantity is intentionally stored as an inventory counter and maintained through transactional business logic.

## 6. Inventory Management

When a user borrows equipment:

1. The server verifies equipment availability.
2. Available quantity is reduced by one.
3. A new active loan is created.
4. The due date is calculated using a 14-day borrowing period.

When equipment is returned:

1. The server verifies loan ownership and status.
2. The loan status changes to returned.
3. The return date is recorded.
4. Available quantity is increased by one.

Atomic database transactions ensure that related inventory and loan operations succeed or fail together.

## 7. Database Migrations

Django migrations are used to create and maintain the database schema.

Create migrations:

```powershell
python manage.py makemigrations
```

Apply migrations:

```powershell
python manage.py migrate
```

View migration status:

```powershell
python manage.py showmigrations
```

## 8. Sample Data

EquipHub includes a custom database seeding command that creates sample equipment and categories.

```powershell
python manage.py seed_data
```

Sample categories include:

- Laptops
- Cameras
- Development Kits
- Networking Equipment
- Accessories

Sample equipment includes Dell laptops, Arduino Uno R3, Raspberry Pi 4, Canon cameras and networking devices.

The seeding command avoids recreating existing matching sample records.

## 9. Database Security

Database security is maintained through:

- Django ORM parameterized database operations.
- Password hashing using Django authentication.
- Server-side validation.
- Role-based access control.
- Protected foreign key relationships.
- Atomic database transactions.
- Database-level integrity constraints.
- Exclusion of the local database file from Git version control.

## 10. Database Limitations

SQLite is suitable for local development and small-scale demonstrations. However, applications requiring high levels of concurrent database writes may benefit from a production database system such as PostgreSQL.

Email uniqueness is validated by the registration form rather than enforced through a database-level unique constraint.

## 11. References

1. Django – Models: https://docs.djangoproject.com/en/5.2/topics/db/models/
2. Django – Migrations: https://docs.djangoproject.com/en/5.2/topics/migrations/
3. Django – Database Transactions: https://docs.djangoproject.com/en/5.2/topics/db/transactions/
4. Django – Model Constraints: https://docs.djangoproject.com/en/5.2/ref/models/constraints/
5. SQLite – About SQLite: https://www.sqlite.org/about.html
6. Django – Authentication: https://docs.djangoproject.com/en/5.2/topics/auth/