# Skill Exchange Platform

A simple Django app for connecting learners and teachers through skill exchange.

## Features

- User signup and login
- Profile creation with offered and wanted skills
- Search users by skills
- Send and accept exchange requests
- Chat on accepted requests
- Book learning sessions
- Leave ratings and feedback

## Setup

1. Create a Python virtual environment:

```powershell
python -m venv venv
.\\venv\\Scripts\\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Apply database migrations:

```powershell
python manage.py migrate
```

4. Start the development server:

```powershell
python manage.py runserver
```

5. Open http://127.0.0.1:8000/ in your browser.

## Notes

- To create an admin user, run `python manage.py createsuperuser`.
- The app uses SQLite and a simple HTML/CSS frontend for easy setup.
