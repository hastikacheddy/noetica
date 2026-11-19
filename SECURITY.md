# Security Policy

NOETICA is a computational research codebase. It does **not** control any
neural interface, stimulator or medical device. Even so, two classes of
issue are treated as security-relevant:

1. **Software vulnerabilities** — e.g. unsafe deserialisation, integrity-check
   bypasses in `noetica.communication` / `noetica.security`, dependency
   vulnerabilities, secrets accidentally committed.
2. **Data-protection issues** — e.g. any committed file that contains, or
   could be used to re-identify, human-subject data (neural recordings,
   psychophysical responses linked to individuals, health information).

## Reporting a vulnerability

Please **do not open a public issue**.

- Preferred: use GitHub's *Report a vulnerability* button (private security
  advisory) on the repository's **Security** tab.
- Include: affected component and version/commit, reproduction steps, impact
  assessment, and whether the issue involves human-subject data.

We aim to acknowledge reports within 5 working days and to agree a
disclosure timeline with the reporter. Credit is given unless you request
otherwise.

## Human-subject data exposure

If you discover human-subject data in the repository or its history:

1. Report privately as above, marked **URGENT – DATA EXPOSURE**.
2. Do not copy, download or redistribute the data.
3. Maintainers will remove the data, rewrite history where necessary, and
   notify the data controller / responsible ethics body.

## Scope boundaries

Requests for, or contributions of, procedures for self-administered or
unsupervised neural or electrical stimulation are out of scope for this
project and will be declined. See [docs/ethics-and-safety.md](docs/ethics-and-safety.md),
which also contains the project's threat model.

## Supported versions

Only the `main` branch is supported during the pre-release (0.x) phase.
