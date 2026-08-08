# BHUMI EAIMS
### Bhumi Enterprise Asset & Inventory Management System

A production-ready, offline/LAN-capable ERP-grade platform built for
**BHUMI ENTECH EQUIPMENTS PVT. LTD.** for enterprise-wide inventory, asset,
and stock-movement management.

> **Made By** Rudraksha Sharma
> +91 7302609709 · rudraksha.aiml@gmail.com

---

## 1. Tech Stack

| Layer            | Technology                                    |
|------------------|-----------------------------------------------|
| Backend          | Python 3.13+, Django 5.x, Django REST Framework|
| Database         | PostgreSQL                                    |
| Frontend         | Bootstrap 5, HTMX, Alpine (optional), Chart.js|
| Auth             | Custom AbstractUser + Session + JWT (SimpleJWT)|
| Images / PDFs    | Pillow, ReportLab, OpenPyXL, qrcode, python-barcode |
| Config           | python-decouple                               |
| Deployment       | Windows Server + Waitress + Whitenoise        |

---

## 2. Modules

* accounts · dashboard · inventory · transactions · categories · suppliers
* department · warehouse · requestsystem · notifications · reports · audit
* settingsapp · common (shared base models, mixins, choices)

---

## 3. Local / LAN Setup

### 3.1 Prerequisites
* Python 3.13 or newer
* PostgreSQL 14+ (running on Windows Server or locally)
* Optional: `pg_dump` on PATH (for the built-in backup feature)

### 3.2 Install
```bash
git clone <this-repo>
cd bhumi_eaims

python -m venv .venv
.venv\Scripts\activate           # Windows
# source .venv/bin/activate        # Linux / macOS

pip install -r requirements.txt
```

### 3.3 Configure environment
```bash
copy .env.example .env            # Windows
# cp .env.example .env             # Linux
```
Edit `.env` and set at least:
* `SECRET_KEY`
* `DB_NAME` / `DB_USER` / `DB_PASSWORD` / `DB_HOST` / `DB_PORT`
* `ALLOWED_HOSTS` (add the server LAN IP, e.g. `192.168.1.10`)

### 3.4 Create the database
```sql
CREATE DATABASE bhumi_eaims;
CREATE USER bhumi_user WITH ENCRYPTED PASSWORD 'strong-password';
GRANT ALL PRIVILEGES ON DATABASE bhumi_eaims TO bhumi_user;
```

### 3.5 Migrate and seed demo data
```bash
python manage.py makemigrations
python manage.py migrate
python manage.py seed_demo_data      # creates demo users, warehouses, items
python manage.py createsuperuser     # optional additional admin
python manage.py collectstatic --noinput
```

### 3.6 Run
Development:
```bash
python manage.py runserver 0.0.0.0:8000
```

Production (Windows Server, on the office LAN):
```bash
python run_waitress.py
# Or set EAIMS_HOST / EAIMS_PORT / EAIMS_THREADS environment variables first.
```

Open in a browser on any office PC: `http://<server-lan-ip>:8000/`

---

## 4. Demo Accounts (seed_demo_data)

| Role           | Username        | Password           |
|----------------|-----------------|--------------------|
| Super Admin    | `admin`         | `Admin123!@#`      |
| Store Manager  | `store_manager` | `Manager123!@#`    |
| Engineer       | `engineer`      | `Engineer123!@#`   |
| Management     | `management`    | `Manage123!@#`     |

---

## 5. Feature Overview

* **RBAC** with 4 roles: Super Admin, Store Manager, Engineer, Management
* **Custom User Model** with UUID PK, employee ID, department, designation
* **Inventory Master** with UUIDs, images, invoices, manuals, warranty docs,
  auto-generated Barcode (Code 128) + QR codes, printable labels
* **Stock Ledger** — Goods Received, Issue, Return, Transfer, Adjustment,
  Damage, Lost, Disposed, Scrap; every movement stored immutably.
* **Request / Approval Workflow** — engineer request → manager approves /
  rejects → issue → return, with priority, purpose, return dates, damage
  reports.
* **Notifications Center** for managers (new request, low / critical stock)
  and engineers (approved, rejected, return due).
* **Purchase Recommendations** when an item isn't in stock.
* **Reports** (PDF + Excel): Inventory master, Low / Critical / Dead / Fast /
  Slow stock, Issues, Returns, Department usage, Supplier list, All
  transactions.
* **Dashboard** with KPIs (total items, low, critical, out of stock, today's
  issues / returns, pending requests, inventory value) and 30-day trend + doughnut charts.
* **Global Search** across name, code, serial, part number, barcode.
* **Audit Log** — every mutating request is recorded with user, IP, agent, method, path.
* **DB Backup** — one-click `pg_dump` from the UI (Super Admin only).
* **REST APIs** — `/api/v1/…` for future mobile app integration
  (JWT auth via `/api/v1/auth/token/`).

---

## 6. Project Layout

```
bhumi_eaims/
├── config/               # Django project settings & URLs
├── common/               # BaseModel, mixins, choices, utils, RBAC helpers
├── accounts/             # Custom user, JWT, HTML auth, user CRUD
├── dashboard/
├── inventory/            # Items, images, documents, barcodes, QR
├── transactions/         # Stock ledger + services
├── categories/           # Category & Subcategory
├── suppliers/
├── warehouse/
├── department/
├── requestsystem/        # Request / Approve / Issue / Return lifecycle
├── notifications/        # In-app notification center
├── reports/              # PDF / Excel exports (ReportLab + OpenPyXL)
├── audit/                # Immutable audit trail + middleware
├── settingsapp/          # DB backup, environment info
├── templates/            # Enterprise Bootstrap 5 UI (with corporate watermark)
├── static/               # CSS + JS + brand assets
├── media/                # Uploaded images / documents
├── logs/                 # Rotating log files
└── backups/              # pg_dump output
```

---

## 7. Security

* Custom User model with strict password validators (min-length 8, common-password check)
* CSRF, XSS, SQL-injection all handled by Django ORM & middleware
* Session expires on browser close, 1-hour idle expiry
* Cookies flagged Secure in production (DEBUG=False)
* SameSite protection, X-Frame-Options SAMEORIGIN
* Every mutating request appended to the audit trail

---

## 8. Future-Ready

* REST API surface for a future Flutter/React-Native mobile app
* Barcode / QR codes ready for hardware scanners
* Purchase Recommendations lay groundwork for AI-driven reorder prediction
* Modular architecture — new modules (RFID, IoT feeds) plug in cleanly

---

## 9. Credits

Developed by **Rudraksha Sharma**
📞 +91 7302609709 · ✉ rudraksha.aiml@gmail.com

© BHUMI ENTECH EQUIPMENTS PVT. LTD. – All Rights Reserved.
