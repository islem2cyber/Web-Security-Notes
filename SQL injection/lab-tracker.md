# SQL Injection Lab Tracker

This tracker is the authoritative progress record for the PortSwigger Web Security Academy SQL Injection labs in this repository.

## Labs

| # | Official lab title | Difficulty | Status | Documentation |
|---:|---|---|---|---|
| 1 | SQLi vulnerability in WHERE clause | Apprentice | COMPLETED | [Notes](./basic-sqli.md) |
| 2 | SQLi vulnerability allowing login bypass | Apprentice | COMPLETED | [Notes](./basic-sqli.md) |
| 3 | Querying database type and version on Oracle | Practitioner | COMPLETED | [Notes](./union-attacks.md) |
| 4 | Querying database type and version on MySQL and Microsoft | Practitioner | COMPLETED | [Notes](./union-attacks.md) |
| 5 | Listing database contents on non-Oracle databases | Practitioner | COMPLETED | [Notes](./union-attacks.md) |
| 6 | Listing database contents on Oracle | Practitioner | COMPLETED | [Notes](./union-attacks.md) |
| 7 | UNION attack, determining number of columns | Practitioner | COMPLETED | [Notes](./union-attacks.md) |
| 8 | UNION attack, finding a column containing text | Practitioner | COMPLETED | [Notes](./union-attacks.md) |
| 9 | UNION attack, retrieving data from other tables | Practitioner | COMPLETED | [Notes](./union-attacks.md) |
| 10 | UNION attack, retrieving multiple values in single column | Practitioner | COMPLETED | [Notes](./union-attacks.md) |
| 11 | Blind SQLi with conditional responses | Practitioner | COMPLETED | [Notes](./blind-sqli.md) |
| 12 | Blind SQLi with conditional errors | Practitioner | COMPLETED | [Notes](./blind-sqli.md) |
| 13 | Visible error-based SQLi | Practitioner | COMPLETED | [Notes](./blind-sqli.md) |
| 14 | Blind SQLi with time delays | Practitioner | COMPLETED | [Notes](./blind-sqli.md) |
| 15 | Blind SQLi with time delays and information retrieval | Practitioner | COMPLETED | [Notes](./blind-sqli.md) |
| 16 | Blind SQLi with out-of-band interaction | Practitioner | SKIPPED | [Notes](./blind-sqli.md) |
| 17 | Blind SQLi with out-of-band data exfiltration | Practitioner | SKIPPED | [Notes](./blind-sqli.md) |
| 18 | SQLi with filter bypass via XML encoding | Practitioner | COMPLETED | [Notes](./filter-bypass.md) |

## Progress summary

| Difficulty | Completed | Postponed | Skipped | Implementation Pending | Total |
|---|---:|---:|---:|---:|---:|
| Apprentice | 2 | 0 | 0 | 0 | 2 |
| Practitioner | 14 | 0 | 2 | 0 | 16 |
| **Total** | **16** | **0** | **2** | **0** | **18** |

- Completed: 16/18
- Skipped: 2/18 (labs 16 and 17 require Burp Suite Professional / Burp Collaborator)
- Postponed: 0
- Implementation Pending: 0

## Skipped labs

| # | Lab | Difficulty | Status | Reason |
|---:|---|---|---|---|
| 16 | Blind SQLi with out-of-band interaction | Practitioner | SKIPPED | Requires Burp Collaborator (Burp Suite Professional). |
| 17 | Blind SQLi with out-of-band data exfiltration | Practitioner | SKIPPED | Requires Burp Collaborator (Burp Suite Professional). |

These two skipped labs are not marked completed. No solutions or lab-specific observations are claimed for them.

## Notes

- Titles above preserve the recorded entries migrated from the original `SQL injection/README.md`.
- Note links point to the grouped topic files; individual per-lab writeups have not been split out and no missing request captures or screenshots have been invented.
