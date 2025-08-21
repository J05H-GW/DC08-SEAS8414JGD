# Implementing a Secure IAM Architecture

## Overview

This project was developed for Assignment 8 of the *SEAS-8405: Secure Software Engineering* course and focuses on designing and implementing a secure Identity and Access Management (IAM) architecture. The architecture leverages **Keycloak** as the identity provider and a **Flask-based microservice** as the protected resource server.

The goal of the assignment is to secure a REST API using **OAuth 2.0** and **OpenID Connect (OIDC)** protocols. Only authenticated and authorized users should be able to access the protected endpoints. This setup reflects best practices in modern web security and includes threat modeling using STRIDE, the implementation of mitigation strategies, and a discussion of lessons learned based on industry incidents such as the Okta breach.

The final deliverables include the source code and configuration files, a technical report, and a recorded demonstration video.

---

## Repository Structure

```
├── deliverables/                 # Reports and documentation
├── src/
│   ├── flask-app/               # Flask microservice and dependencies
│   │   ├── app.py
│   │   ├── Dockerfile
│   │   └── requirements.txt
│   ├── docker-compose.yml       # Container orchestration
│   ├── Makefile                 # Automation of setup and teardown
│   └── realm-export.json        # Preconfigured Keycloak realm
├── video/                       # Demonstration walkthrough
│   └── DC08-CSCI8405_JGDAssignment08.mp4
└── README_Assignment8.md
```

---

## Part 1: Environment Setup and Configuration

This part involves the hands-on deployment and configuration of the IAM architecture using Docker Compose. No base code was provided; the implementation was built referencing **lab1**, **lab2**, and **lab3** from the course materials.

### Keycloak Setup

- Keycloak 24.0.3 was deployed in `start-dev` mode via Docker Compose.
- A preloaded realm (`CentralIAM`) was configured using a `realm-export.json` file.
- The realm contains the `intranet` client and a test user named `josh`, which are provisioned automatically at container startup.

### Flask API Protection

- The Flask application was built with Python 3.12 and Flask 3.0.2.
- JWT validation was implemented using `python-jose[cryptography]`, verifying RS256 tokens issued by Keycloak.
- Endpoints distinguish between public and protected routes based on token presence and validity.

### Testing and Automation

- Two main `make` commands streamline the environment setup:
  - `make start`: Builds and launches all services in detached mode.
  - `make reset`: Cleans and fully rebuilds the environment from scratch.
- Token testing was performed using curl/Postman with and without valid tokens.

---

## Part 2: Security Analysis and Best Practices

This part of the assignment focused on documenting the security posture of the IAM setup and proposing improvements using STRIDE threat modeling and mitigation techniques. For a comprehensive technical write-up including detailed threat modeling, mitigation tables, and reflections on real-world breaches, refer to the full document [`IAM_Architecture.md`](deliverables/IAM_Architecture.md).

### STRIDE Threat Modeling

A structured STRIDE analysis was performed focusing on the following areas:

- **Spoofing**: Token impersonation
- **Tampering**: JWT modification
- **Repudiation**: Lack of logging
- **Information Disclosure**: Token leakage
- **Denial of Service**: Token flooding
- **Elevation of Privilege**: Scope/role escalation

These threats were addressed based on the specific token handling, authentication flow, and Keycloak configuration.

### Mitigation Strategies

| Strategy                         | Implementation                                                                 |
|----------------------------------|-------------------------------------------------------------------------------|
| HTTPS everywhere                 | Recommended deployment with TLS-enabled reverse proxy (e.g., Nginx)          |
| Short-lived access tokens        | Configured via Keycloak’s access_token_lifespan                              |
| Refresh token expiration         | Limits abuse using Keycloak’s refresh_token settings                         |
| Token revocation endpoint        | Enabled in Keycloak for session invalidation                                 |
| JWT signature validation         | Enforced with python-jose and public keys from JWKS                          |
| Avoid client-side token storage  | Tokens not stored in local/session storage                                   |
| RBAC via roles                   | Mapped Keycloak roles to application access levels                           |
| Logging and auditing             | Suggested for future implementation (token claim tracking and source IP)     |
| Token binding (optional)         | Recommended use of mTLS or DPoP for advanced scenarios                       |

---

## Part 3: Okta Case Study Reflection

The architecture design drew valuable lessons from Okta’s real-world security incidents, emphasizing the following principles:

- **Avoid over-reliance on static sessions**; enforce expiration and revocation actively.
- **Restrict admin interface exposure**; the use of `start-dev` mode is for testing only.
- **Log token usage** to establish accountability and detect anomalies.

This setup mitigates some of those lessons by enforcing local JWT validation, using ephemeral tokens, and preparing for production-hardening paths like external databases, secure reverse proxies, and access scoping.

---

