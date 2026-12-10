# SENTINEL-X

### Global Financial Cybersecurity, Fraud Intelligence & National Security Collaboration Platform

**Tagline:** Securing Financial Systems. Detecting Digital Crimes. Protecting Lives.

SENTINEL-X is an actively developed cybersecurity platform prototype focused on secure financial-system operations, security monitoring, audit integrity and authenticated cross-system security notifications.

The project aims to provide a foundation for collaboration between authorised financial institutions, cybersecurity teams and government organisations.

> **Project status:** Active development — backend security and integrity-monitoring prototype. This is not a production-certified financial or law-enforcement platform.

## 1. Project objectives

SENTINEL-X aims to develop capabilities for:

- Financial fraud intelligence and anomaly detection.
- Cybersecurity incident reporting and investigation.
- Security operations monitoring.
- Digital evidence integrity and chain-of-custody support.
- Secure collaboration between authorised organisations.
- Identity and access management with least-privilege controls.

## 2. Current implementation

The following capabilities have been implemented in the current backend prototype.

| Component | Current implementation |
|---|---|
| Authentication | JWT-based authentication and Argon2 password hashing |
| Access control | Role-based access control |
| User administration | Administrative user and role management |
| Login protection | Failed-login monitoring, rate limiting and account lockout |
| Audit logging | PostgreSQL-backed audit event records |
| Audit integrity | SHA-256 hash-chain verification |
| Audit monitoring | Automated integrity checks on Ubuntu |
| External alert delivery | Authenticated Ubuntu-to-Windows notifications |
| Windows alert receiver | FastAPI HTTPS receiver with HMAC authentication |
| Replay protection | Persistent SQLite nonce storage |
| Alert integrity | SHA-256 hash chain for received alerts |
| Windows monitoring | Scheduled integrity verification |
| Reverse notifications | Authenticated Windows-to-Ubuntu integrity notifications |

The Windows integration has been tested using synthetic alerts and controlled integrity-failure simulations.

## 3. Architecture

The current prototype uses two virtual machines for security monitoring and cross-system notification testing.

```mermaid
flowchart LR
    A[Ubuntu SENTINEL-X Backend]
    B[(PostgreSQL Database)]
    C[Audit Integrity Monitor]
    D[HTTPS and HMAC Notification]
    E[Windows Alert Receiver]
    F[(SQLite Alert Storage)]
    G[Windows Integrity Monitor]
    H[Authenticated Reverse Notification]

    A --> B
    C --> B
    C --> D
    D --> E
    E --> F
    G --> F
    G --> H
    H --> A
```

### Main components

**Ubuntu backend**
- FastAPI application.
- PostgreSQL database.
- Authentication and access control.
- Audit logging and integrity verification.
- External alert delivery.

**Windows monitoring environment**
- HTTPS alert receiver.
- HMAC request authentication.
- Persistent replay protection.
- SQLite alert storage.
- Alert hash-chain verification.
- Scheduled integrity monitoring.

## 4. Technology stack

| Technology | Purpose |
|---|---|
| Python | Backend development |
| FastAPI | REST API |
| PostgreSQL | Main application database |
| SQLAlchemy | Database ORM |
| psycopg 3 | PostgreSQL connectivity |
| Pydantic Settings | Configuration management |
| JWT | Authentication tokens |
| Argon2 | Password hashing |
| SlowAPI | Request rate limiting |
| SQLite | Windows alert and replay-protection storage |
| HMAC-SHA256 | Message authentication |
| SHA-256 | Integrity verification |
| Uvicorn | ASGI application server |
| Ubuntu Linux | Backend environment |
| Windows Server | Independent alert receiver and monitor |
| VMware | Virtualised laboratory environment |

## 5. Repository structure

```text
SENTINEL-X/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── models/
│   │   └── schemas/
│   ├── scripts/
│   └── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## 6. Local development setup

### Prerequisites

- Python 3.12 or compatible version.
- PostgreSQL.
- Git.
- A Linux development environment is recommended.

### Clone the repository

```bash
git clone https://github.com/YOUR-GITHUB-USERNAME/SENTINEL-X.git
cd SENTINEL-X
```

### Create a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Install dependencies

```bash
pip install --upgrade pip
pip install -r backend/requirements.txt
```

### Configure environment variables

```bash
cp .env.example .env
```

Generate a strong application secret:

```bash
openssl rand -hex 32
```

Place the generated value in the local `.env` file as `SECRET_KEY`. Configure the PostgreSQL connection values and database password there as well.

Never commit `.env` or share real credentials.

### Prepare PostgreSQL

Create a PostgreSQL database and dedicated application user. Configure the database name, username and password to match your local `.env` settings.

Ensure the application database user has only the permissions required to run the application.

### Start the backend

```bash
cd backend
source ../.venv/bin/activate

python -m uvicorn app.main:app \
  --host 127.0.0.1 \
  --port 8000 \
  --reload
```

Open the interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

## 7. Security controls

The current prototype incorporates several security mechanisms:

- Password hashing using Argon2.
- JWT-based authentication.
- Role-based access control.
- Login rate limiting and failed-login monitoring.
- Account lockout after repeated failed login attempts.
- Append-oriented audit logging for the application database role.
- SHA-256 audit-chain verification.
- TLS certificate validation for external notifications.
- HMAC-SHA256 request authentication.
- Timestamp validation and nonce-based replay protection.
- Transactional alert storage.
- Independent Windows alert-integrity monitoring.

**Security limitation:** Hash chains help detect unauthorised changes, but an attacker with sufficient privileged access may be able to rewrite records and recompute an unkeyed chain. Independent protected checkpoints and stronger external integrity anchoring remain future improvements.

## 8. Planned development roadmap

The following are future development objectives, not claims of completed functionality.

1. Expand the backend API and automated testing.
2. Build the frontend dashboard.
3. Improve identity management and multi-factor authentication.
4. Develop synthetic-data financial fraud detection.
5. Integrate cloud security monitoring.
6. Expand digital forensics and evidence management.
7. Develop secure multi-organisation collaboration.
8. Introduce explainable AI-assisted security analytics.
9. Conduct security assessments and deployment testing.
10. Prepare technical documentation and deployment architecture.

## 9. Responsible use and data protection

SENTINEL-X is intended for authorised cybersecurity research, defensive monitoring and security operations.

- Use synthetic or appropriately authorised test data.
- Do not submit real customer financial records or personal information to an unapproved environment.
- Restrict access to sensitive investigation records.
- Apply appropriate privacy, retention and access-control requirements.
- Treat automated alerts and risk indicators as leads for qualified human review, not proof of wrongdoing.
- Obtain formal authorisation before connecting to institutional or government systems.

Relevant design and compliance reference points include the Nigeria Data Protection Act 2023, applicable CBN cybersecurity requirements, NIST Cybersecurity Framework 2.0, ISO/IEC 27001 and PCI DSS where applicable.

## 10. Project status and contribution

SENTINEL-X is under active development. Contributions, technical feedback and responsible security research collaboration are welcome.

Any deployment involving financial institutions or government systems requires additional security engineering, operational controls, privacy assessment, authorisation and independent security testing.

**SENTINEL-X**

*Securing Financial Systems. Detecting Digital Crimes. Protecting Lives.*
