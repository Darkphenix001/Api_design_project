# Api_design_project
micro_services  using fastapi
# PermitDesk — Microservices Permit & Inspection Platform

PermitDesk is a backend microservices platform built to manage construction and ecotourism permit workflows—from user registration and fee calculation to document verification, site inspection scheduling, and final permit approval.

---

## Architecture Overview

The system uses a **microservices architecture** paired with a **database-per-service** pattern on **MongoDB Atlas**. Each service runs independently on its own local port using **FastAPI** and **Uvicorn**, communicates over **RESTful HTTP/JSON APIs**, and stores its data in its own isolated MongoDB database via **PyMongo**:

| Service | Port | Dedicated Database | Responsibility |
| :--- | :--- | :--- | :--- |
| **Application Service** | `8001` | `permitdesk_applications` | Manages permit submissions, document verification (`SUBMITTED` → `VERIFIED`), inspection scheduling (`INSPECTION_SCHEDULED`), and final permit decisions (`APPROVED` / `REJECTED`). |
| **Fee Service** | `8002` | `permitdesk_fees` | Provides tariff schedules and calculates permit fees in FCFA based on floor area and permit tier. |
| **Inspection Service** | `8003` | `permitdesk_inspections` | Tracks scheduled site inspections, assigned inspectors, and inspection completion reports. |
| **Identity Service** | `8004` | `permitdesk_identity` | Registers users (applicants, engineers, and inspectors), lists accounts, and verifies user roles. |

---

## What Has Been Built & Validated So Far

1. **Cloud Persistence Migration (`JSON` → `MongoDB Atlas`)**
   * Refactored all four storage layers (`store.py`) from local JSON files to **MongoDB Atlas** using **PyMongo**.
   * Enforced **database-per-service isolation** so each microservice reads and writes exclusively to its own database.
   * Configured environment-based credentials (`MONGODB_URI` and per-service database names) via **`python-dotenv`** (`.env`), keeping sensitive connection strings out of version control with `.gitignore`.

2. **End-to-End (E2E) Workflow Validation**
   * Verified the complete permit lifecycle across all four running services (`8001`–`8004`):
     1. Registering an inspector in **Identity (`8004`)**
     2. Calculating permit tariffs in **Fees (`8002`)**
     3. Submitting an application and verifying required documents in **Applications (`8001`)**
     4. Scheduling and completing a site inspection in **Inspections (`8003`)**
     5. Recording the final permit approval decision in **Applications (`8001`)**
   * Confirmed directly in MongoDB Atlas that records are written to their respective isolated databases (`permitdesk_identity`, `permitdesk_fees`, `permitdesk_applications`, `permitdesk_inspections`).

3. **Automated Testing Suite (`pytest`)**
   * Configured an isolated test environment in `tests/conftest.py` pointing all services to dedicated `*_test` databases (`permitdesk_*_test`) with automatic collection cleanup so tests never touch production data.
   * Optimized database connections using a session-scoped `MongoClient` for fast, reliable test runs.
   * All **13 automated unit and integration tests** pass (`test_applications.py`, `test_fees.py`, `test_identity.py`, `test_inspections.py`, and `test_intergration.py`).

---

## Next Step

* **Web Frontend:** Build a browser client connected to ports `8001`–`8004` (with FastAPI **CORS middleware** enabled) to manage users, calculate fees, review applications, and complete inspections from a single dashboard.
