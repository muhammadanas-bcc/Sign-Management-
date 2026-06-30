# SquareCoil ERP

A full-featured web ERP system for sign manufacturing companies.  
Built with **Django 4.2 + PostgreSQL/SQLite** — no Docker, no complex setup.

---

## 🚀 Quick Start (Local Development)

### Mac / Linux
```bash
bash run_local.sh
```
Then open **http://localhost:8000** in your browser.

### Windows
Double-click **`run_local.bat`** — or right-click → *Run as Administrator* if you hit permission issues.  
Then open **http://localhost:8000** in your browser.

**That's it.** The script will:
1. Check your Python version (3.10+ required)
2. Create a virtual environment in `.venv/`
3. Install all Python packages from `requirements.txt`
4. Create a `.env` config file (SQLite by default – no database server needed)
5. Run `makemigrations` + `migrate` automatically
6. Create a default admin account
7. Start the development server

---

## 🔑 Default Login

| Field    | Value         |
|----------|---------------|
| Username | `admin`       |
| Password | `admin123`    |
| Role     | Boss (Owner)  |

---

## 📋 Requirements

| Requirement | Version |
|-------------|---------|
| Python      | 3.10 +  |
| pip         | Any recent |
| OS          | Windows 10+, macOS 12+, Linux |

No PostgreSQL needed for local development — **SQLite is used automatically**.

---

## 🗂 Project Structure

```
squarecoil/
├── apps/
│   ├── accounts/       # Users & roles (RBAC)
│   ├── leads/          # Lead management & follow-ups
│   ├── customers/      # Customer profiles & site inspections
│   ├── estimates/      # Estimate builder with inline items
│   ├── jobs/           # Job tracking & status workflow
│   ├── production/     # Production stage tracking & photos
│   ├── inventory/      # Material inventory & stock transactions
│   ├── installation/   # Installation scheduling
│   ├── finance/        # Invoices & payment recording
│   ├── pricing/        # Sign types & pricing rules
│   ├── reports/        # Business analytics dashboard
│   ├── notifications/  # In-app notifications & activity log
│   ├── dashboard/      # Role-based dashboard dispatcher
│   └── core/           # Shared mixins & context processors
├── templates/          # All HTML templates
├── static/             # CSS, JS
├── requirements.txt    # Python dependencies
├── run_local.sh        # One-command launcher (Mac/Linux)
├── run_local.bat       # One-command launcher (Windows)
├── start.sh            # Server startup (also used by Replit)
└── .env.example        # Config template
```

---

## 👥 User Roles

| Role | Access |
|------|--------|
| **Boss (Owner)** | Full access to everything |
| **Project Manager** | Jobs, production, installation, reports |
| **Sales** | Leads, customers, estimates |
| **Production** | Production tasks & inventory |
| **Installation** | Installation schedules |
| **Finance** | Invoices, payments, financial reports |
| **Admin** | User management & system settings |

---

## 🔧 Configuration (`.env`)

Copy `.env.example` → `.env` and adjust:

```env
# Required in production – any long random string
SESSION_SECRET=your-secret-key-here

# Set to False in production
DEBUG=True

# Optional: use PostgreSQL instead of SQLite
# DATABASE_URL=postgresql://user:password@localhost:5432/squarecoil

# Server port (default 8000)
# PORT=8000
```

---

## 🗄 Using PostgreSQL (optional)

Install PostgreSQL, create a database, then set in `.env`:

```env
DATABASE_URL=postgresql://myuser:mypassword@localhost:5432/squarecoil
```

Migrations run automatically on next start.

---

## 🏭 Business Workflow

```
Lead → Convert → Customer → Estimate → Approve → Job
                                                   ↓
                                              Production
                                                   ↓
                                            Installation
                                                   ↓
                                           Invoice → Payment
```

---

## 🛑 Stop the Server

Press **Ctrl+C** in the terminal window.

---

## 🔄 Updating

Pull the latest code, then just run `run_local.sh` / `run_local.bat` again.  
Migrations and dependency installs happen automatically.
