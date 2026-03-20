# AirBNB Clone - Project Setup Guide

Follow these steps to set up and run the AirBNB Clone on a new machine.

## Prerequisites

1. **Python 3.10+**: [Download Python](https://www.python.org/downloads/)
2. **PostgreSQL 15+**: [Download PostgreSQL](https://www.enterprisedb.com/downloads/postgres-postgresql-downloads)

---

## 1. Environment Setup

Open your terminal (PowerShell or Command Prompt) and navigate to the project root:

```powershell
# Install all required Python packages
python -m pip install -r requirements.txt
```

---

## 2. Database Configuration

### A. Create the Database
Ensure PostgreSQL is running, then run this command to create the database (replace `root` with your password if different):

```powershell
# In PowerShell (set password for this session only)
$env:PGPASSWORD='root' 

# Create the database using psql (path may vary depending on your PG version)
& "C:\Program Files\PostgreSQL\18\bin\psql.exe" -U postgres -c "CREATE DATABASE airbnb_db;"
```

### B. Verify Settings
Open [main/settings.py](file:///C:/Users/Matrix/Documents/projects/gemini/airbnb/main/settings.py) and ensure the `DATABASES` section matches your local PostgreSQL credentials:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'airbnb_db',
        'USER': 'postgres',
        'PASSWORD': 'root', # Your PG password here
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

---

## 3. Database Migration & Seeding

Run these commands in order to build the tables and populate the app with data:

```powershell
# 1. Create database tables
python manage.py migrate

# 2. Seed the database with sample properties, flights, and users
python manage.py seed_data
```

---

## 4. Run the Application

Start the development server:

```powershell
python manage.py runserver
```

You can now access the app at: **http://127.0.0.1:8000**

---

## Default Login Credentials

| Role | Username | Password |
|---|---|---|
| Admin | `admin` | `admin123` |
| Host | `sarah_host` | `host123` |
| Guest | `john_guest` | `guest123` |

> [!TIP]
> **Media Assets**: If you want the property images to show up, make sure to copy the `media/properties/` folder to the matching path on the new machine.
