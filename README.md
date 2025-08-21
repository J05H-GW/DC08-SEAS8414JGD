# DC08 SEAS 8405 – Assignments Summary
## Cybersecurity Architecture


This repository contains the deliverables for three key assignments from the SEAS 8405 course. Each assignment explores a specific security topic and includes both implementation and documentation components.

---

### 📘 Homework 7 – Securing a Vulnerable Flask App

**Summary**:  
In this assignment, we analyzed a vulnerable Flask application and applied secure coding practices to mitigate common security flaws. The task included hardening the source code and Docker environment, removing hardcoded secrets, and applying safe input handling techniques.

**Main Files**:
- [`docker_security_fixes.py`](https://github.com/J05H-GW/DC08-SEAS8405JGD/blob/main/homework7/docker_security_fixes.py) – Python script to patch insecure configurations.
- [`app_secure.py`](https://github.com/J05H-GW/DC08-SEAS8405JGD/blob/main/homework7/app_secure.py) – Hardened version of the Flask app.
- [`README_HW7.md`](https://github.com/J05H-GW/DC08-SEAS8405JGD/blob/main/homework7/README_HW7.md) – Documentation of changes and security enhancements.

---

### 🔐 Homework 8 – Identity and Access Management with Keycloak

**Summary**:  
This task involved deploying a secure Identity and Access Management (IAM) system using **Keycloak** and integrating it with a protected Flask application. It includes configuration of OpenID Connect (OIDC), role-based access control, and Docker deployment.

**Main Files**:
- [`docker-compose.yml`](https://github.com/J05H-GW/DC08-SEAS8405JGD/blob/main/homework8/docker-compose.yml) – Docker setup for the IAM environment.
- [`README_HW8.md`](https://github.com/J05H-GW/DC08-SEAS8405JGD/blob/main/homework8/README_HW8.md) – Step-by-step setup instructions and description of IAM integration.

---

### 💣 Homework 9 – Log4Shell Exploitation and Mitigation

**Summary**:  
This assignment simulates the Log4Shell vulnerability (CVE-2021-44228), showing how it can be exploited in a Java-based application. It includes setting up a malicious LDAP server, observing the exploit, and applying mitigation strategies. The task also includes mapping the attack to the MITRE ATT&CK and DEFEND frameworks.

**Main Files**:
- [`log4shell-demo/`](https://github.com/J05H-GW/DC08-SEAS8405JGD/tree/main/homework9/log4shell-demo) – Java Spring Boot vulnerable app setup.
- [`attack_server/`](https://github.com/J05H-GW/DC08-SEAS8405JGD/tree/main/homework9/attack_server) – Python-based LDAP server for simulating the attack.
- [`README_HW9.md`](https://github.com/J05H-GW/DC08-SEAS8405JGD/blob/main/homework9/README_HW9.md) – Full documentation of the attack scenario and mitigation steps.
- [`MITRE_Mapping.md`](https://github.com/J05H-GW/DC08-SEAS8405JGD/blob/main/homework9/MITRE_Mapping.md) – Mapping to ATT&CK and DEFEND frameworks.

---

#### 🔗 Repository

All materials are available at:  
[https://github.com/J05H-GW/DC08-SEAS8405JGD](https://github.com/J05H-GW/DC08-SEAS8405JGD)


