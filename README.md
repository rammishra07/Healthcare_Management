# Healthcare Management System API

A Django + Django REST Framework + PostgreSQL backend for registering care coordinators, managing patient intake records, maintaining a doctor directory, and tracking patient-doctor care assignments (`CareAssignment`).

## Stack

- **Python** 3.12+
- **Django** 5.1 + **Django REST Framework** 3.15
- **PostgreSQL** (`psycopg[binary]`)
- **JWT Authentication** (`djangorestframework-simplejwt`)
- **Configuration** via `.env` (`python-dotenv`)

## Setup

1. **Create and activate a virtual environment, then install dependencies:**

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

2. **Create the PostgreSQL database:**

   ```sql
   CREATE DATABASE healthcare_db;
   ```

3. **Configure environment variables:**

   Copy `.env.example` to `.env` and update `DB_PASSWORD` (and other values as needed):

   ```powershell
   Copy-Item .env.example .env
   ```

4. **Apply migrations and run the development server:**

   ```powershell
   python manage.py migrate
   python manage.py runserver
   ```

5. **Run the test suite:**

   ```powershell
   python manage.py test
   ```

## API Endpoints

### Authentication
| Method | Endpoint | Auth | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/auth/register/` | Public | Register a new user (`name`, `email`, `password`) |
| `POST` | `/api/auth/login/` | Public | Authenticate and receive `access` & `refresh` JWTs |
| `POST` | `/api/auth/token/refresh/` | Public | Refresh an expired access token |

### Patients (scoped to authenticated creator)
| Method | Endpoint | Auth | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/patients/` | Bearer JWT | Create a new patient record |
| `GET` | `/api/patients/` | Bearer JWT | List patients created by current user (supports `?search=`) |
| `GET` | `/api/patients/<id>/` | Bearer JWT | Retrieve a specific patient |
| `PUT` | `/api/patients/<id>/` | Bearer JWT | Update a patient record |
| `DELETE` | `/api/patients/<id>/` | Bearer JWT | Delete a patient record |

### Doctors
| Method | Endpoint | Auth | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/doctors/` | Bearer JWT | Add a doctor to the directory |
| `GET` | `/api/doctors/` | Bearer JWT | List all doctors (supports `?specialization=` and `?accepting=true\|false`) |
| `GET` | `/api/doctors/<id>/` | Bearer JWT | Retrieve a specific doctor |
| `PUT` | `/api/doctors/<id>/` | Bearer JWT | Update a doctor record |
| `DELETE` | `/api/doctors/<id>/` | Bearer JWT | Delete a doctor record |

### Patient-Doctor Mappings
| Method | Endpoint | Auth | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/mappings/` | Bearer JWT | Assign a doctor to a patient (`patient`, `doctor`, optional `care_role`, `handoff_notes`) |
| `GET` | `/api/mappings/` | Bearer JWT | List all patient-doctor mappings for current user's patients |
| `GET` | `/api/mappings/<patient_id>/` | Bearer JWT | List all doctors assigned to a specific patient |
| `DELETE` | `/api/mappings/<id>/` | Bearer JWT | Remove a mapping by mapping ID |

## Postman Collection

Import `docs/healthcare_management.postman_collection.json` into Postman. The **Login** request automatically stores the returned `access` token into the collection's `access_token` variable for subsequent requests.
