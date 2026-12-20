# Blind OS command injection with out-of-band data exfiltration

## 1. Lab Information

- **Lab title:** Blind OS command injection with out-of-band data exfiltration
- **Difficulty:** PRACTITIONER
- **Platform:** PortSwigger Web Security Academy
- **Status:** Completed

## 2. Objective

Demonstrate how an **out-of-band (OOB)** channel can be escalated from simple execution confirmation (Lab 4) to **active data exfiltration**, retrieving command output through an outbound network interaction when the HTTP response reveals nothing.

## 3. Technical Background

In Lab 4, an external DNS or HTTP callback proved that an injected command executed, but the callback carried no data from the host. By combining **command substitution** (such as `` `command` `` or `$(command)` in POSIX shells) with an outbound network request, the output of a command becomes part of the outbound request itself.

### Data flow

```text
[User HTTP Request]
        │  (contains injected command + substitution)
        ▼
[Application Server Shell]
        │  1. Executes inner command (produces stdout)
        │  2. Embeds stdout into outbound DNS name or HTTP request
        ▼
[Outbound DNS / HTTP Traffic]
        │  (exits target network toward external domain)
        ▼
[Tester-Controlled Listener]
           (captures domain label or HTTP request containing output)
```

### Encoding and protocol considerations

Embedding raw command output into an outbound protocol introduces strict formatting limits:

- **DNS exfiltration constraints:**
  - Only a restricted character set is valid in hostname labels (typically ASCII letters, digits, and hyphens). Spaces, slashes, quotes, colons, and newlines can break DNS resolution.
  - Each DNS label (between dots) is limited to **63 octets** (characters), and total domain name length is limited to **253 characters** (RFC 1035).
  - Multi-line or special-character output generally requires **encoding** (such as hexadecimal or base32/base64 with safe character substitution) and splitting across labels or multiple queries.
  - DNS labels are often case-insensitive in transit, which can corrupt case-sensitive encodings like standard Base64; lowercase-safe encodings (e.g., hex or base32) avoid this issue.
  - DNS resolvers may cache identical lookups, so unique prefixes or single-use listener subdomains help ensure fresh observations.
- **HTTP exfiltration considerations:**
  - HTTP supports larger payloads (query strings, headers, or POST bodies) and URL-encoding/Base64 more easily than DNS, but outbound HTTP is more frequently blocked by egress firewalls than DNS.

## 4. Vulnerability Mechanism

The underlying vulnerability remains unsafe shell command construction: untrusted input is evaluated by a command interpreter. In this scenario:

1. Command separators allow an outbound command to run.
2. Shell command substitution (`` `...` `` or `$(...)`) evaluates a target command first and inserts its stdout into the outer network command.
3. The server dispatches that data off-host inside a DNS query or HTTP request.
4. The tester reads the captured interaction log on the external listener to recover the output.

## 5. Methodology

1. Confirm blind command execution and outbound interaction capability first (as established in Lab 4) using a unique listener domain.
2. Determine whether the application can reach external DNS, HTTP, or both.
3. Choose a harmless, minimal proof-of-concept command whose output fits safely inside the selected channel's character and length constraints.
4. Construct the authorized lab test so the inner command's output is placed into the outbound request (encoded if it contains spaces, newlines, or non-hostname characters).
5. Inspect the external listener logs to verify that the captured subdomain label or HTTP payload actually contains the expected output rather than literal command text.
6. Record the exact evidence separately from interpretation, avoiding publishing live listener domains or sensitive captured data in public notes.

## 6. Technical Analysis

### Why OOB exfiltration is more serious than execution confirmation

| Dimension | Lab 4: OOB Interaction | Lab 5: OOB Data Exfiltration |
|---|---|---|
| Primary question answered | "Did my command execute?" | "What data did my command return?" |
| Information transferred | None (presence of callback only) | Command output (arbitrary readable data within protocol limits) |
| Confidentiality impact | Low/Indirect (confirms execution & egress) | High/Direct (active unauthorized information disclosure) |
| Formatting/encoding needed | None | Yes — must respect DNS/HTTP syntax, length, and case rules |

Even if an application hides all output, runs jobs asynchronously, and exposes no writable web directory, OOB exfiltration demonstrates that **confidentiality is fully compromised** for any data readable by the application's OS account (subject to egress controls).

### Observation vs. interpretation

- **Observation (to be populated with lab evidence):**
  - Request/response capture: `[Add your Burp Suite request/response]`
  - Exact payload used: `[Add the exact payload used in the lab]`
  - External interaction evidence (redacted callback domain / captured output): `[Add observed result]`
  - Screenshot: `[Add screenshot]`
- **Interpretation:** Receiving an external interaction whose subdomain or request content reflects the evaluated output of the inner command confirms both shell execution (including command substitution) and unauthorized off-host data exfiltration.

## 7. Root Cause

The application passes untrusted input directly into a shell command string without separating code from data or validating input. Combined with outbound network access (especially unrestricted DNS resolution), an attacker can move arbitrary readable information off the server silently.

## 8. Impact

- **Active information disclosure:** Extracting command output, environment variables, configuration values, credentials, or file contents readable by the application account.
- **Stealth:** Because data exits via an out-of-band channel (especially DNS), HTTP response logs alone show no sensitive output leaving the application.
- **Broader compromise risk:** Exfiltrated secrets (API keys, database credentials, tokens) can enable lateral movement or deeper application compromise, depending on the environment and privileges.

In this lab, the demonstrated scope is retrieving specific command output via an OOB channel—not claiming broader lateral movement or privilege escalation beyond the lab target.

## 9. Mitigation

- **Primary fix:** Eliminate shell invocation and replace it with native language APIs or safe argument-array process execution (`shell=False`) with strict allowlist validation.
- **Egress filtering:** Block arbitrary outbound DNS/HTTP connections from application servers; route required traffic through tightly controlled proxies or internal-only resolvers with anomaly monitoring.
- **Secret management & least privilege:** Restrict process permissions so the application account can access only the files and credentials strictly necessary for its function.
- **Detection and monitoring:** Monitor DNS query logs for abnormally long subdomain labels, high entropy/encoded hostnames, or high volumes of unique queries to unfamiliar domains.

## 10. Key Takeaways

- **What I learned:** Combining shell command substitution with an outbound network request turns a silent blind command injection into a direct data-exfiltration channel.
- **What to remember:** Protocol constraints matter—DNS labels are length- and character-restricted and often case-insensitive, so encoding and small, targeted reads are essential.
- **How this lab differs from Lab 4:** [Blind OS command injection with out-of-band interaction](./blind-os-command-injection-with-out-of-band-interaction.md) only *confirmed* command execution through an empty callback. This lab *extracts data* from the target through that same out-of-band channel, elevating the demonstrated impact to active information disclosure.

## 11. References

- [PortSwigger Web Security Academy — OS command injection](https://portswigger.net/web-security/os-command-injection)
- [OWASP — OS Command Injection Defense Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/OS_Command_Injection_Defense_Cheat_Sheet.html)
- [MITRE — CWE-78: OS Command Injection](https://cwe.mitre.org/data/definitions/78.html)
- [Topic References](../references.md)
