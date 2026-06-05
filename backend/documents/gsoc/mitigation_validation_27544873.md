# Mitigation Validation - Snapshot 27544873

Generated: 2026-06-02

Source file:
- network-health-checker/documents/gsoc/network-health-backend_27544873-development-SNAPSHOT_7ddd20eab00f55441f1ab455a8d7de0be26923f9ad798f44075178ea2c0a0ed6_VULNERABILITIES.csv

Validation target:
- local image: network-health-backend:local
- image digest: sha256:1db63b3f8e98aba919afeb58cab56d5c93281352ade73d6e8db08d8970a05271

## Runtime Package Evidence
- Python: 3.11.13
- pip: 26.1
- setuptools: 82.0.1
- idna: 3.17
- fastapi: 0.136.3
- starlette: 0.49.1

## CVE Validation Matrix

| CVE | CSV package@version | Fixed in | Local verdict | Notes |
|---|---|---|---|---|
| CVE-2026-7210 | python@3.9.25-7.el9_8 | 3.15.0 | Mitigated | Not present in local Trivy output. |
| CVE-2025-47273 | setuptools@65.5.1 | 78.1.1 | Mitigated | Local setuptools is 82.0.1; not present in local Trivy output. |
| CVE-2024-6345 | setuptools@65.5.1 | 70.0.0 | Mitigated | Local setuptools is 82.0.1; not present in local Trivy output. |
| CVE-2026-45409 | idna@2.10 | 3.15 | Mitigated | Local idna is 3.17; not present in local Trivy output. |
| CVE-2026-25645 | requests@2.25.1 | 2.33.0 | Not mitigated in base layer | Still present in local Trivy output, mapped to python3-pip-wheel and python3.11-pip-wheel RPM packages. |

## Conclusion
- 4 of 5 vulnerabilities from snapshot 27544873 are mitigated in the current local build.
- The remaining finding is CVE-2026-25645, still detected from base OS pip wheel RPM packages.
- This residual finding matches the current whitelist strategy and base-image dependency constraint behavior.
