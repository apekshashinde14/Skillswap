# SkillSwap – Student Skill Exchange Platform

SkillSwap is a web-based platform that helps students exchange skills and learn from one another through peer-to-peer collaboration, without monetary transactions.

## Features

- Student registration and login
- Student profile management
- Add, update, delete, and search skills
- Send and manage skill-exchange requests
- Accept or reject exchange requests
- Arrange online or offline exchange sessions
- Track exchange progress
- Submit and view feedback, ratings, and reviews

## Technology Stack

- **Frontend:** HTML, CSS
- **Backend:** Python, Flask
- **Database:** MySQL
- **Security:** Password hashing, session management, and CSRF protection

## Project Structure

```text
Skillswap/
├── backend/
│   ├── app.py
│   ├── database.py
│   ├── static/
│   │   └── style.css
│   └── templates/
│       ├── add_skill.html
│       ├── base.html
│       ├── dashboard.html
│       ├── delete_skill.html
│       ├── exchange_details.html
│       ├── home.html
│       ├── login.html
│       ├── my_feedback.html
│       ├── profile.html
│       ├── received_requests.html
│       ├── register.html
│       ├── search_skills.html
│       ├── send_request.html
│       ├── sent_requests.html
│       ├── skills.html
│       └── update_skill.html
├── requirements.txt
├── README.md
├── .gitignore
└── .env                 # Local configuration; do not commit
```

`test_session.py` is a testing utility and is not part of the application structure shown above.

## Prerequisites

- Python installed
- MySQL Server installed and running
- A MySQL database named `skillswap`
- The SkillSwap database tables created in MySQL

> The supplied project archive does not include a database export (`.sql`) file. The database and its tables must be created separately before running the application.

## Setup and Run

1. Clone or download this repository and open the project folder (`Skillswap`) in a terminal.

2. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   ```

   On Windows:

   ```bash
   .venv\Scripts\activate
   ```

3. Install the required Python packages from the project root:

   ```bash
   pip install -r requirements.txt
   ```

4. Create a `.env` file in the project root (the same folder as `README.md`) with these variables:

   ```env
   SECRET_KEY=replace_with_a_long_random_secret
   DB_PASSWORD=your_mysql_root_password
   ```

   Use your own MySQL password. Do not upload `.env` or share its contents publicly.

5. Make sure MySQL is running and the `skillswap` database and required tables have been created.

6. Start the application from the `backend` directory:

   ```bash
   cd backend
   python app.py
   ```

7. Open the following address in your browser:

   `http://127.0.0.1:5000/`

## Project Objective

The objective of SkillSwap is to encourage collaborative learning by allowing students to teach skills they know and learn skills offered by other students.

## Future Scope

- Real-time messaging between students
- Notifications for exchange requests
- Video-call integration
- Skill recommendations

## Author

**Apeksha Shinde**  
MCA Student, K. K. Wagh College, Nashik
