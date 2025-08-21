# Securing Containerized Microservices

## Overview

This project was developed as part of Assignment 7 for the course *SEAS-8405: Secure Software Engineering*, and it focuses on securing a vulnerable containerized Python web application. The task simulates a real-world scenario where the student, acting as a cybersecurity architect, must identify and remediate multiple security flaws in a Flask-based microservice application.

The assignment consists of multiple stages: environment setup, vulnerability identification, application and container hardening, threat modeling, secure architecture design, and validation. The final deliverables include a video demonstration, a threat model, a hardening script, and a summary report.

The repository is structured as follows:

```
├── deliverables/
│   ├── summary_report.md
│   └── threat_model.md
├── images/
│   ├── part01/
│   └── part02/
├── scan_results/
├── src/
│   ├── before/
│   ├── hardened/
│   ├── app_analysis.md
│   ├── docker_compose_analysis.md
│   ├── dockerfile_analysis.md
│   └── makefile_analysis.md
├── video/
│   └── assignment_demo.mp4
└── README_Assignment7.md
```

This document will be progressively built to reflect the steps, analysis, and findings throughout the assignment.

---

## Part 1: Environment Setup and Initial Assessment

The first phase of this assignment involved analyzing the provided Python Flask application located in the `src/before/` directory. This version of the app was intentionally left vulnerable in order to simulate a realistic scenario requiring security remediation.

Upon initial inspection, the application was found to contain several serious security issues, including:

- Hardcoded credentials embedded in the source code
- Use of insecure functions like `eval()` which can lead to arbitrary code execution
- Lack of input validation and sanitization
- Exposure of endpoints to external networks without proper access control

These and other vulnerabilities are documented in detail in [`src/app_analysis.md`](src/app_analysis.md), which outlines the specific lines of code, associated risks, and CVE mappings where applicable.

To reproduce and assess the vulnerable environment, the following steps were performed:

- The application was launched using `make start`, spinning up the containerized Flask service.
- Functionality was verified through testing key endpoints:
  - `/` — basic landing page
  - `/ping?ip=8.8.8.8` — executes a ping to the given IP (subject to command injection)
  - `/calculate?expr=2+3` — evaluates arbitrary Python expressions (subject to code injection)

Subsequently, an initial security scan was conducted using:

- `make check` — to identify basic linting and syntax issues
- `make scan` — to detect vulnerabilities in dependencies and base images
- `make host-security` — to analyze host-level configurations and permissions

The outputs of these scans were archived in the `scan_results/` directory for documentation and comparison with later hardened versions.

---

## Part 2: Application and Container Hardening

After assessing the vulnerabilities, the second phase focused on securing both the application and its containerized environment. Multiple hardening steps were applied to ensure secure development practices and infrastructure-level protections.

### Code-Level Remediation

The application code, primarily found in `src/before/app.py`, was refactored to address:

- Removal of hardcoded secrets
- Replacement of the insecure `eval()` function with `ast.literal_eval`
- Input validation and sanitation
- Binding Flask server to `localhost` instead of exposing it publicly

Details of these changes are discussed in [`src/app_analysis.md`](src/app_analysis.md).

### Dockerfile Hardening

The Dockerfile was updated to:

- Use a minimal base image (e.g., `python:3.9-slim`)
- Run the application as a non-root user
- Add a `HEALTHCHECK` directive to monitor service health
- Optionally implement a multi-stage build to reduce image size

A full explanation of these improvements can be found in [`src/dockerfile_analysis.md`](src/dockerfile_analysis.md).

### docker-compose Security Enhancements

The `docker-compose.yml` configuration was hardened with the addition of:

- `read_only` and `security_opt` options
- Resource restrictions via `mem_limit` and `pids_limit`
- Port binding restricted to `127.0.0.1`
- Use of `.env` files to manage secrets securely

These recommendations and implementation details are documented in [`src/docker_compose_analysis.md`](src/docker_compose_analysis.md).

### Makefile Review

The `Makefile` was also reviewed and updated to ensure safe execution of build and scan tasks. The rationale behind these modifications is discussed in [`src/makefile_analysis.md`](src/makefile_analysis.md).

---

## Part 3: Threat Modeling

The third phase of the assignment focused on identifying potential threats and mapping them to relevant security controls. The goal was to create a structured analysis that informs the design of resilient defenses.

### STRIDE Analysis

A STRIDE threat modeling methodology was used to evaluate potential attack vectors across the application. Each category—Spoofing, Tampering, Repudiation, Information Disclosure, Denial of Service, and Elevation of Privilege—was analyzed in the context of the exposed endpoints and data flows.

### MITRE ATT&CK for Containers

The MITRE ATT&CK framework for Containers was also leveraged to map adversarial techniques that could target containerized services. This mapping helped prioritize security measures in the hardened architecture.

### Control Mapping

A control matrix was created to align identified risks with appropriate mitigations, referencing the NIST 800-53 control catalog. This mapping serves as the foundation for a more compliant and defensible system.

All findings and diagrams from this phase are documented in [`deliverables/threat_model.md`](deliverables/threat_model.md).

---

## Part 4: Secure Architecture Implementation

In this phase, the assignment transitioned from analysis to architectural implementation. The goal was to produce a visual and technical representation of the final hardened deployment.

### Architecture Diagram

A high-level system architecture diagram was created to illustrate the secure components and communication flows of the application after hardening. This diagram incorporates segmentation principles, the use of minimal privilege, isolated network namespaces, and proper configuration of runtime policies. It is available at:

[deliverables/architecture_diagram](deliverables/architecture_diagram.png)

### Auto-Hardening Script

A Python script was developed to automate the hardening process across all system configuration files. This script reads the contents of original configuration files located in the `src/before/` directory and generates their hardened counterparts inside a newly created folder named `systemhardened`.

This includes injecting directives such as:

- Non-root user definitions
- `HEALTHCHECK` statements
- Security flags into Docker Compose and Dockerfile configurations

The script supports consistent and repeatable secure builds and is part of the technical tooling delivered with the assignment ([`deliverables/docker_security_fixes.py`](deliverables/docker_security_fixes.py)).

---

## Part 5: Remediation Walkthrough Video

To provide a complete walkthrough of the assignment, a video recording was created and stored under the [`video/`](video/) directory as `DC08-CSCI8405_JGDAssignment07.mp4`.

This video includes:

- The initial state and behavior of the vulnerable application
- Step-by-step remediation of the source code and configuration files
- Explanation of threat modeling outcomes and architectural decisions
- Re-scanning and validation demonstrating the reduction of security risks

Annotations and voiceover commentary are provided to clarify each action taken and to justify the security improvements made throughout the process.

---

## Part 6: Summary Report

The final component of the assignment is a concise summary report outlining the approach, findings, and lessons learned throughout the process. This report synthesizes all phases of the project, including:

- The methodology applied to identify and remediate vulnerabilities
- Improvements made to the application and infrastructure
- Key takeaways regarding container and application security

The summary is available in the [`deliverables/summary_report.md`](deliverables/summary_report.md) file.

---