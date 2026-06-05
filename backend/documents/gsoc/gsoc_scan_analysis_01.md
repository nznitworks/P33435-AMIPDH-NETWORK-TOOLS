# GSOC Scan Analysis Report

**Generated**: 2026-06-02 19:03:57

## Executive Summary

### Vulnerability Summary
- **Critical**: 1
- **High**: 1
- **Medium**: 8
- **Total**: 10

### Compliance Summary
- **High**: 0
- **Medium**: 1
- **Total**: 1

### Risk Assessment
⚠️ **HIGH RISK**: Critical or high severity vulnerabilities detected. Immediate action required.

---

## Vulnerability Findings

### CVE-2026-7210 - python

**Severity**: CRITICAL | **CVSS**: 9.8

**Package**: python 3.9.25-7.el9_8

**Status**: fixed in 3.15.0

**Discovered**: 2026-06-01T23:27:08Z

**Reference**: https://nvd.nist.gov/vuln/detail/CVE-2026-7210

#### Recommended Mitigation

**Upgrade to version 3.15.0** as indicated in the scan results. Review vendor advisory: [https://nvd.nist.gov/vuln/detail/CVE-2026-7210](https://nvd.nist.gov/vuln/detail/CVE-2026-7210)

#### Resource Impact

- **Package Impact**: Direct impact on package: **python** version 3.9.25-7.el9_8
- **Container Impact**: **Base image impact**: python is a base system component. Requires base image update or rebuild.
- **Kubernetes Impact**: **Deployment impact**: All pods using this container image are affected. Rolling update required across all deployments/statefulsets.

---

### CVE-2025-62727 - starlette

**Severity**: HIGH | **CVSS**: 7.5

**Package**: starlette 0.46.2

**Description**: Starlette is a lightweight ASGI framework/toolkit. Starting in version 0.39.0 and prior to version 0.49.1 , an unauthenticated attacker can send a crafted HTTP Range header that triggers quadratic-time processing in Starlette\'s FileResponse Range parsing/merging logic. This enables CPU exhaustion per request, causing denial‑of‑service for endpoints serving files (e.g., StaticFiles or any use of FileResponse). This vulnerability is fixed in 0.49.1.

**Status**: fixed in 0.49.1

**Published**: 2025-10-28T21:15:40Z

**Discovered**: 2026-06-01T23:27:08Z

**Reference**: https://nvd.nist.gov/vuln/detail/CVE-2025-62727

#### Recommended Mitigation

**Upgrade to version 0.49.1** as indicated in the scan results. Review vendor advisory: [https://nvd.nist.gov/vuln/detail/CVE-2025-62727](https://nvd.nist.gov/vuln/detail/CVE-2025-62727)

#### Resource Impact

- **Package Impact**: Direct impact on package: **starlette** version 0.46.2
- **Container Impact**: **Application layer impact**: starlette is an application framework dependency. Update requirements.txt and rebuild image.
- **Kubernetes Impact**: **Deployment impact**: Application pods require redeployment. Consider canary deployment to test fix.

---

### CVE-2026-28390 - openssl

**Severity**: MEDIUM | **CVSS**: 7.5

**Package**: openssl 1:3.5.5-2.el9_8

**Description**: Issue summary: During processing of a crafted CMS EnvelopedData message with KeyTransportRecipientInfo a NULL pointer dereference can happen.  Impact summary: Applications that process attacker-controlled CMS data may crash before authentication or cryptographic operations occur resulting in Denial of Service.  When a CMS EnvelopedData message that uses KeyTransportRecipientInfo with RSA-OAEP encryption is processed, the optional parameters field of RSA-OAEP SourceFunc algorithm identifier is examined without checking for its presence. This results in a NULL pointer dereference if the field is missing.  Applications and services that call CMS_decrypt() on untrusted input (e.g., S/MIME processing or CMS-based protocols) are vulnerable.  The FIPS modules in 3.6, 3.5, 3.4, 3.3 and 3.0 are not affected by this issue, as the affected code is outside the OpenSSL FIPS module boundary.

**Status**: fixed in 1:3.5.5-3.el9_8

**Published**: 2026-04-07T22:16:21Z

**Discovered**: 2026-06-01T23:27:08Z

**Reference**: https://access.redhat.com/errata/RHSA-2026:22312

#### Recommended Mitigation

**Upgrade to version 1:3.5.5-3.el9_8** as indicated in the scan results. Review vendor advisory: [https://access.redhat.com/errata/RHSA-2026:22312](https://access.redhat.com/errata/RHSA-2026:22312)

#### Resource Impact

- **Package Impact**: Direct impact on package: **openssl** version 1:3.5.5-2.el9_8
- **Container Impact**: **Base image impact**: openssl is a base system component. Requires base image update or rebuild.
- **Kubernetes Impact**: **Deployment impact**: All pods using this container image are affected. Rolling update required across all deployments/statefulsets.

---

### CVE-2026-45409 - idna

**Severity**: MEDIUM | **CVSS**: 6.9

**Package**: idna 2.10

**Status**: fixed in 3.15

**Discovered**: 2026-06-01T23:27:08Z

**Reference**: https://nvd.nist.gov/vuln/detail/CVE-2026-45409

#### Recommended Mitigation

**Upgrade to version 3.15** as indicated in the scan results. Review vendor advisory: [https://nvd.nist.gov/vuln/detail/CVE-2026-45409](https://nvd.nist.gov/vuln/detail/CVE-2026-45409)

#### Resource Impact

- **Package Impact**: Direct impact on package: **idna** version 2.10
- **Container Impact**: **Dependency impact**: idna is a runtime dependency. Update package manifest and rebuild container image.
- **Kubernetes Impact**: **Deployment impact**: Affected pods need redeployment with updated image.

---

### CVE-2025-71176 - pytest

**Severity**: MEDIUM | **CVSS**: 6.8

**Package**: pytest 8.4.1

**Description**: pytest through 9.0.2 on UNIX relies on directories with the /tmp/pytest-of-{user} name pattern, which allows local users to cause a denial of service or possibly gain privileges.

**Status**: fixed in 9.0.3

**Published**: 2026-01-22T05:16:17Z

**Discovered**: 2026-06-01T23:27:08Z

**Reference**: https://nvd.nist.gov/vuln/detail/CVE-2025-71176

#### Recommended Mitigation

**Upgrade to version 9.0.3** as indicated in the scan results. Review vendor advisory: [https://nvd.nist.gov/vuln/detail/CVE-2025-71176](https://nvd.nist.gov/vuln/detail/CVE-2025-71176)

#### Resource Impact

- **Package Impact**: Direct impact on package: **pytest** version 8.4.1
- **Container Impact**: **Dependency impact**: pytest is a runtime dependency. Update package manifest and rebuild container image.
- **Kubernetes Impact**: **Deployment impact**: Affected pods need redeployment with updated image.

---

### CVE-2026-6357 - pip

**Severity**: MEDIUM | **CVSS**: 5.8

**Package**: pip 22.3.1

**Description**: pip prior to version 26.1 would run self-update check functionality after installing wheel files which required importing well-known Python modules names. These module imports were intentionally deferred to increase startup time of the pip CLI. The patch changes self-update functionality to run before wheels are installed to prevent newly-installed modules from being imported shortly after the installation of a wheel package. Users should still review package contents prior to installation.

**Status**: fixed in 26.1

**Published**: 2026-04-27T15:16:20Z

**Discovered**: 2026-06-01T23:27:08Z

**Reference**: https://nvd.nist.gov/vuln/detail/CVE-2026-6357

#### Recommended Mitigation

**Upgrade to version 26.1** as indicated in the scan results. Review vendor advisory: [https://nvd.nist.gov/vuln/detail/CVE-2026-6357](https://nvd.nist.gov/vuln/detail/CVE-2026-6357)

#### Resource Impact

- **Package Impact**: Direct impact on package: **pip** version 22.3.1
- **Container Impact**: **Dependency impact**: pip is a runtime dependency. Update package manifest and rebuild container image.
- **Kubernetes Impact**: **Deployment impact**: Affected pods need redeployment with updated image.

---

### CVE-2025-8869 - pip

**Severity**: MEDIUM | **CVSS**: 5.3

**Package**: pip 22.3.1

**Description**: When extracting a tar archive pip may not check symbolic links point into the extraction directory if the tarfile module doesn\'t implement PEP 706. Note that upgrading pip to a \"fixed\" version for this vulnerability doesn\'t fix all known vulnerabilities that are remediated by using a Python version that implements PEP 706.  Note that this is a vulnerability in pip\'s fallback implementation of tar extraction for Python versions that don\'t implement PEP 706 and therefore are not secure to all vulnerabilities in the Python \'tarfile\' module. If you\'re using a Python version that implements PEP 706 then pip doesn\'t use the \"vulnerable\" fallback code.  Mitigations include upgrading to a version of pip that includes the fix, upgrading to a Python version that implements PEP 706 (Python >=3.9.17, >=3.10.12, >=3.11.4, or >=3.12), applying the linked patch, or inspecting source distributions (sdists) before installation as is already a best-practice.

**Status**: fixed in 25.3

**Published**: 2025-09-24T15:15:41Z

**Discovered**: 2026-06-01T23:27:08Z

**Reference**: https://nvd.nist.gov/vuln/detail/CVE-2025-8869

#### Recommended Mitigation

**Upgrade to version 25.3** as indicated in the scan results. Review vendor advisory: [https://nvd.nist.gov/vuln/detail/CVE-2025-8869](https://nvd.nist.gov/vuln/detail/CVE-2025-8869)

#### Resource Impact

- **Package Impact**: Direct impact on package: **pip** version 22.3.1
- **Container Impact**: **Dependency impact**: pip is a runtime dependency. Update package manifest and rebuild container image.
- **Kubernetes Impact**: **Deployment impact**: Affected pods need redeployment with updated image.

---

### CVE-2025-54121 - starlette

**Severity**: MEDIUM | **CVSS**: 5.3

**Package**: starlette 0.46.2

**Description**: Starlette is a lightweight ASGI (Asynchronous Server Gateway Interface) framework/toolkit, designed for building async web services in Python. In versions 0.47.1 and below, when parsing a multi-part form with large files (greater than the default max spool size) starlette will block the main thread to roll the file over to disk. This blocks the event thread which means the application can\'t accept new connections. The UploadFile code has a minor bug where instead of just checking for self._in_memory, the logic should also check if the additional bytes will cause a rollover. The vulnerability is fixed in version 0.47.2.

**Status**: fixed in 0.47.2

**Published**: 2025-07-21T20:15:41Z

**Discovered**: 2026-06-01T23:27:08Z

**Reference**: https://nvd.nist.gov/vuln/detail/CVE-2025-54121

#### Recommended Mitigation

**Upgrade to version 0.47.2** as indicated in the scan results. Review vendor advisory: [https://nvd.nist.gov/vuln/detail/CVE-2025-54121](https://nvd.nist.gov/vuln/detail/CVE-2025-54121)

#### Resource Impact

- **Package Impact**: Direct impact on package: **starlette** version 0.46.2
- **Container Impact**: **Application layer impact**: starlette is an application framework dependency. Update requirements.txt and rebuild image.
- **Kubernetes Impact**: **Deployment impact**: Application pods require redeployment. Consider canary deployment to test fix.

---

### CVE-2026-3219 - pip

**Severity**: MEDIUM | **CVSS**: 5

**Package**: pip 22.3.1

**Description**: pip handles concatenated tar and ZIP files as ZIP files regardless of filename or whether a file is both a tar and ZIP file. This behavior could result in confusing installation behavior, such as installing \"incorrect\" files according to the filename of the archive. New behavior only proceeds with installation if the file identifies uniquely as a ZIP or tar archive, not as both.

**Status**: fixed in 26.1

**Published**: 2026-04-20T16:16:45Z

**Discovered**: 2026-06-01T23:27:08Z

**Reference**: https://nvd.nist.gov/vuln/detail/CVE-2026-3219

#### Recommended Mitigation

**Upgrade to version 26.1** as indicated in the scan results. Review vendor advisory: [https://nvd.nist.gov/vuln/detail/CVE-2026-3219](https://nvd.nist.gov/vuln/detail/CVE-2026-3219)

#### Resource Impact

- **Package Impact**: Direct impact on package: **pip** version 22.3.1
- **Container Impact**: **Dependency impact**: pip is a runtime dependency. Update package manifest and rebuild container image.
- **Kubernetes Impact**: **Deployment impact**: Affected pods need redeployment with updated image.

---

### CVE-2026-25645 - requests

**Severity**: MEDIUM | **CVSS**: 4.7

**Package**: requests 2.25.1

**Description**: Requests is a HTTP library. Prior to version 2.33.0, the `requests.utils.extract_zipped_paths()` utility function uses a predictable filename when extracting files from zip archives into the system temporary directory. If the target file already exists, it is reused without validation. A local attacker with write access to the temp directory could pre-create a malicious file that would be loaded in place of the legitimate one. Standard usage of the Requests library is not affected by this vulnerability. Only applications that call `extract_zipped_paths()` directly are impacted. Starting in version 2.33.0, the library extracts files to a non-deterministic location. If developers are unable to upgrade, they can set `TMPDIR` in their environment to a directory with restricted write access.

**Status**: fixed in 2.33.0

**Published**: 2026-03-25T17:16:52Z

**Discovered**: 2026-06-01T23:27:08Z

**Reference**: https://nvd.nist.gov/vuln/detail/CVE-2026-25645

#### Recommended Mitigation

**Upgrade to version 2.33.0** as indicated in the scan results. Review vendor advisory: [https://nvd.nist.gov/vuln/detail/CVE-2026-25645](https://nvd.nist.gov/vuln/detail/CVE-2026-25645)

#### Resource Impact

- **Package Impact**: Direct impact on package: **requests** version 2.25.1
- **Container Impact**: **Dependency impact**: requests is a runtime dependency. Update package manifest and rebuild container image.
- **Kubernetes Impact**: **Deployment impact**: Affected pods need redeployment with updated image.

---

## Compliance Findings

### 408 - (CIS_Docker_v1.5.0 - 4.8) Remove setuid and setgid permissions in images

**Severity**: MEDIUM

**Description**: Removing setuid and setgid permissions in images can prevent privilege escalation attacks within containers.

#### Recommended Mitigation

Remove setuid and setgid permissions from binaries in the container image. Update Dockerfile to include: `RUN find / -perm /6000 -type f -exec chmod a-s {} \; || true`

#### Resource Impact

- **Package Impact**: N/A - Compliance finding is configuration-based
- **Container Impact**: **Container image**: Requires Dockerfile modification and image rebuild to remove setuid/setgid permissions.
- **Kubernetes Impact**: **Deployment impact**: New image version needs to be deployed. Update image tag in deployment manifests.

---

## Prioritized Remediation Plan

### Quick Wins (Immediate - 1-3 days)

- **CVE-2026-7210**: Upgrade python from 3.9.25-7.el9_8 to 3.15.0
- **CVE-2025-62727**: Upgrade starlette from 0.46.2 to 0.49.1
- **CVE-2026-28390**: Upgrade openssl from 1:3.5.5-2.el9_8 to 1:3.5.5-3.el9_8

### Critical Path (High Priority - 1 week)

- **CVE-2026-7210** (CRITICAL): python - ...
- **CVE-2025-62727** (HIGH): starlette - Starlette is a lightweight ASGI framework/toolkit. Starting in version 0.39.0 and prior to version 0...

### Long-term Mitigation (2-4 weeks)

- All vulnerabilities have available fixes

### Compliance Remediation

- **408**: (CIS_Docker_v1.5.0 - 4.8) Remove setuid and setgid permissions in images

---

## Metadata

### Source Files Processed

- network-health-backend_27521174-development-SNAPSHOT_e0bb03db89a32780b4126284c624d26e816e92793a31e2f3c8dfd2469613b72a_VULNERABILITIES.csv
- network-health-backend_27521174-development-SNAPSHOT_e0bb03db89a32780b4126284c624d26e816e92793a31e2f3c8dfd2469613b72a_COMPLIANCES.csv

### Assumptions and Notes

- All CSV files processed successfully
- Severity filtering: CRITICAL, HIGH, and MEDIUM only
- De-duplication applied using CVE + package composite key
- Resource impact analysis based on package type and scope

