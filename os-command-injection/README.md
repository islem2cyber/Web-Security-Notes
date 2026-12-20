# OS Command Injection

Personal notes and PortSwigger Web Security Academy lab documentation for OS Command Injection vulnerabilities (CWE-78).

## Learning progress

**5 of 5 completed labs documented:**

- Apprentice: 1/1 completed
- Practitioner: 4/4 completed
- Postponed: 0
- Additional labs claimed: None

Exact lab titles, difficulties, and completion statuses are recorded in the [OS Command Injection lab tracker](./lab-tracker.md). Individual lab writeups separate general technical explanations from lab-specific evidence, using placeholders where exact requests, payloads, responses, or screenshots have not been added yet.

## Repository structure

- [Lab tracker](./lab-tracker.md)
- [References](./references.md)
- [Lab writeups](./labs/)
  - [OS command injection, simple case](./labs/os-command-injection-simple-case.md) (Apprentice)
  - [Blind OS command injection with time delays](./labs/blind-os-command-injection-with-time-delays.md) (Practitioner)
  - [Blind OS command injection with output redirection](./labs/blind-os-command-injection-with-output-redirection.md) (Practitioner)
  - [Blind OS command injection with out-of-band interaction](./labs/blind-os-command-injection-with-out-of-band-interaction.md) (Practitioner)
  - [Blind OS command injection with out-of-band data exfiltration](./labs/blind-os-command-injection-with-out-of-band-data-exfiltration.md) (Practitioner)

## Progress summary

| Difficulty | Completed | Total | Postponed |
|---|---:|---:|---:|
| Apprentice | 1 | 1 | 0 |
| Practitioner | 4 | 4 | 0 |
| **Total** | **5** | **5** | **0** |

## A. Introduction

### What is OS Command Injection?

**OS command injection** (also known as shell injection, tracked as **CWE-78**) is a server-side vulnerability in which an application incorporates untrusted, user-controlled input into an operating system command executed by a command interpreter (shell) without sufficient neutralization or separation between code and data. As a result, an attacker can alter the structure of the command and run arbitrary OS commands under the privileges of the vulnerable application process.

### What is an operating system command?

An operating system command is an instruction invoked through a shell or process-execution interface that asks the OS to run a built-in utility, script, or executable binary (for example, listing files, querying DNS records, reading files, checking network reachability, or sending mail).

### Why do web applications execute system commands?

Modern languages provide native libraries for most tasks, yet applications sometimes shell out to external tools for reasons such as:

- Integrating with legacy utilities or vendor CLI tools that lack native language bindings.
- Performing administrative, diagnostic, or network operations (e.g., DNS lookups, connectivity checks, archive extraction, media processing).
- Wrapping existing shell scripts during migrations or rapid prototyping.

### How does user-controlled input reach an OS command?

Input can enter from any HTTP request component—query parameters, POST form fields, JSON/XML values, cookies, headers, filenames, or stored data pulled later from a database. If that value is concatenated or interpolated into a command string passed to a shell, the shell cannot distinguish application-authored syntax from user-supplied data.

## B. Root Cause

The root cause of OS command injection is **unsafe command construction and execution**: mixing untrusted data and executable command syntax in the same string interpreted by a shell.

- **Shell command construction:** Building a single command string dynamically (e.g., `"utility " + user_input`) delegates parsing to a shell (`/bin/sh`, `bash`, `cmd.exe`, PowerShell).
- **Input concatenation:** Directly joining or interpolating untrusted strings into the command lets input break out of its intended argument position.
- **Shell metacharacters:** Shells assign special meaning to characters such as `;`, `&`, `&&`, `|`, `||`, `` ` ``, `$(...)`, `>`, `<`, and newline characters (`\n`). When unescaped inside a shell command, these characters alter execution flow, redirect streams, or trigger subshells.
- **Command separators:** Separators allow multiple commands to run in sequence or conditionally on the same command line:

| Metacharacter | Typical POSIX (`sh`/`bash`) behavior | Typical Windows (`cmd.exe`) behavior |
|---|---|---|
| `&` | Runs the preceding command in the background, then runs the next | Command separator (runs both commands) |
| `&&` | Runs the next command only if the previous succeeded (exit code 0) | Same conditional behavior |
| `\|` | Pipes stdout of the first command to stdin of the second | Pipes stdout of the first command to stdin of the second |
| `\|\|` | Runs the next command only if the previous failed (non-zero exit code) | Same conditional behavior |
| `;` | Sequential command separator | Not a standard `cmd.exe` separator |
| `\n` (newline) | Command separator | Context-dependent (not equivalent to POSIX `;`) |
| `` `cmd` `` / `$(cmd)` | Inline command substitution (POSIX shells) | Not supported identically in `cmd.exe` |
| `>` / `>>` | Redirects stdout to a file (overwrite / append) | Redirects stdout to a file (overwrite / append) |

- **Unsafe process execution:** Functions such as `os.system()`, `subprocess.run(..., shell=True)`, Node.js `child_process.exec()`, or C `system()` invoke a shell by default, activating full shell parsing, globbing, variable expansion, and piping.
- **Shell invocation vs. direct program execution:**
  - *Invoking a shell* sends a **single string** to a shell interpreter, which tokenizes it and interprets metacharacters.
  - *Executing a program directly with separated arguments* (an `execve`-style API taking the executable path and an array/list of arguments) bypasses the shell entirely. Each array element is passed verbatim to the target binary's `argv`. Shell metacharacters lose their special meaning—though **argument/flag injection** remains a concern if the target binary parses user values starting with `-` as options.

## C. Types of OS Command Injection

OS command injection vulnerabilities are commonly grouped by **how execution is observed** and **how data is retrieved**:

1. **In-band OS Command Injection (Direct / Classic)**
   The application returns the executed command's output (stdout and/or stderr) directly in the HTTP response. Execution and data retrieval happen in the same HTTP channel.
2. **Blind OS Command Injection**
   The application executes the injected command, but does not include its output in the HTTP response. Confirming execution or retrieving output requires indirect side channels or secondary retrieval paths.
3. **Time-based Detection**
   A blind detection technique that triggers an intentional execution delay (for example, sleeping or issuing timed local requests). A consistent, measurable delay compared to baseline control requests indicates synchronous command execution.
4. **Output Redirection**
   A blind technique where stdout/stderr of a command is written to a file inside a location accessible by the application (such as a writable web-served directory), allowing subsequent retrieval via a separate HTTP request.
5. **Out-of-Band (OOB) Interaction**
   A blind detection technique where the injected command initiates a network request (commonly DNS or HTTP) to an external system controlled by the tester. Observing the callback proves execution even when the command runs asynchronously or returns no timing or output signal.
6. **Out-of-Band Data Exfiltration**
   Extends OOB interaction from *confirmation* to *data extraction* by embedding command output inside an outbound request (e.g., DNS subdomain labels or HTTP request parameters/body). Encoding and protocol constraints apply to the transported data.

### Technique comparison

| Technique | Output in same HTTP response? | Proves execution? | Retrieves command output? | Key prerequisite / constraint |
|---|---|---|---|---|
| In-band (direct) | Yes | Yes | Yes | Command output must be reflected by the app |
| Time-based blind | No | Yes (with controls) | No (unless bit-by-bit timing) | Execution must block the HTTP response |
| Output redirection | No (retrieved in second request) | Yes | Yes | Writable path reachable via app/web server |
| OOB interaction | No | Yes | No | Target can resolve DNS / reach external host |
| OOB data exfiltration | No | Yes | Yes | Outbound channel + encoding/length limits |

## D. Attack Methodology

The following repeatable methodology applies strictly to **authorized testing environments** (such as PortSwigger labs or scoped assessments):

1. **Identify candidate functionality:** Locate features likely to invoke system utilities, scripts, or external processors (diagnostics, file conversion, mail dispatch, stock checks, report generation).
2. **Identify user-controlled input:** Enumerate all request inputs entering that feature (parameters, form fields, headers, cookies, filenames, multi-step stored values).
3. **Observe normal behavior:** Send baseline requests and record status codes, response bodies, headers, and typical response times.
4. **Form a hypothesis:** Determine where the input might land inside a command (argument position, quoted string, shell script wrapper) and whether execution appears synchronous or asynchronous.
5. **Test safely in an authorized lab:** Use harmless, non-destructive probes appropriate to the channel (e.g., benign output markers, short delays, controlled callback checks) rather than state-changing commands.
6. **Determine whether command execution is possible:** Compare probe results against baseline controls and repeat tests to rule out transient noise or network jitter.
7. **Classify blind vs. in-band:** Check whether command output appears directly in the response or requires timing, file redirection, or OOB channels.
8. **Evaluate the impact:** Determine what can be demonstrated safely (execution proof, environment/file read, or out-of-band exfiltration) and record constraints such as user privileges, writable directories, or egress filtering.
9. **Document evidence:** Capture exact requests, responses, timings, or interaction logs, keeping raw observations distinct from interpretation.
10. **Recommend remediation:** Address the root cause by removing shell invocation, adopting argument-array APIs, applying strict allowlists, and enforcing least privilege.

## E. Security Impact

Because injected commands execute directly on the host OS under the application's service account, the potential consequences are severe:

- **Unauthorized command execution:** Running arbitrary OS utilities and scripts available to the process account.
- **Information disclosure:** Reading application secrets, environment variables, configuration files, or user data accessible to the process.
- **Access to sensitive files:** Inspecting system files, credentials, SSH keys, or source code where filesystem permissions allow.
- **Application compromise:** Modifying application files, templates, or runtime state.
- **Potential server compromise:** Escalating privileges if the service runs as root/administrator or if local privilege-escalation paths exist.
- **Lateral movement risk:** Pivoting to internal services or other hosts depending on network segmentation, stored credentials, and process permissions.

### Theoretical impact vs. lab-demonstrated scope

| Lab | Demonstrated category | Note on impact scope |
|---|---|---|
| Lab 1 — Simple case | In-band execution proof | Proves arbitrary command execution with direct output; full server compromise is *potential*, not claimed as executed. |
| Lab 2 — Time delays | Blind timing proof | Proves execution via response delay only; no data exfiltration demonstrated by this technique alone. |
| Lab 3 — Output redirection | Blind execution + file-based output retrieval | Demonstrates writing command output to a readable location; risk of file tampering/disclosure depends on writable paths and permissions. |
| Lab 4 — Out-of-band interaction | Blind OOB execution proof | Proves execution and outbound network reachability without returning command output in the callback. |
| Lab 5 — Out-of-band data exfiltration | Blind OOB execution + data exfiltration | Demonstrates moving command output off-host through an external channel, escalating from execution proof to active information disclosure. |

## F. Detection and Mitigation

### Primary defenses

1. **Avoid shell invocation whenever possible.** Replace shell commands with native language libraries and platform APIs (e.g., native DNS, filesystem, archive, or SMTP libraries).
2. **Use safe process APIs with separated argument arrays.** When running an external binary is unavoidable, disable shell interpretation and pass the executable and each argument as distinct array elements.
3. **Apply strict input validation and allowlisting.** Enforce exact types, length bounds, formats (e.g., strict regex matching or integer parsing), or map user choices to server-side predefined values. Avoid relying on character denylists (`;`, `|`, `&`), which are frequently bypassed.
4. **Guard against argument/flag injection.** Reject or separate user values starting with `-` (e.g., using `--` end-of-options markers where supported by the target executable) so data cannot be parsed as flags.

### Code examples: insecure vs. safe

#### Python

```python
# INSECURE: Concatenates user input into a shell command string
import os

def lookup_host_insecure(hostname: str) -> int:
    return os.system(f"nslookup {hostname}")
```

```python
# SAFE: Avoids the shell, passes arguments as a list, and validates with an allowlist
import re
import subprocess

HOSTNAME_PATTERN = re.compile(r"^[A-Za-z0-9.-]{1,253}$")

def lookup_host_safe(hostname: str) -> subprocess.CompletedProcess[str]:
    if not HOSTNAME_PATTERN.fullmatch(hostname) or hostname.startswith("-"):
        raise ValueError("Invalid hostname format")
    return subprocess.run(
        ["nslookup", hostname],
        shell=False,
        check=False,
        capture_output=True,
        text=True,
        timeout=5,
    )
```

*(Better still: use Python's native `socket.getaddrinfo()` instead of spawning `nslookup`.)*

#### Node.js

```javascript
// INSECURE: exec() spawns a shell and parses metacharacters in the string
const { exec } = require("child_process");

function lookupHostInsecure(hostname, callback) {
  exec(`nslookup ${hostname}`, callback);
}
```

```javascript
// SAFE: execFile() avoids spawning a shell by default; validate input strictly
const { execFile } = require("child_process");

const HOSTNAME_PATTERN = /^[A-Za-z0-9.-]{1,253}$/;

function lookupHostSafe(hostname, callback) {
  if (typeof hostname !== "string" || !HOSTNAME_PATTERN.test(hostname) || hostname.startsWith("-")) {
    return callback(new Error("Invalid hostname format"));
  }
  execFile("nslookup", [hostname], { shell: false, timeout: 5000 }, callback);
}
```

*(Better still: use Node.js's built-in `dns.promises.lookup()` or `dns.promises.resolve()` instead of spawning `nslookup`.)*

### Defense in depth

- **Least privilege:** Run web applications under dedicated, low-privilege OS accounts with minimal filesystem permissions and no unnecessary administrative rights.
- **Sandboxing and egress controls:** Containerize services and restrict outbound DNS/HTTP traffic to required destinations to reduce OOB interaction and exfiltration risk.
- **Secure error handling:** Do not leak command strings, shell syntax errors, file paths, or raw stderr output to HTTP clients.
- **Logging and monitoring:** Log anomalous input patterns, unexpected child-process execution, unusual outbound DNS/HTTP connections, and unexpected file creation in web-accessible directories. Avoid logging sensitive secrets.
- **Security testing and code review:** Combine manual code review and SAST rules flagging unsafe sinks (`os.system`, `shell=True`, `exec`, `popen`, `Runtime.exec` with string concatenation) with authorized DAST/OOB testing.

## References

See [references.md](./references.md) for the complete list of official PortSwigger, OWASP, CWE, and runtime documentation references.
