# Simulating and Securing Log4Shell Exploitation

## Overview

This project is part of Assignment 9 for the *SEAS-8405: Secure Software Engineering* course. It focuses on simulating the exploitation of the Log4Shell vulnerability (CVE-2021-44228) in a controlled environment and applying mitigation techniques. The setup demonstrates a typical Java-based microservice vulnerable to JNDI injection, supported by Docker, a fake LDAP server, and hardened build configurations.

The deliverables include a vulnerable and a hardened version of the application, scripts and configurations, a step-by-step setup guide, and a recorded video demonstration.

---

## Repository Structure

```
├── deliverables/                 # Reports, MITRE mappings, and documentation
├── src/                          # Java source code (vulnerable app)
├── video/
│   └── DC08-CSCI8405_JGDAssignment09.mp4  # Video explanation
├── docker-compose.yml           # Launches app, LDAP, and support services
├── Dockerfile                   # Docker build for Java app
├── fake_ldap.py                 # Malicious LDAP server for exploit
├── pom.xml                      # Default (insecure) build configuration
├── pom_hardened.xml             # Hardened build (secure logging practices)
├── pom_unsecure.xml             # Explicit insecure configuration
└── README_Assignment9.md
```

---

## Execution Summary

The assignment is structured into three key phases:

1. **Vulnerability Simulation**:
   - The application was compiled using the insecure `pom.xml` configuration, which includes vulnerable versions of Log4j.
   - `fake_ldap.py` was used to simulate an attacker-controlled LDAP server.
   - The attack vector involved injecting `${jndi:ldap://...}` in HTTP headers, exploiting the application.

2. **Mitigation and Hardening**:
   - Switched to `pom_hardened.xml` to compile with a secure version of Log4j and disabled JNDI lookups.
   - Hardened the Dockerfile and confirmed no exploit was possible after mitigation.

3. **Validation**:
   - Security posture reassessed via scanning and test payloads.
   - Results confirmed that hardened configuration was not exploitable.

---

## MITRE ATT&CK Mapping

- **Initial Access**: T1190 (Exploit Public-Facing Application)
- **Execution**: T1059 (Command and Scripting Interpreter)
- **Exfiltration**: T1041 (Exfiltration Over C2 Channel)
- **C2 Communication**: T1071 (Application Layer Protocol)

---

## MITRE DEFEND Mapping

- **D3-AVR**: Application Vulnerability Reduction (e.g., upgrading Log4j)
- **D3-MFA**: Mandatory Feature Disablement (disable JNDI lookups)
- **D3-SEA**: Secure Application Configuration (log sanitization)

---

## MITRE RE&CT Mapping

- **R0008**: Patch Vulnerable Services
- **R0013**: Harden Runtime Environment
- **R0026**: Block Inbound Threat Vectors (restrict LDAP traffic)

---

## References

- Apache Software Foundation. (2021). *Log4j Security Vulnerabilities*. Retrieved from https://logging.apache.org/log4j/2.x/security.html
- MITRE ATT&CK Framework. (2024). Retrieved from https://attack.mitre.org/
- MITRE D3FEND Framework. (2024). Retrieved from https://d3fend.mitre.org/
- MITRE RE&CT Framework. (2024). Retrieved from https://www.mitre.org/publications/technical-papers/mitre-react-framework
