# Blind OS command injection with out-of-band interaction

## 1. Lab Information

- **Lab title:** Blind OS command injection with out-of-band interaction
- **Difficulty:** PRACTITIONER
- **Platform:** PortSwigger Web Security Academy
- **Status:** Completed

## 2. Objective

Demonstrate how to detect **blind** OS command injection by triggering an outbound network interaction (such as a DNS lookup or HTTP request) to an external listener controlled by the tester when neither direct output, reliable timing, nor writable file redirection is available.

## 3. Technical Background

In some applications, injected commands execute **asynchronously** (in a background job or worker thread) or return a response immediately before the command completes. In these cases:

- **In-band reflection** fails because stdout is never returned.
- **Time delays** fail because the HTTP request does not wait for the command.
- **Output redirection** may fail if no writable, web-accessible directory exists.

**Out-of-band (OOB) interaction** solves this detection problem by using an external communication channel. If an injected command invokes a network utility (such as a DNS lookup tool or HTTP client) targeting a unique, tester-controlled domain, the resulting DNS query or HTTP request arrives at the listener—proving execution independently of the original HTTP response.

### DNS vs. HTTP callbacks (conceptual)

| Aspect | DNS callback | HTTP callback |
|---|---|---|
| Typical trigger utility | DNS lookup tools (e.g., `nslookup`, `dig`, `host`) | HTTP clients (e.g., `curl`, `wget`) |
| Firewall / egress survival | Often permitted even when direct outbound HTTP is blocked (via internal DNS resolvers) | More frequently blocked by strict egress firewalls |
| Information carried | Hostname lookup only (unless subdomain data is encoded, as in Lab 5) | Full HTTP request path, headers, query parameters, or body |
| Evidence observed | Incoming DNS resolution query for the unique domain | Incoming HTTP request with client metadata |

*(Tools such as Burp Collaborator provide dedicated listener domains for authorized testing.)*

## 4. Vulnerability Mechanism

Untrusted input enters a shell command string processed by a command interpreter. When an attacker injects a command separator followed by an outbound network command referencing a tester-controlled domain, the server executes that command and sends a network request off-host. Observing that callback correlates directly with the submitted HTTP request.

## 5. Methodology

1. Identify candidate inputs that may trigger backend shell processing (especially asynchronous actions such as form submissions or background tasks).
2. Generate a unique, single-use callback domain using an authorized OOB testing listener so any interaction can be attributed unambiguously to a specific request and parameter.
3. Submit a baseline request first to verify that normal traffic does not generate external callbacks.
4. Inject a harmless OOB trigger command referencing the unique callback domain inside the authorized lab environment.
5. Poll the listener and inspect incoming DNS or HTTP interaction records, checking timestamps and correlation identifiers.
6. Confirm that the observed interaction is caused by the injected command (and not by a separate application feature such as link prefetching or email server DNS checks).

## 6. Technical Analysis

### Proving execution vs. reading output

An empty DNS lookup or basic HTTP ping proves two things:

1. **Command execution occurred** (or the server resolved the supplied hostname—so careful verification is required to avoid false positives when an application naturally resolves user-supplied domains).
2. **Outbound connectivity exists** for that protocol from the target host (or its resolver).

It does **not** by itself retrieve arbitrary command output. Moving from *proof of execution* to *data extraction* is the focus of Lab 5.

### Correlation and false positives

- An application that legitimately resolves domain names (for example, email validation MX lookups or webhook fetches) may trigger a DNS query even *without* command injection.
- Using command-separator syntax and verifying that the lookup specifically reflects injected command execution—not normal hostname parsing—distinguishes true OS command injection from ordinary outbound lookups.

### Observation vs. interpretation

- **Observation (to be populated with lab evidence):**
  - Request/response capture: `[Add your Burp Suite request/response]`
  - Exact payload used: `[Add the exact payload used in the lab]`
  - Callback domain / protocol observed (DNS or HTTP): `[Add observed result]` *(omit any active/private listener identifiers if publishing)*
  - Screenshot: `[Add screenshot]`
- **Interpretation:** Receiving a DNS or HTTP callback triggered strictly by the injected command structure indicates blind shell execution with outbound reachability, independent of the HTTP response body or timing.

## 7. Root Cause

Untrusted input is concatenated into a command string executed via a system shell without neutralizing shell metacharacters or separating executable code from data. Lack of strict egress filtering allows the compromised process to initiate external network lookups or connections.

## 8. Impact

- Confirms arbitrary OS command execution even in fully asynchronous or silent code paths.
- Reveals outbound network capability (DNS/HTTP egress) that can enable subsequent data exfiltration, payload staging, or external control.
- Note that this lab demonstrates *interaction confirmation* only; it does not demonstrate exfiltration of sensitive files or command output.

## 9. Mitigation

- **Primary fix:** Avoid shell execution entirely; use native libraries or safe argument-array process APIs (`shell=False`) combined with strict input allowlisting.
- **Egress filtering (defense in depth):** Restrict outbound DNS and HTTP traffic from application servers to explicitly required destinations and internal resolvers.
- **Least privilege and minimal tooling:** Run services in minimal containers or environments without unnecessary network utilities and under restricted OS accounts.
- **Monitoring:** Alert on unexpected outbound DNS queries or HTTP requests originating from application servers.

## 10. Key Takeaways

- **What I learned:** External DNS/HTTP callbacks reveal blind command execution even when the HTTP response is identical, immediate, and no writable web directory is available.
- **What to remember:** Always correlate callbacks with unique domains and verify the interaction came from command injection rather than normal hostname resolution.
- **How this lab differs from Lab 3:** [Blind OS command injection with output redirection](./blind-os-command-injection-with-output-redirection.md) writes command output to disk and fetches it over HTTP. This lab requires no writable served directory—it confirms execution via an external network callback, though it does not yet return command output.

## 11. References

- [PortSwigger Web Security Academy — OS command injection](https://portswigger.net/web-security/os-command-injection)
- [OWASP — OS Command Injection Defense Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/OS_Command_Injection_Defense_Cheat_Sheet.html)
- [MITRE — CWE-78: OS Command Injection](https://cwe.mitre.org/data/definitions/78.html)
- [Topic References](../references.md)
