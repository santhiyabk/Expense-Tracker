# 💰 Expense Tracker

A full-featured personal finance management web application built with **Python Flask** and **MySQL**. Track your income, expenses, budgets, and generate professional PDF/Excel reports — all from a clean, responsive dashboard.

---

## ✨ Features

- **User Authentication** — Secure registration & login with hashed passwords (Werkzeug PBKDF2-SHA256)
- **Dashboard** — At-a-glance summary cards, charts, and recent transactions
- **Income Management** — Log, edit, and delete income records with categories, payment methods, and notes
- **Expense Management** — Track expenses with categories, payment modes, receipt uploads, and notes
- **Budget Management** — Set monthly category budgets and visualise spending vs. budget in real time
- **Category Management** — Create custom income/expense categories with icons and colour codes
- **Reports** — Generate monthly reports exportable as **PDF** (ReportLab) or **Excel** (openpyxl)
- **Profile Management** — Update profile info and upload a profile photo
- **Settings** — Configure currency, date format, theme (light/dark), language, and alert preferences
- **Responsive UI** — Mobile-friendly design with light & dark theme support
- **Security** — Session-based auth, input validation & sanitisation, parameterised SQL queries

---

## 🛠️ Tech Stack

| Layer       | Technology                          |
|-------------|-------------------------------------|
| Backend     | Python 3.10+, Flask 3.0             |
| Database    | MySQL 8.0+, mysql-connector-python  |
| Auth        | Flask-Session, Werkzeug Security    |
| PDF Export  | ReportLab 4.1                       |
| Excel Export| openpyxl 3.1                        |
| Images      | Pillow 10.2                         |
| Config      | python-dotenv                       |
| Production  | Gunicorn 21.2                       |

---

## 📋 Prerequisites

- **Python** 3.10 or higher
- **MySQL** 8.0 or higher
- **pip** (Python package manager)
- **Git** (optional, for cloning)

---

## 🚀 Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/expense-tracker.git
cd expense-tracker
```

### 2. Create a Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Copy the example below into a `.env` file in the project root:

```dotenv
# Flask
FLASK_ENV=development
SECRET_KEY=your-very-strong-secret-key-change-me

# MySQL Database
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your_mysql_password
MYSQL_DATABASE=expense_tracker
```

### 5. Set Up the MySQL Database

```bash
# Log in to MySQL and run the setup script
mysql -u root -p < database.sql
```

This will:
- Create the `expense_tracker` database
- Create all tables with proper indexes and foreign keys
- Insert a sample admin user, 20 categories, 15 income records, 20 expense records, and 10 budget records

### 6. Run the Application

```bash
python app.py
```

The application will be available at **http://127.0.0.1:5000**

---

## 🔐 Default Login Credentials

| Field    | Value               |
|----------|---------------------|
| Email    | admin@expense.com   |
| Password | Admin@123           |

> **⚠️ Important:** Change the default password immediately after your first login in production.

---

## ⚙️ Environment Variables Reference

| Variable         | Description                              | Default             |
|------------------|------------------------------------------|---------------------|
| `FLASK_ENV`      | App environment (`development`/`production`) | `development`   |
| `SECRET_KEY`     | Flask secret key for sessions            | *random fallback*   |
| `MYSQL_HOST`     | MySQL server hostname                    | `localhost`         |
| `MYSQL_PORT`     | MySQL server port                        | `3306`              |
| `MYSQL_USER`     | MySQL username                           | `root`              |
| `MYSQL_PASSWORD` | MySQL password                           | *(empty)*           |
| `MYSQL_DATABASE` | MySQL database name                      | `expense_tracker`   |

---

## 📁 Project Structure

```
expense-tracker/
├── app.py                    # Application factory (create_app)
├── config.py                 # Config classes (Dev/Prod/Testing)
├── database.sql              # Full DB setup + seed data
├── requirements.txt          # Python dependencies
├── .env                      # Environment variables (create manually)
│
├── blueprints/               # Flask Blueprints (one per feature)
│   ├── auth.py               # Login, Register, Logout
│   ├── dashboard.py          # Dashboard overview
│   ├── income.py             # Income CRUD
│   ├── expense.py            # Expense CRUD
│   ├── categories.py         # Category CRUD
│   ├── budget.py             # Budget management
│   ├── reports.py            # PDF & Excel report generation
│   ├── profile.py            # Profile management
│   └── settings.py          # App settings
│
├── controllers/
│   ├── __init__.py
│   └── helpers.py            # login_required, format_currency, etc.
│
├── models/
│   └── __init__.py
│
├── utils/
│   ├── __init__.py
│   ├── db.py                 # DB connection pool & execute_query
│   ├── validators.py         # Input validation functions
│   └── export.py             # PDF & Excel report generators
│
├── static/
│   ├── css/                  # Stylesheets
│   ├── js/                   # JavaScript files
│   ├── uploads/
│   │   └── profile_photos/   # User profile photo uploads
│   └── exports/              # Generated report files
│
└── templates/
    ├── base.html             # Base layout template
    ├── errors/               # 404, 500, 403 pages
    ├── auth/                 # Login & Register pages
    ├── dashboard/            # Dashboard page
    ├── income/               # Income pages
    ├── expense/              # Expense pages
    ├── categories/           # Category pages
    ├── budget/               # Budget pages
    ├── reports/              # Reports page
    ├── profile/              # Profile page
    └── settings/             # Settings page
```

---

## 📊 Database Schema

```
users ──┬──< income       (user_id FK)
        ├──< expenses     (user_id FK)
        ├──< budgets      (user_id FK)
        ├──< settings     (user_id FK, 1:1)
        └──< categories   (user_id FK, nullable for global categories)

categories ──< income     (category_id FK, SET NULL on delete)
           ──< expenses   (category_id FK, SET NULL on delete)
           ──< budgets    (category_id FK, SET NULL on delete)
```

---

## 🧭 Usage Guide

1. **Register / Login** — Navigate to `/auth/register` to create an account or use the default admin credentials.
2. **Add Categories** — Go to **Categories** to create custom income and expense categories.
3. **Log Income** — Use the **Income** section to record your earnings with source, date, and category.
4. **Log Expenses** — Use the **Expenses** section to record spending with description, date, and category.
5. **Set Budgets** — Under **Budget**, set monthly spending limits per category.
6. **View Dashboard** — The **Dashboard** shows real-time summaries, charts, and recent activity.
7. **Generate Reports** — Go to **Reports**, select a month/year, and download a PDF or Excel report.
8. **Update Profile** — Upload a profile photo and update your personal information.
9. **Adjust Settings** — Change your currency, date format, theme (light/dark), and notification preferences.

---

## 🔒 Security Notes

- All passwords are hashed using **PBKDF2-SHA256** (Werkzeug).
- All database queries use **parameterised statements** to prevent SQL injection.
- User input is **validated and sanitised** via `utils/validators.py`.
- File uploads are restricted to image types and size-limited to **16 MB**.
- Sessions are signed with the `SECRET_KEY` and stored server-side via `Flask-Session`.
- In production, set `SESSION_COOKIE_SECURE = True` and serve over HTTPS.

---

## 🖥️ Running in Production

```bash
# Set environment to production
export FLASK_ENV=production

# Use Gunicorn with multiple workers
gunicorn -w 4 -b 0.0.0.0:8000 "app:create_app('production')"
```

---

## 📸 Screenshots

> Add your application screenshots in the `docs/screenshots/` directory and reference them here.

| Page        | Preview                              |
|-------------|--------------------------------------|
| Dashboard   | *(Add screenshot: dashboard.png)*    |
| Income      | *(Add screenshot: income.png)*       |
| Expenses    | *(Add screenshot: expenses.png)*     |
| Budget      | *(Add screenshot: budget.png)*       |
| Reports     | *(Add screenshot: reports.png)*      |

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

## 📞 Support

If you encounter any issues, please open a GitHub issue with:
- Your Python and MySQL versions
- The full error traceback
- Steps to reproduce the problem

---

*Built with ❤️ using Python Flask & MySQL*
