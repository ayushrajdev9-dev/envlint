# envlint

[![CI](https://github.com/ayushrajdev9-dev/envlint/actions/workflows/ci.yml/badge.svg)](https://github.com/ayushrajdev9-dev/envlint/actions/workflows/ci.yml)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/downloads/)
[![Zero Dependencies](https://img.shields.io/badge/dependencies-0-brightgreen.svg)](#install)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**Zero-dependency `.env` validator and `.env.example` drift checker for local dev, Docker, and CI/CD.**

Catch missing environment variables, duplicate keys, placeholder secrets (`changeme`), malformed URLs, and non-numeric ports before you deploy.

## Install

```bash
pip install .
```

## Quickstart

```bash
envlint check .env --example .env.example --strict
envlint check .env.prod --format json --fail-on-warning
```

## Rules

| Code | Severity | Check |
| --- | --- | --- |
| `ENV001` | error | Missing `=` delimiter |
| `ENV002` | error | Invalid key name |
| `ENV003` | warning | Duplicate key definition |
| `ENV004` | warning | Empty value |
| `ENV005` | warning/error | Placeholder value (`changeme`, `todo`, `xxx`) |
| `ENV006` | warning | Short secret value (<12 chars) |
| `ENV007` | error | Non-numeric `*_PORT` |
| `ENV008` | error | `*_URL` missing URI scheme |
| `ENV101` | error | Missing key required by `.env.example` |
| `ENV102` | warning | Undocumented key not in `.env.example` |

## License

MIT © [Ayush Rajdev](https://github.com/ayushrajdev9-dev)
