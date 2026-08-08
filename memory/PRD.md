# BHUMI EAIMS – Product Requirements Document

**Client:** BHUMI ENTECH EQUIPMENTS PVT. LTD.
**Developer:** Rudraksha Sharma · +91 7302609709 · rudraksha.aiml@gmail.com
**Delivered:** 20 Feb 2026 (initial cut)

## 1. Original Problem Statement
Build a complete, enterprise-grade offline-capable Inventory & Asset
Management System (ERP-style) running on Windows Server + PostgreSQL,
accessible over LAN by multiple employees. Full stack: Django 6 + DRF +
Bootstrap 5 + HTMX. Modular apps, RBAC, images, docs, barcode / QR,
reports (PDF & Excel), audit trail, engineer request workflow, dashboard.

## 2. Architecture Delivered
* Django 5.x + DRF + SimpleJWT (JWT for future mobile app)
* PostgreSQL 14+ via psycopg 3 (SQLite tested for env-agnostic checks)
* Custom AbstractUser (UUID PK, employee_id, department, designation, role)
* Waitress WSGI server for Windows LAN deployment
* Whitenoise for static file serving
* ReportLab (PDF), OpenPyXL (Excel), qrcode + python-barcode
* Bootstrap 5 · HTMX · Chart.js · Bootstrap Icons

## 3. Modules Implemented
- [x] common – BaseModel, mixins, choices, RBAC helpers
- [x] accounts – custom user, JWT/HTML auth, profile, user CRUD
- [x] department, warehouse, categories, suppliers – master data CRUD
- [x] inventory – items with images, docs, barcode, QR, printable labels
- [x] transactions – atomic stock movement service + ledger
- [x] requestsystem – request → approve/reject → issue → return workflow
- [x] notifications – in-app notification bus (managers + engineers)
- [x] audit – append-only middleware-driven audit log
- [x] reports – 11 PDF/Excel exports
- [x] dashboard – 8 KPIs, 30-day trend chart, department doughnut, recent lists
- [x] settingsapp – DB backup via pg_dump, environment info

## 4. Personas
1. **Super Admin** – total control, user mgmt, audit, backup
2. **Store Manager** – inventory, suppliers, categories, warehouses,
   approve/reject requests, issue/return, transactions, reports
3. **Engineer** – view inventory, submit requests, purchase recommendations
4. **Management** – dashboards, reports (read-only)

## 5. Verified Functionality (end-to-end)
* HTML login (session) redirects Super Admin → Dashboard
* JWT login endpoint returns access+refresh tokens
* All navigation routes (Dashboard, Inventory, Requests, Transactions,
  Reports, Users, Audit, Settings) return HTTP 200
* Engineer creates request via `POST /api/v1/requests/` (auto-fills requester)
* Store Manager approves + issues → stock is reserved + decremented,
  `StockTransaction` row written by the atomic service function
* PDF and Excel reports generate correctly (verified with `curl` – 3 KB PDF,
  5 KB XLSX for Inventory Master, both with correct Content-Type)
* Footer "Made By Rudraksha Sharma · +91 7302609709 · rudraksha.aiml@gmail.com"
  appears on every authenticated page
* Bhumi logo watermark rendered behind dashboard content at 5% opacity

## 6. Environment Notes
* BHUMI EAIMS is a Django + PostgreSQL application that can be deployed
  on Windows Server, Linux, or Docker environments. The Django project lives at
  `/bhumi_eaims/` and is ready for deployment as documented in the README.
* The application is built with Django (backend), Bootstrap + JavaScript (frontend),
  and PostgreSQL (production database). SQLite is available for local development testing.
* All checks/tests were run against SQLite for development validation
  (`DB_ENGINE=django.db.backends.sqlite3`). The code targets PostgreSQL in production.

## 7. Backlog / P1 (future iterations)
* Full-text search index (Postgres `search_vector`)
* WebSocket-based live notifications
* Multi-tenancy across sister companies
* RFID / hardware barcode-scanner integration
* Demand forecasting (statistical + ML) for reorder suggestions
* Native mobile app consuming the existing REST APIs

## 8. Deployment
See `/app/bhumi_eaims/README.md` sections 3–6.
