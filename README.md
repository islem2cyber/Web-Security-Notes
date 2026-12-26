# Web-Security-Notes

Personal notes and PortSwigger Web Security Academy lab progress from my web security learning path.

## Topics

- [SQL Injection](./SQL%20injection/README.md) — 16/18 completed; 2 skipped (Burp Suite Professional / Collaborator required).
- [Cross-Site Scripting (XSS)](./xss-cross-site-scripting/README.md) — 24/30 completed; 6 advanced labs postponed.
- [Authentication Vulnerabilities](./authentication/README.md) — 13/14 completed; 1 Expert lab postponed (`2FA bypass using a brute-force attack`).
- [Access Control Vulnerabilities and Privilege Escalation](./access-control/README.md) — 13/13 completed; no postponed labs.
- [Cross-Site Request Forgery (CSRF)](./csrf-cross-site-request-forgery/README.md) — 10/11 completed; 1 Practitioner lab postponed (`SameSite Strict bypass via sibling domain`, linked to future WebSockets / CSWSH study).
- [Path Traversal (Directory Traversal / File Path Traversal)](./path-traversal-file-path-traversal/README.md) — 6/6 completed; no postponed labs.
- [File Upload Vulnerabilities](./file-upload-vulnerabilities/README.md) — 6/7 completed; 1 Expert lab with status `IMPLEMENTATION PENDING` (`Web shell upload via race condition`).
- [OS Command Injection](./os-command-injection/README.md) — 5/5 completed; no postponed labs.

## Overall progress

| Vulnerability | Completed | Postponed | Skipped | Implementation Pending | Total |
|---|---:|---:|---:|---:|---:|
| [SQL Injection](./SQL%20injection/lab-tracker.md) | 16 | 0 | 2 | 0 | 18 |
| [Cross-Site Scripting (XSS)](./xss-cross-site-scripting/lab-tracker.md) | 24 | 6 | 0 | 0 | 30 |
| [Authentication](./authentication/lab-tracker.md) | 13 | 1 | 0 | 0 | 14 |
| [Access Control](./access-control/lab-tracker.md) | 13 | 0 | 0 | 0 | 13 |
| [CSRF](./csrf-cross-site-request-forgery/lab-tracker.md) | 10 | 1 | 0 | 0 | 11 |
| [Path Traversal](./path-traversal-file-path-traversal/lab-tracker.md) | 6 | 0 | 0 | 0 | 6 |
| [File Upload Vulnerabilities](./file-upload-vulnerabilities/lab-tracker.md) | 6 | 0 | 0 | 1 | 7 |
| [OS Command Injection](./os-command-injection/lab-tracker.md) | 5 | 0 | 0 | 0 | 5 |
| **Total** | **93** | **8** | **2** | **1** | **104** |

## Status conventions

- `COMPLETED`: The lab was successfully completed. (Existing writeups and trackers that use `SOLVED` denote the same status.)
- `POSTPONED`: Intentionally deferred for future study; not counted as completed or failed.
- `SKIPPED`: Not completed, with a documented reason (for example, requiring Burp Suite Professional).
- `IMPLEMENTATION PENDING`: The concept may be understood, but practical implementation remains incomplete; not counted as completed.

## Learning roadmap

1. **SQL Injection** — documented (16 completed, 2 skipped)
2. **XSS** — documented (24 completed, 6 postponed)
3. **Authentication** — documented (13 completed, 1 postponed)
4. **Access Control** — documented (13 completed)
5. **CSRF** — documented (10 completed, 1 postponed)
6. **Path Traversal** — documented (6 completed)
7. **File Upload Vulnerabilities** — documented (6 completed, 1 implementation pending)
8. **OS Command Injection** — documented (5 completed)
9. **SSRF** — upcoming (next topic; not started)
10. **XXE** — upcoming
11. **Insecure Deserialization** — upcoming
12. **Business Logic Flaws** — upcoming
13. **API Security** — upcoming
14. **Advanced Web Security** — upcoming (includes revisiting postponed WebSockets / CSWSH-related and advanced defense labs)

Postponed, skipped, and implementation-pending labs remain tracked in their respective topic trackers for future revisit.

## Maintenance

Run `python scripts/validate_repo.py` to validate local Markdown links and cross-check topic progress counts against the table above.

The notes emphasize understanding root causes, documenting controlled lab observations, and identifying effective defenses. Lab progress reflects the statuses recorded in each topic's tracker.
