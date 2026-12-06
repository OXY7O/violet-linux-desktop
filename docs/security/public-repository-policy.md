# Public Repository Data Handling Policy

## Principle

Public configuration, private runtime data. This repository contains reusable, machine-independent code and documentation only.

## Publication boundaries

- Publish reusable dotfiles, package manifests, roles, generic runbooks, design assets and sanitized PASS/FAIL results.
- Use fictional example identities (operator and oxy7-orbital), reserved documentation addresses such as 192.0.2.10, and example.invalid for domain placeholders.
- Never publish actual usernames, personal names in content, real hostnames, IP or MAC addresses, Wi-Fi SSIDs, device identifiers, serial numbers, raw inventory, corporate VPN endpoints, private repositories or internal infrastructure details.
- Never publish secrets, private keys, tokens, certificates used for authentication, kubeconfigs, Wi-Fi profiles, shell history, browser profiles or unsanitized logs/screenshots.
- Keep machine-local overrides, encrypted backups and raw evidence outside the repository. Use variables or local configuration references instead of hardcoded machine identifiers.
- Apply the same rules to issues, PR descriptions, comments, workflow logs, artifacts, commit messages and images.

## Review gate

Before publishing, review staged changes and image contents, inspect commit metadata for unintended email disclosure, and run an approved secret scanner. Ignore rules are a convenience, not a security boundary; scanners cannot reliably detect every sensitive identifier. Do not use force-add for private material. If sensitive data is exposed, rotate affected secrets and follow the appropriate incident and history-remediation process.

## Evidence

Record only the check name, generic result (PASS/FAIL/PENDING) and non-sensitive remediation summary. Do not attach raw terminal output to public issues.
