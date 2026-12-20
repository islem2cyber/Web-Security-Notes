# OS command injection, simple case

## 1. Lab Information

- **Lab title:** OS command injection, simple case
- **Difficulty:** APPRENTICE
- **Platform:** PortSwigger Web Security Academy
- **Status:** Completed

## 2. Objective

Demonstrate how an application that passes untrusted user input into an operating system shell command—and reflects that command's output directly in the HTTP response—allows execution of an arbitrary OS command.

## 3. Technical Background

When a web application executes a shell command directly via a command interpreter (such as `/bin/sh` or `cmd.exe`), the shell parses the full command string as a single line of instructions before running it. Any shell metacharacter inside that string is interpreted as syntax rather than literal data.

In an **in-band (direct)** OS command injection scenario, the application captures the standard output (and sometimes standard error) of the executed command and returns it directly in the HTTP response body. Because execution and output retrieval occur within the same request/response cycle, confirming whether an injected command ran is immediate.

## 4. Vulnerability Mechanism

The vulnerable pattern consists of three elements working together:

1. **User-controlled input** reaches a server-side routine that shells out to an external utility or script.
2. **Unsafe command construction** concatenates or interpolates the input into a shell command string without separating code from data.
3. **Direct output reflection** writes the command's output back into the HTTP response.

When an attacker supplies a command separator (such as `;`, `&`, `&&`, `|`, or a newline on POSIX shells) followed by an additional command, the shell executes both the intended command and the injected command.

*(Conceptual illustration only — not a lab payload:)*

```text
Intended shell string:   <utility> <arg1> <user_input>
With separator injected: <utility> <arg1> <value><separator><extra_command>
```

## 5. Methodology

1. Identify an application workflow that may call an external shell command or script to produce a dynamic result.
2. Send a baseline request and record the normal HTTP response, status code, and output structure.
3. Review which parameters are processed by that feature and form a hypothesis about which value may be passed as a shell argument.
4. In the authorized lab environment, test whether shell command separators cause unexpected output changes or additional command output in the response.
5. Verify the result cleanly using a harmless, non-destructive command whose output unambiguously distinguishes execution from literal text reflection.
6. Document the observed behavior separately from assumptions about server internals.

## 6. Technical Analysis

### Why direct command injection works

Because the server passes the constructed string through a shell interpreter, the shell does not know which characters originated from the developer and which originated from the HTTP request. Command separators split the line into multiple sequential or piped commands. When the server returns stdout from the entire shell execution, the output of the injected command becomes visible in the HTTP response alongside (or instead of) the expected output.

### Observation vs. interpretation

- **Observation (to be populated with lab evidence):**
  - Request/response capture: `[Add your Burp Suite request/response]`
  - Exact payload used: `[Add the exact payload used in the lab]`
  - Observed result: `[Add observed result]`
  - Screenshot: `[Add screenshot]`
- **Interpretation:** Unexpected command output appearing directly in the HTTP response indicates that the input crossed a shell-parsing boundary and that the application reflects command output. Careful comparison against a baseline response ensures the output is actually *executed* rather than simply echoed back as plain text.

## 7. Root Cause

The underlying programming mistake is constructing a shell command string with untrusted input and executing it through a shell interpreter instead of calling a native library API or executing a binary with separated arguments.

## 8. Impact

In a real-world application with this flaw:

- An attacker could execute arbitrary OS commands under the privileges of the web application process.
- Direct output reflection makes reconnaissance, reading accessible files, and inspecting environment information straightforward.
- Full system compromise is *potentially* possible if the process runs with elevated privileges or local privilege-escalation paths exist, though higher privileges are not implied automatically by command injection alone.

In this lab, the demonstrated scope is confirming direct in-band command execution—not claiming full host compromise.

## 9. Mitigation

- **Avoid shell execution:** Replace external command calls with native language/framework APIs.
- **Use separated argument arrays:** If an external program is required, disable shell invocation (e.g., `shell=False` in Python `subprocess.run`, or `execFile()` in Node.js) and pass each argument as a distinct list element.
- **Validate strictly:** Apply an allowlist matching the expected type, range, or format (for example, rejecting anything other than expected numeric identifiers).
- **Least privilege:** Run the application under a minimal-privilege OS account and avoid returning raw command errors or stdout directly to clients.

## 10. Key Takeaways

- **What I learned:** Direct (in-band) OS command injection occurs when unsanitized user input is parsed by a shell and command output is returned in the HTTP response.
- **What to remember:** Always test with a baseline control first and confirm execution rather than literal string reflection.
- **Progression:** This is the foundational (first) lab in the series. It establishes the basic shell-injection execution model before moving to blind scenarios where command output is hidden from the HTTP response (starting with Lab 2, time delays).

## 11. References

- [PortSwigger Web Security Academy — OS command injection](https://portswigger.net/web-security/os-command-injection)
- [OWASP — OS Command Injection Defense Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/OS_Command_Injection_Defense_Cheat_Sheet.html)
- [MITRE — CWE-78: OS Command Injection](https://cwe.mitre.org/data/definitions/78.html)
- [Topic References](../references.md)
