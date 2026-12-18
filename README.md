# RemindMe

RemindMe is a personal Django application that sends email reminders
using Gmail.

## Requirements

-   Python
-   Gmail account
-   Gmail App Password

## Setup Instructions

### 1. Open the project folder

Open PowerShell in the project directory:

``` powershell
cd E:\RemindMe
```

### 2. Create and activate a virtual environment

``` powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

``` powershell
pip install -r requirements.txt
```

### 4. Create the `.env` file

Create a file named `.env` in the same folder as `manage.py`.

You can create it using:

``` powershell
notepad .env
```

Add your Gmail details:

``` env
EMAIL_HOST_USER=your_gmail_address@gmail.com
EMAIL_HOST_PASSWORD=your_google_app_password
```

Replace the example values with your own Gmail address and Google App
Password.

**How to get a Google App Password:** 1. Enable 2-Step Verification on
your Google Account. 2. Open your Google Account security settings. 3.
Create an App Password. 4. Copy the generated password into `.env`
without spaces.

**Important:** Never upload `.env` to GitHub or share your App Password.
The `.env` file is intentionally excluded from the repository.

### 5. Apply database migrations

``` powershell
python manage.py migrate
```

If this is a fresh database and you do not have a login account yet,
create one:

``` powershell
python manage.py createsuperuser
```

### 6. Check the project

``` powershell
python manage.py check
```

### 7. Run the website

Open a PowerShell window and run:

``` powershell
python manage.py runserver
```

Open the application in your browser:

``` text
http://127.0.0.1:8000/
```

### 8. Run the reminder scheduler

Keep the website running. Open a second PowerShell window, go to the
project folder, activate the virtual environment, and run:

``` powershell
cd E:\RemindMe
.\venv\Scripts\Activate.ps1
python manage.py runapscheduler
```

The scheduler checks for due reminders every 30 seconds. Keep this
window running so reminders can be sent.

## Running RemindMe Later

Whenever you want to use the application, start both processes:

**Terminal 1 --- Django website**

``` powershell
cd E:\RemindMe
.\venv\Scripts\Activate.ps1
python manage.py runserver
```

**Terminal 2 --- Reminder scheduler**

``` powershell
cd E:\RemindMe
.\venv\Scripts\Activate.ps1
python manage.py runapscheduler
```

Then open `http://127.0.0.1:8000/`.

## Important Notes

-   The `.env` file must be in the project root, beside `manage.py`.
-   Do not upload `.env`, Gmail credentials, or your personal SQLite
    database to GitHub.
-   The website and scheduler must both be running for scheduled emails
    to be sent.
-   Back up `db.sqlite3` because it contains your reminders and account
    data.
