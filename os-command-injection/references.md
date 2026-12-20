# OS Command Injection References

Official documentation and secure coding standards relevant to OS Command Injection (CWE-78).

## Primary PortSwigger documentation

- [PortSwigger Web Security Academy — OS command injection](https://portswigger.net/web-security/os-command-injection) — Overview of OS command injection, shell metacharacters, blind detection techniques, out-of-band methods, and prevention.

## Standards and classification

- [MITRE — CWE-78: Improper Neutralization of Special Elements used in an OS Command ('OS Command Injection')](https://cwe.mitre.org/data/definitions/78.html) — Canonical weakness definition, subtypes, and consequences.
- [OWASP — Command Injection](https://owasp.org/www-community/attacks/Command_Injection) — Attack overview and conceptual examples.

## Secure coding and prevention

- [OWASP Cheat Sheet Series — OS Command Injection Defense Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/OS_Command_Injection_Defense_Cheat_Sheet.html) — Primary defense hierarchy (avoiding OS commands, parameterization, allowlisting, and least privilege).
- [OWASP Cheat Sheet Series — Input Validation Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html) — Allowlisting and server-side validation principles.

## Runtime and API security documentation

- [Python Documentation — `subprocess`: Subprocess management](https://docs.python.org/3/library/subprocess.html) — Security considerations for `shell=True`, argument sequences, `preexec_fn`, and privilege dropping.
- [Node.js Documentation — Child process (`child_process`)](https://nodejs.org/api/child_process.html) — Differences between `exec()` (spawns a shell) and `execFile()` / `spawn()` (direct execution by default), plus platform caveats.
