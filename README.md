# SmartClinic AI

SmartClinic AI is a Django-based hospital management system designed to simplify core clinical workflows for patients, doctors, and administrators. The platform supports appointment booking, role-based dashboards, department and staff management, and AI-assisted preliminary diagnosis generation to help doctors review patient cases more efficiently.

## Overview

This project provides a centralized web application for managing essential hospital operations in a clean and accessible interface. It combines traditional hospital management features with Google Gemini integration to generate an initial diagnosis suggestion from the patient's appointment reason.

## Login Page

The login page is designed as a clean entry point for hospital staff and patients. It highlights secure access, quick sign-in, and a simple dashboard-focused experience for daily hospital operations.

![SmartClinic AI login page](docs/images/login-page.png)

- Branded CareLine HMS welcome screen
- Username and password login form
- Primary call-to-action for dashboard access
- Secondary action for creating a new account
- Supportive UI messaging for secure hospital access

## Features

- Patient registration and authentication
- Role-based access for patients, doctors, and administrators
- Patient profile dashboard with appointment booking
- Doctor dashboard with appointment tracking and status updates
- Admin dashboard for managing departments, doctors, patients, and appointments
- AI-generated preliminary diagnosis suggestions for booked appointments
- Responsive UI built with Django templates and Tailwind CSS

## User Roles

### Patient

- Create an account and log in securely
- View personal profile details
- Book appointments with available doctors
- Track appointment history and status

### Doctor

- Access a personalized dashboard
- View assigned appointments and patient details
- Review AI-predicted diagnosis suggestions
- Mark appointments as completed or cancelled

### Administrator

- Manage departments
- Add doctors and create doctor login accounts
- Add patient records
- Schedule appointments across the system
- Monitor recent hospital activity from a central dashboard

## Tech Stack

- Backend: Django 6
- Frontend: Django Templates, Tailwind CSS, Font Awesome
- Database: SQLite
- AI Integration: Google Gemini via `google-genai`
- Environment Management: `python-dotenv`

## Project Structure

```text
SmartClinic AI/
|-- config/                 # Django project configuration
|-- hospital/               # Main application logic
|-- static/                 # Static assets
|-- templates/              # Shared templates
|-- manage.py               # Django management entry point
|-- pyproject.toml          # Project dependencies and metadata
|-- README.md               # Project documentation
```

## Installation

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd SmartClinic-AI
```

### 2. Install uv

If you don't have uv installed:

```bash
pip install uv
```

Alternatively, follow the official uv installation instructions for your operating system.

### 3. Install project dependencies

Sync all dependencies defined in `pyproject.toml`:

```bash
uv sync
```

### 4. Configure environment variables

Create a `.env` file in the project root and add your Django and Gemini settings:

```env
DJANGO_SECRET_KEY=change-me
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost
GEMINI_API_KEY=your_google_api_key
GEMINI_MODEL=gemini-3-flash-preview
```

### 5. Create and apply migrations

Generate migration files and apply them to the database:

```bash
uv run python manage.py makemigrations
uv run python manage.py migrate
```

### 6. Create a superuser

```bash
uv run python manage.py createsuperuser
```

### 7. Run the development server

```bash
uv run python manage.py runserver
```

Open your browser and navigate to:

```text
http://127.0.0.1:8000/
```


## How It Works

When a patient books an appointment, the system stores the appointment details and sends the visit reason to the Gemini model. The generated response is saved as an AI prediction record and later displayed to the assigned doctor as a preliminary diagnosis suggestion.

## Main Models

- `Department`: Stores hospital department information
- `Doctor`: Stores doctor details and department assignment
- `Patient`: Stores patient profile and linked user account
- `Appointment`: Represents a scheduled doctor-patient visit
- `AIPrediction`: Stores AI diagnosis output and related metadata

## Notes

- The project currently uses SQLite for development.
- AI prediction depends on a valid Google API key.
- Debug mode is enabled in the current configuration and should be disabled before production deployment.

## Future Improvements

- Email notifications for appointment updates
- Appointment filtering and search
- Medical record history for patients
- Analytics and reporting for admins
- Deployment-ready production settings

## License

This project is intended for educational and demonstration purposes.
