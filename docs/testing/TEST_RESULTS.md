
# SENTINEL-X Testing Results

**Project:** SENTINEL-X
**Document:** Testing Results
**Environment:** Ubuntu and Windows Server virtual machines
**Status:** Laboratory testing and initial backend automated testing completed; further testing planned
**Version:** 1.1

---

## 1. Introduction

This document records the security and functional tests performed on the SENTINEL-X cybersecurity prototype.

Testing was conducted in an isolated virtual laboratory using an Ubuntu server and a Windows Server 2022 virtual machine.

The purpose was to verify authentication controls, audit integrity, authenticated communication, replay protection, persistent alert storage, and automated integrity monitoring.

The results represent laboratory testing, not independent security certification.

## 2. Test Environment

| Component | Configuration |
|---|---|
| Ubuntu server | Ubuntu 24.04 LTS |
| Windows server | Windows Server 2022 |
| Backend framework | FastAPI |
| Backend language | Python 3.12 |
| Database | PostgreSQL 16 |
| Windows alert storage | SQLite |
| Communication security | HTTPS and HMAC-SHA256 |
| Audit integrity | SHA-256 hash chains |
| Scheduling | Ubuntu cron and Windows Task Scheduler |
| Virtualization | VMware |

The environment contains two virtual machines communicating over a private laboratory network.

## 3. Authentication and Access-Control Tests

### 3.1 Login Authentication

**Objective:** Verify that registered users can authenticate through the backend.

**Observed result:** Login functionality was tested using laboratory accounts.

**Status:** Tested.

### 3.2 Failed Login Monitoring

**Objective:** Verify that unsuccessful login attempts generate security events.

**Observed result:** Failed-login monitoring events were recorded.

**Status:** Passed.

### 3.3 Account Lockout

**Objective:** Verify that repeated failed login attempts trigger account lockout.

**Configured policy:** Five failed attempts followed by a 15-minute lockout.

**Observed result:** Account lockout and associated security events were verified.

**Status:** Passed.

### 3.4 Rate Limiting

**Objective:** Verify that excessive login requests are restricted.

**Observed result:** The API returned HTTP 429 when the configured rate limit was exceeded.

**Status:** Passed.

## 4. Ubuntu Audit Integrity Tests

### 4.1 Audit Hash-Chain Verification

**Objective:** Confirm that audit records form a valid SHA-256 hash chain.

**Observed result:** The backend successfully verified the audit records.

A recorded verification reported:

- Records checked: 53
- Integrity errors: 0
- Verification status: True

**Status:** Passed at the time of that verification.

### 4.2 Automated Audit Monitoring

**Objective:** Verify that the Ubuntu monitoring script runs periodically.

**Observed result:** The cron job executed at five-minute intervals and recorded integrity-check results.

**Status:** Passed.

### 4.3 Simulated Failure and Recovery

**Objective:** Verify that the monitoring system responds to simulated integrity failures and recovery.

**Observed result:** Controlled tests generated failure and recovery events, which were delivered to the Windows receiver.

These tests used simulated verification outcomes. They did not require damaging the production audit database.

**Status:** Passed.

## 5. Ubuntu-to-Windows Alert Communication Tests

### 5.1 HTTPS Connectivity

**Objective:** Verify secure connectivity between Ubuntu and the Windows alert receiver.

**Observed result:** The Ubuntu server successfully connected to the Windows HTTPS health endpoint.

The receiver returned HTTP 200 OK and reported an online service.

**Status:** Passed.

### 5.2 Valid HMAC Authentication

**Objective:** Verify that correctly signed alert requests are accepted.

**Observed result:** A valid alert was authenticated and stored by the Windows receiver.

**Status:** Passed.

### 5.3 Invalid Signature Rejection

**Objective:** Verify that requests with invalid HMAC signatures are rejected.

**Observed result:** The receiver returned HTTP 401 Unauthorized.

**Status:** Passed.

### 5.4 Replay Protection

**Objective:** Verify that previously used nonces cannot be reused.

**Observed result:** A duplicate nonce was rejected with HTTP 401 Unauthorized.

**Status:** Passed.

### 5.5 Persistent Alert Storage

**Objective:** Verify that received alerts are stored in SQLite.

**Observed result:** Alert records were successfully stored and retrieved from the receiver database.

**Status:** Passed.

## 6. Windows Alert Integrity Tests

### 6.1 Hash-Chain Verification

**Objective:** Verify the integrity of stored Windows alert records.

**Observed result:** The receiver verified the alert hash chain successfully.

A four-record verification reported a valid chain.

**Status:** Passed.

### 6.2 Simulated Alert Tampering

**Objective:** Determine whether an altered alert record can be detected.

**Observed result:** A controlled test modified a copied test database.

The verification process detected a record hash mismatch.

The production database remained separate from the tampering test.

**Status:** Passed.

### 6.3 Atomic Storage and Rollback

**Objective:** Verify that alert and nonce storage are handled transactionally.

**Observed result:** Controlled rollback testing confirmed that unsuccessful storage did not leave a partially committed alert transaction.

**Status:** Passed.

## 7. Windows Integrity Monitor Tests

### 7.1 Normal Integrity Verification

**Objective:** Verify that the Windows monitor can check the alert database.

**Observed result:** The monitor reported a healthy status with four records checked and no integrity failure.

**Status:** Passed.

### 7.2 Failure Detection

**Objective:** Verify that the monitor detects a simulated hash-chain failure.

**Observed result:** The test generated an INTEGRITY_FAILURE event.

**Status:** Passed.

### 7.3 Recovery Detection

**Objective:** Verify that the monitor detects recovery after a controlled test failure.

**Observed result:** The test generated an INTEGRITY_RECOVERED event.

**Status:** Passed.

### 7.4 Scheduled Execution

**Objective:** Verify that Windows Task Scheduler runs the integrity monitor.

**Observed result:** The scheduled task completed successfully, with a last task result of 0 during verification.

**Status:** Passed.

## 8. Windows-to-Ubuntu Notification Tests

### 8.1 Valid Notification

**Objective:** Verify that authenticated Windows integrity notifications reach the Ubuntu backend.

**Observed result:** Synthetic failure notifications were accepted and stored by the Ubuntu API.

**Status:** Passed.

### 8.2 Duplicate Nonce Rejection

**Objective:** Verify reverse-channel replay protection.

**Observed result:** A duplicate nonce was rejected with HTTP 409 Conflict.

**Status:** Passed.

### 8.3 Invalid Signature Rejection

**Objective:** Verify that an invalid notification signature is rejected.

**Observed result:** The Ubuntu endpoint returned HTTP 401 Unauthorized.

**Status:** Passed.

### 8.4 Oversized Request Rejection

**Objective:** Verify that requests exceeding the configured body-size limit are rejected.

**Observed result:** The endpoint returned HTTP 413 Payload Too Large.

**Status:** Passed.

### 8.5 Notification Delivery and Queue

**Objective:** Verify that Windows can deliver notifications and clear successfully delivered queue entries.

**Observed result:** Synthetic failure notifications were queued, delivered to Ubuntu, and removed from the pending queue after successful delivery.

**Status:** Passed.

## 9. Automated Backend and PostgreSQL Integration Tests

### 9.1 Automated Admin and RBAC Tests

**Objective:** Verify administrative role-management and account-status authorization controls.

**Observed result:** Twelve automated tests passed, covering role permissions, self-management restrictions, missing users, invalid roles, and protection of the last active super-admin account.

**Status:** Passed.

### 9.2 Automated Audit-Integrity Tests

**Objective:** Verify deterministic audit hashing, hash-chain validation, and detection of integrity violations.

**Observed result:** Six automated tests passed, covering identical-record hashing, audit-field modification, valid chains, broken previous-hash links, modified records, and empty audit tables.

**Test framework:** Pytest with an isolated in-memory SQLite test database.

**Status:** Passed.

### 9.3 PostgreSQL Audit-Event Integration

**Objective:** Verify that the actual audit-event writing function records events and links them through the SHA-256 hash chain in PostgreSQL.

**Observed result:** Two audit events were successfully inserted into the dedicated `sentinelx_test_db` database. The second event correctly referenced the first event's hash. Verification reported zero integrity errors.

**Status:** Passed.

### 9.4 Incomplete Audit-Chain Protection

**Objective:** Verify that the audit-writing function refuses to extend a chain when the latest record has no integrity hash.

**Observed result:** The function raised the expected protection error. The deliberately incomplete record was rolled back, and the original two-record test chain remained valid.

**Status:** Passed.

### 9.5 PostgreSQL Concurrent Audit-Writer Test

**Objective:** Verify hash-chain consistency when multiple audit events are submitted concurrently through separate PostgreSQL sessions.

**Test configuration:** Ten concurrent audit events using five worker threads.

**Observed result:**
- Events requested: 10
- Events recorded: 10
- Unique event IDs: 10
- Total records checked: 12
- Integrity errors: 0
- Final chain verification: True

The test demonstrated that the PostgreSQL advisory-lock mechanism serialized these concurrent audit writes without breaking the hash chain.

**Status:** Passed in the laboratory test configuration.

### 9.6 Consolidated Backend Test Results

| Test category | Result |
|---|---|
| Automated admin/RBAC tests | 12 passed |
| Automated audit-integrity tests | 6 passed |
| Total automated tests | 18 passed |
| PostgreSQL audit-event insertion | Passed |
| Incomplete-chain rejection and rollback | Passed |
| Concurrent PostgreSQL audit writes | 10 of 10 recorded |
| Final PostgreSQL chain verification | 12 records, 0 errors |

These results represent the tests performed in the current development environment. They do not establish production-scale concurrency or complete backend security coverage.

## 10. Consolidated Test Summary

| Test area | Result |
|---|---|
| Login authentication | Tested |
| Failed-login monitoring | Passed |
| Account lockout | Passed |
| Login rate limiting | Passed |
| Ubuntu audit-chain verification | Passed |
| Ubuntu scheduled monitoring | Passed |
| Ubuntu-to-Windows HTTPS | Passed |
| Valid HMAC authentication | Passed |
| Invalid HMAC rejection | Passed |
| Replay protection | Passed |
| SQLite alert storage | Passed |
| Alert hash-chain verification | Passed |
| Simulated tampering detection | Passed |
| Transaction rollback | Passed |
| Windows integrity monitoring | Passed |
| Windows scheduled execution | Passed |
| Windows-to-Ubuntu notifications | Passed |
| Notification queue delivery | Passed |

## 11. Outstanding Testing

The following areas require additional work:

- Comprehensive automated unit and integration test coverage.
- Multi-factor authentication testing.
- Authorization testing for every protected API endpoint.
- Independent penetration testing.
- Dependency vulnerability scanning.
- Load and performance testing.
- Certificate expiration and rotation testing.
- Backup and disaster-recovery testing.
- External signed integrity checkpoint testing.
- Production deployment security assessment.

These activities have not been represented as completed.

## 12. Testing Limitations

The tests were performed in a controlled virtual laboratory.

Synthetic alerts and simulated integrity failures were used for controlled testing.

Successful laboratory tests do not establish that the platform is resistant to every attack or suitable for immediate production deployment.

The current hash-chain design does not independently prevent a privileged attacker from rewriting records and recomputing hashes.

Further testing, hardening, and independent assessment are required.

## 13. Conclusion

The laboratory tests demonstrated that the current SENTINEL-X prototype can authenticate and transfer security alerts between Ubuntu and Windows Server, persist received alerts, verify hash-chain integrity, detect controlled tampering, and exchange authenticated integrity notifications.

The results provide a foundation for continued development of the platform.

---

**SENTINEL-X**
*Securing Financial Systems. Detecting Digital Crimes. Protecting Lives.*
