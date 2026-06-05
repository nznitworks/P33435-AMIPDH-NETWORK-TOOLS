# New Build Mitigation Validation

Generated: 2026-06-02

Source scan file:
- network-health-checker/documents/gsoc/network-health-backend_27542202-development-SNAPSHOT_deafe7e5afe6e14811428e3c56d401140d22d0eb0b14473df154217ffc88b19d_VULNERABILITIES.csv

Validation target:
- Local rebuilt image: network-health-backend:local
- Local scanner evidence: /tmp/trivy-network-health-backend-local.tsv

## Runtime Evidence (new build)
- Python: 3.11.13
- pip: 26.1
- fastapi: 0.136.3
- starlette: 0.49.1
- idna: 3.17
- requests: not installed
- pytest: not installed

## CVE Mitigation Status Against New Build

| CVE | CSV Package@Version | Local Status | Notes |
|---|---|---|---|
| CVE-2026-7210 | python@3.9.25-7.el9_8 | Mitigated | Not present in local Trivy output. |
| CVE-2026-45409 | idna@2.10 | Mitigated | Local image has idna 3.17. |
| CVE-2026-6357 | pip@22.3.1 | Mitigated | Local image has pip 26.1. |
| CVE-2025-8869 | pip@22.3.1 | Mitigated | Not present in local Trivy output. |
| CVE-2026-3219 | pip@22.3.1 | Mitigated | Not present in local Trivy output. |
| CVE-2026-25645 | requests@2.25.1 | Still present (reclassified) | Present in local Trivy output but mapped to python3-pip-wheel and python3.11-pip-wheel RPM packages, not python requests package in runtime Python site-packages. |
| CVE-2026-1703 (LOW) | pip@22.3.1 | Mitigated | Not present in local Trivy output. |
| CVE-2023-5752 (LOW) | pip@22.3.1 | Mitigated | Not present in local Trivy output. |

## Conclusion
- Most vulnerabilities from the new CSV are mitigated in the new local build.
- Remaining finding: CVE-2026-25645 is still detected in base OS pip wheel RPM packages.
- This remaining finding is base-image package related and not caused by runtime app dependencies currently installed in the container.
