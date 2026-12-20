# Blind OS command injection with output redirection

## 1. Lab Information

- **Lab title:** Blind OS command injection with output redirection
- **Difficulty:** PRACTITIONER
- **Platform:** PortSwigger Web Security Academy
- **Status:** Completed

## 2. Objective

Demonstrate how stdout from a **blind** OS command injection can be captured by redirecting it to a file inside a writable, application-accessible location and then retrieving that file through a separate HTTP request.

## 3. Technical Background

When an application executes a command without returning its output directly, timing proves *that* a command ran, not *what* it returned. If the application server also serves static files from a directory on disk—and the application process has write permissions to that directory—shell output redirection (`>` to overwrite/create, `>>` to append) bridges the gap between blind execution and readable output.

*(Conceptual illustration only — POSIX shell redirection:)*

```text
<command> > <writable_web_accessible_directory>/<output_file>
```

Because writing to disk introduces a side effect beyond the immediate HTTP request, retrieving the file happens in a **second, independent HTTP request** to the application endpoint that serves files from that directory.

## 4. Vulnerability Mechanism

Two conditions combine to make output redirection viable:

1. **Shell command injection:** Untrusted user input is passed to a shell interpreter, enabling command separators and redirection operators (`>` / `>>`).
2. **Writable, reachable storage:** The OS user running the application can write a file into a path that the web server exposes (directly as a static asset or indirectly through a file-retrieval endpoint).

If either condition is absent—for example, if the web root is mounted read-only or the process cannot write to served directories—output redirection into that location fails.

## 5. Methodology

1. Confirm blind command execution first (for example, using a controlled baseline-compared timing probe as in Lab 2) so execution is established before attempting redirection.
2. Identify application endpoints that serve files from disk (such as static images, downloads, or assets) to understand what directory might be web-accessible.
3. Form a hypothesis about a writable, served path in the authorized lab environment.
4. Test redirecting harmless command output to a distinct, uniquely named file inside that location so existing files are not overwritten.
5. Issue a separate HTTP request to retrieve the expected file path and observe whether the command output is returned.
6. Verify whether stderr needs attention if a command fails silently (for example, noting that `>` captures stdout only, while `2>&1` merges stderr into stdout in POSIX shells).

## 6. Technical Analysis

### Security implications of writing command output to files

Redirecting output to a file inside a web-accessible directory introduces risks beyond simple command confirmation:

- **Confidentiality:** Sensitive command output stored in a static, publicly accessible file may be read by *anyone* who guesses or discovers the URL—not just the tester.
- **Integrity / persistence:** Unlike transient memory output, redirected files persist on disk until removed and can overwrite existing application assets or configuration files if targeting the wrong filename.
- **Escalation potential:** In writable directories that also execute server-side scripts, arbitrary file creation could compound into persistent web-shell exposure (dependent on server execution configuration).

### Observation vs. interpretation

- **Observation (to be populated with lab evidence):**
  - Request/response capture (injection request): `[Add your Burp Suite request/response]`
  - Request/response capture (file retrieval request): `[Add your Burp Suite request/response]`
  - Exact payload used: `[Add the exact payload used in the lab]`
  - Observed result: `[Add observed result]`
  - Screenshot: `[Add screenshot]`
- **Interpretation:** Retrieving the newly created file containing expected command output demonstrates both shell execution (including redirection syntax parsing) and write-to-served-path permissions under the application process account.

## 7. Root Cause

The root cause is unsafe shell command construction using untrusted input. Contributing defense-in-depth weaknesses are **excessive filesystem write permissions** on directories served directly by the web server and the lack of isolation between runtime execution and static web content.

## 8. Impact

- Escalates a blind execution vulnerability into full, readable **command output retrieval** (information disclosure of anything accessible to the application account).
- Enables file creation, overwriting, or tampering within any directory writable by the process.
- Actual severity depends on the OS account's privileges, file permissions, and whether the redirected files are publicly accessible.

## 9. Mitigation

- **Primary fix:** Eliminate shell invocation; use native APIs or argument-array execution (`shell=False`) with strict allowlist validation.
- **Filesystem hardening (defense in depth):**
  - Mount application code and static web roots **read-only** for the runtime service account.
  - Separate writable data/upload directories from served static directories and disable script execution in writable paths.
- **Monitoring:** Alert on unexpected file creation or modification inside web-served directories.

## 10. Key Takeaways

- **What I learned:** Output redirection converts a blind OS command injection into readable output whenever a writable, web-accessible directory exists.
- **What to remember:** Always confirm permissions and test with unique, harmless filenames so existing files are not overwritten; remember that `>` creates persistent files on disk.
- **How this lab differs from Lab 2:** [Blind OS command injection with time delays](./blind-os-command-injection-with-time-delays.md) only confirmed *that* a command ran via latency. This lab recovers *the actual output* of a command using a two-step write-then-fetch workflow.

## 11. References

- [PortSwigger Web Security Academy — OS command injection](https://portswigger.net/web-security/os-command-injection)
- [OWASP — OS Command Injection Defense Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/OS_Command_Injection_Defense_Cheat_Sheet.html)
- [MITRE — CWE-78: OS Command Injection](https://cwe.mitre.org/data/definitions/78.html)
- [Topic References](../references.md)
