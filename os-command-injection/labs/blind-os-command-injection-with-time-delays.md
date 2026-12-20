# Blind OS command injection with time delays

## 1. Lab Information

- **Lab title:** Blind OS command injection with time delays
- **Difficulty:** PRACTITIONER
- **Platform:** PortSwigger Web Security Academy
- **Status:** Completed

## 2. Objective

Demonstrate how to confirm a **blind** OS command injection vulnerability—where command output is never reflected in the HTTP response—by triggering a measurable, intentional execution delay.

## 3. Technical Background

In many real-world applications, a feature invokes a shell command solely for its side effect (for example, sending a notification or processing data) and returns a generic success message regardless of what the command outputs. When stdout and stderr are discarded or ignored, standard in-band probes appear to do nothing.

However, if the application executes the shell command **synchronously** (waiting for the child process to finish before sending the HTTP response), execution duration becomes an observable **side channel**. By injecting a harmless command that takes a controlled amount of time to complete (such as a timed `ping` or `sleep` utility, depending on the OS and available tools), an attacker can infer command execution from the response latency.

## 4. Vulnerability Mechanism

The root flaw is identical to direct command injection: untrusted input is concatenated into a command string parsed by a shell. The difference lies in **response handling**:

- The application does **not** reflect command output back to the client.
- The application still waits for the shell execution to complete before completing the HTTP response.
- Any injected command that introduces a predictable pause extends the total HTTP turnaround time by roughly that duration.

Note that **commenting out or separating** the remainder of the original command matters conceptually: if trailing syntax from the server-side command breaks the injected command, the delay may not execute as intended.

## 5. Methodology

1. Identify input fields associated with side-effect functionality that might call a system command without printing its output.
2. Establish a **baseline timing profile** by sending several normal, unmodified control requests and recording their response times.
3. Introduce a single harmless time-delay probe into one candidate input at a time inside the authorized lab environment.
4. Compare the probe's response time against the baseline control.
5. **Repeat the test** with at least two checks:
   - Repeat the same delay probe to confirm consistency.
   - Change the delay duration (e.g., shorter vs. longer, or a control with no delay) to verify that timing scales with the injected value rather than coincidence.
6. Keep requests sequential so server contention or rate limiting does not distort timing measurements.

## 6. Technical Analysis

### Why timing provides evidence—and where false positives come from

A single slow HTTP response is **not** sufficient proof of blind command injection. Common sources of false positives include:

- Transient network jitter, packet loss, or proxy/VPN latency.
- Server CPU spikes, cold starts, garbage collection, or background load.
- External dependencies timing out (for example, an SMTP server or DNS lookup slowing down because malformed input caused a retry timeout).
- Rate limiting, tarpitting, or WAF throttling triggered by suspicious characters.

Using **repeated tests**, **baseline control requests**, and **differential durations** (confirming that a 2x requested delay produces roughly a 2x observed pause above baseline) significantly reduces false positives.

### Observation vs. interpretation

- **Observation (to be populated with lab evidence):**
  - Request/response capture: `[Add your Burp Suite request/response]`
  - Exact payload used: `[Add the exact payload used in the lab]`
  - Baseline response time vs. delayed response time(s): `[Add observed result]`
  - Screenshot: `[Add screenshot]`
- **Interpretation:** A repeatable response delay proportional to the requested pause supports the hypothesis of synchronous shell execution. By itself, a time delay confirms *execution*—it does not return command output.

## 7. Root Cause

Untrusted input is incorporated into a shell command string without separating code from data or disabling shell interpretation. Suppressing command output in the HTTP response hides the symptom from casual inspection but does **not** remediate the vulnerability.

## 8. Impact

- Confirms arbitrary OS command execution under the application's process account even without direct output reflection.
- Can be abused for availability disruption (resource exhaustion or blocking worker threads via long-running commands).
- May enable further techniques (such as output redirection, out-of-band channels, or slow boolean/timing inference) depending on the environment and permissions.

The timing technique demonstrated in this lab proves *command execution* only; it does not directly prove data exfiltration.

## 9. Mitigation

- Remove shell invocation in favor of native libraries or APIs.
- If calling an external binary is necessary, pass arguments as an explicit array with shell execution disabled.
- Enforce strict server-side input allowlisting appropriate to each field (length, character set, format).
- Apply execution timeouts on any subprocess call and avoid blocking web request threads unnecessarily.
- Run the application with least privilege.

## 10. Key Takeaways

- **What I learned:** Lack of visible command output does not mean a parameter is safe from OS command injection; response timing can reveal synchronous execution.
- **What to remember:** Always pair timing probes with baseline control requests and repeated differential tests to rule out network jitter and timeouts.
- **How this lab differs from Lab 1:** Unlike [OS command injection, simple case](./os-command-injection-simple-case.md), command output is suppressed here. Detection relies on a timing side channel rather than inspecting reflected stdout.

## 11. References

- [PortSwigger Web Security Academy — OS command injection](https://portswigger.net/web-security/os-command-injection)
- [OWASP — OS Command Injection Defense Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/OS_Command_Injection_Defense_Cheat_Sheet.html)
- [MITRE — CWE-78: OS Command Injection](https://cwe.mitre.org/data/definitions/78.html)
- [Topic References](../references.md)
