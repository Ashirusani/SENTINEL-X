# SENTINEL-X — Project Overview

## 1. Project Identity

**Project Name:** SENTINEL-X

**Full Name:** Global Financial Cybersecurity, Fraud Intelligence & National Security Collaboration Platform

**Tagline:** Securing Financial Systems. Detecting Digital Crimes. Protecting Lives.

**Project Category:** Cybersecurity Engineering, Financial Fraud Intelligence, Digital Forensics and Security Operations.

**Project Status:** Active Development — Backend Security Prototype.

## 2. Executive Summary

SENTINEL-X is a cybersecurity platform under development, designed to support financial fraud intelligence, cyber incident monitoring, digital evidence management and authorised collaboration between financial institutions and government security organisations.

The project aims to provide a secure technical foundation for collecting, protecting, analysing and sharing cybersecurity-related information.

Its long-term vision is to support organisations in identifying suspicious activities, managing security incidents, preserving digital evidence and coordinating authorised investigations.

The current implementation focuses on backend security engineering, identity and access management, audit integrity monitoring and authenticated communication between separate systems.

## 3. Problem Statement

Financial institutions and security organisations face challenges including:

- Increasingly sophisticated cybercrime and financial fraud.
- Account compromise and suspicious login activity.
- Fragmented incident reporting and investigation workflows.
- Difficulty maintaining trustworthy audit records.
- Risks associated with transferring security alerts between systems.
- The need for controlled access to sensitive investigative information.

SENTINEL-X explores how secure backend architecture and coordinated security monitoring can help address these challenges.

## 4. Project Objectives

The primary objectives are to:

1. Develop a secure cybersecurity platform using Python and FastAPI.
2. Implement authentication and role-based access control.
3. Monitor suspicious login activity and account security events.
4. Maintain verifiable audit records using cryptographic hash chaining.
5. Detect audit-integrity failures through automated monitoring.
6. Deliver authenticated security alerts between independent systems.
7. Establish a foundation for future financial fraud intelligence and digital forensics capabilities.

## 5. Intended Users

The long-term intended users include:

- Banks and financial institutions.
- Fintech companies and payment service providers.
- Authorised government security agencies.
- Cybersecurity operations teams.
- Digital forensic investigators.
- Relevant regulators and approved institutional partners.

Access to sensitive information would require appropriate legal authority, organisational approval and role-based permissions.

## 6. Current Implementation

The current backend prototype includes:

### 6.1 Authentication and Access Control

- User authentication.
- Argon2 password hashing.
- JWT-based authentication.
- Role-based access control.
- Administrative user management.
- Login rate limiting and account lockout.

### 6.2 Security Event Monitoring

- Failed login monitoring.
- Repeated authentication failure detection.
- New IP address alerts.
- Rapid IP change detection.
- Security alert investigation states.

### 6.3 Audit Integrity

- SHA-256 hash-chained audit records.
- Append-oriented database permissions for the application role.
- Audit-chain verification.
- Automated integrity monitoring.
- Recovery event recording.

### 6.4 External Alert Integration

A separate Windows Server receiver has been implemented and tested.

The Ubuntu backend sends authenticated alerts to Windows Server using:

- HTTPS with certificate validation.
- HMAC-SHA256 request authentication.
- Timestamp validation.
- Nonce-based replay protection.
- Persistent SQLite storage.
- Atomic alert and nonce transactions.
- A separate SHA-256 alert hash chain.

### 6.5 Reverse Integrity Notification

The Windows integrity monitor can send authenticated integrity notifications to the Ubuntu backend.

The reverse channel includes:

- HTTPS certificate validation.
- HMAC-SHA256 authentication.
- Timestamp and nonce validation.
- Duplicate-request rejection.
- PostgreSQL notification storage.
- Audit-event recording for failure and recovery notifications.
- Persistent notification retry queue on Windows.

These capabilities have passed functional laboratory tests. They have not undergone independent security certification.

## 7. Technology Stack

| Component | Technology |
|---|---|
| Backend API | Python, FastAPI |
| Database | PostgreSQL |
| Authentication | JWT, Argon2 |
| ORM | SQLAlchemy |
| Request protection | SlowAPI |
| Cryptography | HMAC-SHA256, SHA-256 |
| Windows receiver storage | SQLite |
| Linux environment | Ubuntu 24.04 LTS |
| Windows environment | Windows Server 2022 |
| Transport security | HTTPS/TLS |
| Version control | Git and GitHub |
| Development virtualisation | VMware |

## 8. High-Level System Environment

The current laboratory environment consists of two virtual machines:

**Ubuntu VM**
- Hosts the SENTINEL-X FastAPI backend.
- Connects to PostgreSQL.
- Monitors audit integrity.
- Sends security alerts to Windows Server.
- Receives authenticated integrity notifications.

**Windows Server VM**
- Hosts the external alert receiver.
- Stores received alerts in SQLite.
- Maintains a separate alert hash chain.
- Runs an automated integrity monitor.
- Sends integrity notifications back to Ubuntu.

The two systems communicate over authenticated HTTPS connections within an isolated laboratory network.

## 9. Planned Future Capabilities

The following are development goals, not completed features:

- Financial transaction anomaly detection.
- Explainable machine-learning risk scoring.
- Digital evidence registration and chain-of-custody management.
- Threat intelligence dashboards.
- Cyber incident collaboration workflows.
- Modern web-based administration interface.
- Multi-factor authentication.
- Cloud security integrations with Microsoft Azure and AWS.
- Containerisation and infrastructure automation.
- Independent security assessment and deployment hardening.

## 10. Responsible Use and Data Protection

SENTINEL-X is being developed for legitimate cybersecurity, fraud prevention and authorised investigative purposes.

Development and testing should use synthetic or properly authorised data.

Any future deployment involving personal, financial or investigative information must include appropriate legal authority, privacy safeguards, access controls, retention policies and auditability.

Automated alerts or analytical risk scores must not be treated as proof of criminal activity. Decisions affecting individuals require appropriate human review and due process.

## 11. Project Limitations

SENTINEL-X is currently an actively developed laboratory prototype.

It is not yet:
- A production-certified financial monitoring platform.
- A deployed national security information system.
- An operational AI fraud detection platform.
- An independently certified digital forensic evidence platform.
- Approved for handling live bank customer or law-enforcement data.

Further engineering, testing, security assessment, privacy review and operational governance are required before production use.

## 12. Project Vision

The long-term vision of SENTINEL-X is to develop a secure, scalable and trusted cybersecurity intelligence platform that supports financial system protection, cybercrime investigation and responsible information collaboration.

**Securing Financial Systems. Detecting Digital Crimes. Protecting Lives.**
