# Homework 8 - Secure IAM Architecture

## Part 1: IAM Architecture Implementation

### 1. Development Environment and Tools Used

- **Language**: Python 3.12
- **Web Framework**: Flask 3.0.2
- **Identity Provider**: Keycloak 24.0.3 (in `start-dev` mode)
- **Security Protocol**: OAuth 2.0 with OpenID Connect (OIDC)
- **Containers**: Docker and Docker Compose
- **Key Libraries**:
  - `python-jose[cryptography]` for local JWT validation (RS256 signature)
  - `requests` to fetch public keys from Keycloak

### 2. Project Structure

```
project/
├── deliverables/                       # Reports, documentation, supporting files
├── src/
│   ├── flask-app/
│   │   ├── app.py                      # Flask microservice (API)
│   │   ├── Dockerfile                  # Docker image for Flask app
│   │   └── requirements.txt            # Python dependencies
│   ├── docker-compose.yml              # Container orchestration
│   ├── Makefile                        # Automation of build/run tasks
│   └── realm-export.json               # Keycloak realm configuration
├── video/	                        # Demo or walkthrough video
│   ├── DC08-CSCI8405_JGDAssignment08.mp4
```

### 3. Workflow Description

The project supports two main `make` commands that manage the environment setup:

- `make start`: Launches the environment using `docker-compose up -d`, building the images if necessary and starting both Keycloak and Flask services in detached mode. This is the typical command for development startup.
- `make reset`: Performs a full reset of the environment. This command:

  - Stops and removes all running containers and volumes
  - Rebuilds the Docker images for Flask and Keycloak
  - Starts all services from a clean state

**Workflow Steps:**

1. **Initialize the Environment**: The user initiates the environment setup by executing `make start` from the root directory. This command triggers Docker Compose to build and start the required containers for Keycloak and the Flask application. All services run in the background, making the environment ready for interaction without additional configuration steps.
2. **Access the Identity Provider**: Once containers are running, the user navigates to `http://localhost:8080` to access the Keycloak administration console. Keycloak runs in `start-dev` mode, allowing for easy local testing and immediate access without SSL or custom database integration.
3. **Use Preloaded Realm Configuration**: Unlike a manual setup, this system leverages a preconfigured realm using the `realm-export.json` file. This file is mounted into the Keycloak container and imported during startup. It automatically provisions the `CentralIAM` realm, the `intranet` client, and a test user named `josh`. Therefore, no manual creation is required at this step—this is seamlessly handled by Docker Compose during initialization.
4. **Request an Access Token**: To authenticate with the secured Flask API, the user requests an OAuth 2.0 `access_token` from Keycloak using the Resource Owner Password Credentials (ROPC) flow. This can be done via `curl` or Postman. The request includes the user's credentials and client ID, and the response contains a signed JWT.
5. **Send Authenticated Requests**: With the `access_token` obtained, the user interacts with the Flask API hosted at `http://localhost:5000/`. Requests include an `Authorization: Bearer <token>` header. The token is validated locally by the Flask app using Keycloak's public key, verifying its authenticity and expiration.
6. **Token Validation Process**: The Flask application uses the `python-jose` library to decode and validate JWTs signed with the RS256 algorithm. It fetches the JWKS (JSON Web Key Set) from Keycloak’s `.well-known` endpoint and uses it to perform signature verification and expiration checks. This eliminates the need for backend introspection and improves performance.
7. **Test the Unprotected Route**: Finally, the user confirms that the static file `/index.html` is accessible without a token. This serves as a test case for unauthenticated endpoints and validates the API’s routing behavior.

---

## Part 2: Threat Modeling with STRIDE (Authentication, Authorization, Token Management)

The STRIDE model is applied here to analyze threats targeting **authentication**, **authorization**, and **token management**:

| Category                   | Threat                | Description                                                                  |
| -------------------------- | --------------------- | ---------------------------------------------------------------------------- |
| **Spoofing**               | Token impersonation   | An attacker reuses a stolen token to access protected endpoints              |
| **Tampering**              | JWT modification      | Tokens intercepted and modified in transit or during storage                 |
| **Repudiation**            | Lack of logging       | Users deny their actions due to the absence of proper token usage logs       |
| **Information Disclosure** | Token leakage         | Exposure of tokens in URL parameters, browser storage, or insecure transport |
| **Denial of Service**      | Token flooding        | Automated requests with expired/invalid tokens consume API resources         |
| **Elevation of Privilege** | Scope/role escalation | Attacker crafts a JWT with elevated privileges to bypass authorization       |

These threats are exacerbated in development environments with permissive configurations (e.g., `CORS=*`, lack of HTTPS, or long-lived tokens).

The STRIDE model provides a systematic approach to identifying and classifying threats in IAM systems. In the context of this project, the most relevant threats emerge from the handling of tokens and identity claims.

- **Spoofing** arises when an attacker gains unauthorized access by presenting a stolen token. Without adequate token expiration, revocation, and validation, impersonation becomes trivial. This can be especially dangerous in systems where tokens are shared or stored insecurely.

- **Tampering** refers to the manipulation of a token’s payload or signature to forge identity or permissions. Although RS256 signatures mitigate this, the token must always be validated cryptographically using trusted keys to prevent misuse.

- **Repudiation** issues occur when users deny having made certain API calls. Without proper logging mechanisms that associate actions with token claims (e.g., subject, issuer, IP address), it is difficult to audit or attribute malicious activity.

- **Information Disclosure** can occur if tokens are transmitted over insecure channels (e.g., HTTP), stored in browser local storage, or logged by mistake. Tokens often carry sensitive claims such as usernames, emails, or even roles.

- **Denial of Service (DoS)** can be triggered through brute force attacks or high-frequency token-based requests. If the backend performs expensive cryptographic operations for every request, it may be overwhelmed by a flood of invalid or expired tokens.

- **Elevation of Privilege** represents one of the most critical threats. If an attacker successfully modifies token claims (e.g., changing a role from `user` to `admin`) and the application does not validate these claims against a trusted source, they can gain unauthorized control.

In this assignment, the adoption of local JWT validation, pre-defined roles in Keycloak, and secure transmission mechanisms mitigates most of these risks. Nevertheless, the use of additional controls like token introspection, anomaly detection, and mTLS could further enhance security in production environments.

---
## Part 3: Mitigation Strategies and Best Practices

| Mitigation Strategy                    | Implementation or Recommendation                                                                 |
|----------------------------------------|---------------------------------------------------------------------------------------------------|
| **HTTPS everywhere**                   | Deploy a TLS reverse proxy (e.g., Nginx, Traefik) to encrypt all communications                   |
| **Short-lived access tokens**          | Use `access_token_lifespan` in Keycloak (e.g., 300s); limit window of token exploitation          |
| **Refresh token with expiration**      | Configure `refresh_token_max_reuse` and `refresh_token_lifespan` to reduce abuse surface         |
| **Token revocation endpoint**          | Enable and enforce use of revocation endpoint via backend workflows                              |
| **JWT signature validation**           | Use `python-jose` with RS256 and Keycloak’s public key                                            |
| **Prevent client-side storage**        | Avoid storing tokens in local/session storage; use HttpOnly cookies or secured headers           |
| **Token scope and role validation**    | Enforce RBAC with Keycloak roles mapped to application-level resource controls                   |
| **Logging and auditing**               | Log every request with token claims and origin IPs (avoid sensitive info)                        |
| **Token binding (advanced)**           | Consider DPoP or mTLS token binding for high-security scenarios                                  |

**Explanation:**

The mitigation strategies table provides concrete implementation options for the security threats identified in the STRIDE model. These countermeasures are essential in ensuring a robust and resilient IAM architecture, particularly in distributed or containerized environments.

- **HTTPS Everywhere**: Transmitting tokens or sensitive data over unsecured HTTP can lead to man-in-the-middle (MitM) attacks. Configuring a reverse proxy like Nginx with TLS certificates ensures encrypted communication channels between clients and services.

- **Short-lived Access Tokens**: Tokens with brief lifespans reduce the window of opportunity for attackers to reuse stolen tokens. Combined with automatic renewal mechanisms (e.g., refresh tokens), this ensures security without compromising usability.

- **Refresh Token Management**: Proper configuration of refresh token reuse policies and expiration limits the attack surface in the event of token theft or session hijacking. It also aligns with the principle of least privilege and session management hygiene.

- **Revocation Support**: A backend API or Keycloak endpoint for revocation should be called explicitly when users log out or when suspicious activity is detected. This is crucial to invalidate compromised tokens immediately.

- **JWT Validation**: Local validation of JWTs using strong asymmetric encryption (RS256) allows stateless authentication, improving both scalability and resilience. It is vital that only trusted sources provide the public key used for validation.

- **Secure Storage**: Storing tokens in browser storage exposes them to XSS attacks. Using HttpOnly, Secure cookies or ephemeral memory-based storage helps reduce exposure.

- **Role and Scope Validation**: Assigning fine-grained roles to users within Keycloak and mapping those roles to specific resource access controls ensures only authorized actions are permitted. This supports the implementation of RBAC (Role-Based Access Control).

- **Logging and Auditing**: Effective log management captures critical actions tied to identities and tokens. This supports incident response, accountability, and compliance with frameworks like NIST SP 800-53.

- **Token Binding**: Advanced implementations such as DPoP or mTLS link the token to a specific client or device, preventing interception and reuse from different contexts.

Together, these strategies help move the system closer to Zero Trust principles, ensuring that each component validates identity and authorization consistently, without making assumptions about the security of the underlying network or runtime environment.


---

## Part 4: Reflection on the Okta Case and Its Implications

The real-world breaches experienced by identity providers like **Okta** underscore the significance of secure IAM design and rigorous operational practices. In particular, the Okta incidents revealed gaps in session management, token lifecycle handling, and administrative interface exposure. These lessons are directly applicable to the Keycloak-Flask architecture implemented in this project.

**Key Lessons from the Okta Case:**

- **Inadequate session tracking** made it difficult to monitor user behavior in real time.
- **Delayed token revocation** enabled attackers to exploit active sessions even after discovery.
- **Exposed administrative interfaces** increased the risk of lateral movement and account takeovers.

**Application to Current Project:**

- In this setup, **local JWT validation** is used instead of token introspection, which increases performance but shifts responsibility to the application to enforce expiration and revocation manually.
- **Token expiration is enforced** via short-lived access tokens, reducing exposure windows.
- Although administrative access is currently unrestricted due to the use of `start-dev`, this environment can be hardened by:
  - Enabling Keycloak admin access only from internal or protected IP addresses.
  - Deploying Keycloak in production mode with external database and TLS support.
- **Auditing and logging**, while not yet fully implemented, are recognized as essential. Future improvements should include:
  - Audit trails for token issuance and usage.
  - Alerts for anomalies in login patterns or token reuse.

The Okta incident reminds us that securing IAM isn’t only about token design or endpoint protection—it requires complete visibility, real-time monitoring, and a strong incident response plan. Integrating centralized logging (e.g., ELK stack), reverse proxies with TLS enforcement, and conditional access rules can significantly enhance the resilience of this architecture.

---

## Part 5: Conclusion and Recommendations

This assignment demonstrates the design and deployment of a secure IAM architecture using Keycloak and Flask, grounded in real-world principles and threat modeling frameworks. Through the implementation of OAuth 2.0 and OpenID Connect, supported by containerization and automation tools like Docker and Make, this project highlights both the opportunities and responsibilities that come with decentralized authentication systems.

### Key Takeaways:

- The **STRIDE model** was successfully applied to identify threats related to authentication, authorization, and token management.
- A corresponding **set of mitigation strategies** was implemented, including short-lived tokens, secure JWT validation, and separation of concerns in client-server interactions.
- The **Okta breach case study** served as a practical benchmark to stress the importance of session tracking, auditing, and hardened administrative interfaces.

### Final Recommendations:

To strengthen the project’s transition from a secure prototype to a production-grade architecture, the following actions are advised:

1. **Enforce HTTPS with valid TLS certificates** using a reverse proxy or ingress controller.
2. **Integrate a centralized logging and monitoring stack** (e.g., ELK, Grafana + Loki) to capture token usage and detect anomalies.
3. **Enable Keycloak in production mode**, replacing the embedded H2 database with PostgreSQL or another enterprise-grade option.
4. **Implement token introspection or revocation workflows**, particularly for high-privilege sessions.
5. **Develop automated security tests** and incorporate tools like Trivy and Bandit into the CI/CD pipeline.
6. **Document incident response procedures**, including token revocation, log retrieval, and user notification protocols.

In conclusion, this architecture serves as a foundational reference for secure identity management in microservice environments. While the current setup offers robust protection mechanisms, security is an ongoing process—one that must evolve continuously through feedback, monitoring, and threat intelligence.

---
