
# SENTINEL-X Security Controls

**Project:** SENTINEL-X  
**Document:** Security Controls  
**Status:** Implemented controls and documented limitations  
**Version:** 1.0

---

## 1. Introduction

SENTINEL-X is a cybersecurity and digital-forensics prototype designed to demonstrate security monitoring, authenticated alert exchange, access control, and integrity verification.

This document describes the security controls implemented in the current Ubuntu and Windows Server laboratory environment.

The controls are intended for development and educational evaluation. They do not constitute independent security certification or production approval.

## 2. Authentication and Password Security

The Ubuntu backend implements:

- User authentication through a FastAPI API.
- Argon2 password hashing.
- JWT-based authentication.
- HS256 token signing.
- Configurable access-token expiration.
- Account lockout following repeated failed login attempts.

The current account lockout policy is five failed login attempts, followed by a 15-minute lockout.

Passwords are not stored as plaintext.

## 3. Role-Based Access Control

SENTINEL-X implements five application roles:

| Role | Intended access |
|---|---|
| viewer | Read-only access |
| analyst | Security analysis |
| investigator | Investigation workflows |
| admin | Administrative operations |
| super_admin | Elevated platform administration |

Role-based authorization restricts access to protected application functions.

The principle of least privilege guides the intended permission model.

## 4. Login Monitoring and Rate Limiting

SlowAPI provides request rate limiting for login operations.

The backend records security-related events, including:

- LOGIN_FAILED
- LOGIN_LOCKED
- ACCOUNT_LOCKED
- SUSPICIOUS_REPEATED_FAILURES
- SUSPICIOUS_NEW_IP
- SUSPICIOUS_RAPID_IP_CHANGE

These events support security monitoring and investigation.

Rate limiting and account lockout help reduce automated password-guessing attempts.

## 5. Audit Logging and Integrity Verification

SENTINEL-X maintains an audit log using a SHA-256 hash-chain mechanism.

Each audit record contains:

- A reference to the previous record hash.
- A hash representing the current event.
- Event metadata and timestamps.

The backend verifies the chain to identify unexpected changes to recorded events.

A PostgreSQL advisory transaction lock helps coordinate concurrent audit-record creation.

The application database role has SELECT and INSERT permissions on the audit log table, without direct UPDATE or DELETE permissions.

An automated Ubuntu monitoring script checks the audit chain every five minutes.

### Important limitation

A hash chain can detect changes that do not have matching recomputed hashes. However, a privileged attacker who can rewrite the database and recompute the chain may evade this control.

Independent external checkpoints and stronger tamper-evident storage are future improvements.

## 6. Ubuntu-to-Windows Authenticated Alert Exchange

The Ubuntu backend sends security alerts to a separate Windows Server receiver.

Implemented protections include:

- HTTPS using a TLS certificate.
- HMAC-SHA256 request authentication.
- Timestamp validation.
- Nonce-based replay protection.
- Source IP allowlisting.
- Request body size restrictions.
- Persistent alert storage.

The receiver validates requests before accepting and storing alerts.

The Ubuntu-to-Windows receiver listens on TCP port 8443.

## 7. Windows Alert Storage and Integrity

The Windows receiver uses SQLite for persistent alert storage.

The database contains:

- Received alert records.
- Used nonces.
- Alert timestamps and source addresses.
- Previous record hashes.
- Current record hashes.

Alert storage and nonce registration are performed within a database transaction.

A SHA-256 hash chain links stored alert records and supports integrity verification.

A duplicate nonce is rejected to prevent replay of an already accepted request.

## 8. Windows Integrity Monitoring

The Windows Integrity Monitor periodically verifies the alert hash chain.

It tracks integrity states and records events such as:

- INTEGRITY_CHECK_OK
- INTEGRITY_FAILURE
- INTEGRITY_FAILURE_STILL_ACTIVE
- INTEGRITY_RECOVERED

Windows Task Scheduler runs the monitor at five-minute intervals.

The monitor also maintains a local log and state file.

## 9. Windows-to-Ubuntu Integrity Notifications

SENTINEL-X implements a reverse notification channel from Windows to Ubuntu.

This allows the Windows Integrity Monitor to report integrity failures and recovery events to the Ubuntu backend.

Implemented protections include:

- HTTPS certificate validation.
- Separate HMAC-SHA256 credentials.
- Timestamp validation.
- Nonce-based replay protection.
- Source IP validation.
- Request size restrictions.
- Persistent notification storage.
- Audit logging for failure and recovery events.
- A persistent notification queue for retrying unsuccessful deliveries.

The Ubuntu notification endpoint is:

`POST /api/v1/integrity-notifications/windows`

The Windows-to-Ubuntu notification receiver uses TCP port 8444.

## 10. Network and Credential Protection

The laboratory environment uses separate Ubuntu and Windows Server virtual machines.

Implemented network protections include:

- A Windows Firewall inbound rule restricted to the Ubuntu source IP.
- TLS-protected communication between the two systems.
- Separate credentials for each communication direction.
- Restricted file permissions for Ubuntu credentials.
- Restricted Windows access to private keys and HMAC credentials.

Private keys, credentials, database files, and local environment configuration are excluded from the public GitHub repository.

## 11. Automated Monitoring

The Ubuntu audit-integrity monitor and Windows integrity monitor operate independently.

Both are configured for five-minute monitoring intervals.

The Ubuntu monitor checks its PostgreSQL audit chain and sends external alerts when integrity failures occur.

The Windows monitor checks its SQLite alert chain and sends authenticated notifications to Ubuntu when integrity state changes.

## 12. Security Testing Summary

The following laboratory tests have been completed:

| Test | Observed result |
|---|---|
| Valid Ubuntu-to-Windows alert | Accepted |
| Invalid HMAC signature | Rejected |
| Duplicate alert nonce | Rejected |
| SQLite alert storage | Successful |
| Alert hash-chain verification | Successful |
| Simulated alert-record tampering | Detected |
| Valid Windows-to-Ubuntu notification | Accepted |
| Duplicate reverse-channel nonce | Rejected |
| Invalid reverse-channel signature | Rejected |
| Oversized reverse-channel request | Rejected |
| Ubuntu audit-chain verification | Successful |
| Windows integrity monitoring | Successful |

Synthetic failure and recovery events were used for integration testing. They should not be interpreted as evidence of an actual security incident.

## 13. Known Limitations and Future Improvements

The current prototype has important limitations.

Planned improvements include:

- Multi-factor authentication.
- Stronger session and refresh-token management.
- External signed integrity checkpoints.
- Centralized secrets management.
- Certificate lifecycle and rotation automation.
- Stronger API rate limiting across all sensitive endpoints.
- Automated security testing and dependency scanning.
- Containerization and hardened deployment.
- Centralized security monitoring and alert correlation.
- Independent penetration testing.
- Formal privacy, compliance, and security assessments.

## 14. Responsible Use

SENTINEL-X is a development and educational cybersecurity prototype.

Testing should use synthetic data or systems for which explicit authorization has been obtained.

Security alerts and automated risk indicators must support human review rather than independently establish criminal activity or wrongdoing.

No live financial, personal, or law-enforcement records should be integrated without appropriate authorization, privacy safeguards, and legal review.

---

**SENTINEL-X**  
*Securing Financial Systems. Detecting Digital Crimes. Protecting Lives.*
