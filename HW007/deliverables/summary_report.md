## 1. Introduction

In the modern software landscape, containerized microservices have become a fundamental building block for scalable and efficient cloud-native applications. However, with increased adoption comes an expanded attack surface, especially when security is not considered an integral part of the development and deployment pipeline (Turnbull, 2014). This report documents the process of identifying, analyzing, and remediating security flaws in a deliberately vulnerable Python Flask web application deployed via Docker and Docker Compose.

The primary objective of this exercise was to transform an insecure deployment into a hardened architecture, applying best practices in secure software development, container security, and system architecture. To achieve this, the project was approached using multiple layers of defense: static and dynamic scanning, secure coding practices, container configuration hardening, and alignment with well-established security frameworks such as STRIDE (Microsoft, 2005), MITRE ATT&CK (MITRE, 2023), and NIST SP 800-53 Rev. 5 (NIST, 2020).

By integrating threat modeling and infrastructure-level protections, this exercise demonstrates how to elevate a containerized microservice from a proof-of-concept to a security-aware deployment. It serves as a foundation for further enhancements in DevSecOps environments where automation, monitoring, and policy enforcement are necessary to maintain secure and compliant systems.

---

## 2. Initial Risk Analysis

Before any hardening was applied, the containerized application exhibited multiple critical vulnerabilities, both in its codebase and its infrastructure configuration. These vulnerabilities were discovered through static code analysis using `bandit`, container scanning with `docker scout`, and host-level auditing via `lynis`.

---

### 2.1 Static Code Vulnerabilities

The initial scan revealed the use of insecure Python constructs within the application code:

- **`eval()` Function**: The use of Python’s built-in `eval()` on user-controlled input represented a high-risk vulnerability classified under CWE-94: Code Injection. This allows an attacker to execute arbitrary Python code, potentially compromising the entire container.

    **Figure 1:** Example of insecure use of `eval()`  
    ![eval vulnerability](../images/Part01/010-1.png)

- **Shell Command Injection**: In the `/ping` endpoint, the use of `subprocess.run()` without proper input validation and with a partial executable path is susceptible to command injection (CWE-78).

    **Figure 2:** Execution of `ping`  
    ![ping execution](../images/Part01/009-1.png)

- **Hardcoded Secrets**: The application contained hardcoded credentials directly in the source code (`app.py`), violating best practices for secret management and exposing the system to credential leakage.

    **Figure 3:** hardcoded credential  
    ![ping execution](../images/Part01/016-1.png)

---

### 2.2 Docker Image and Configuration Risks

The original `Dockerfile` was based on a full `python:3.9` image and ran the application as the root user. This configuration increases the attack surface and violates the principle of least privilege (NIST, 2020).

**Figure 4:** Dockerfile unsecure  
![DcokerFile Unsecure](../images/Part01/017-1.png)`


The `docker-compose.yml` lacked any security or resource restrictions:
- No `mem_limit`, `pids_limit`, or `read_only` mode
- No `security_opt` settings
- Ports were exposed to the public (`0.0.0.0:15000`), allowing direct access from any external user

**Figure 5:** Exposed ports in the original docker-compose file  
![compose exposure](../images/Part01/018-1.png)

---

### 2.3 Summary of Risk Exposure

| Component        | Risk Description                              | CWE Reference |
|------------------|-----------------------------------------------|---------------|
| Flask App        | `eval()` used on untrusted input              | CWE-94        |
| Flask App        | Shell command injection via IP input          | CWE-78        |
| Flask App        | Hardcoded password in source                  | CWE-798       |
| Dockerfile       | Running as root, no healthcheck               | CWE-250       |
| Docker Compose   | No resource or privilege restrictions         | CWE-250       |

This risk profile confirms that without proper controls, even small microservice applications can expose significant attack vectors that violate the Secure Software Development Lifecycle (SSDLC) and Defense-in-Depth (DiD) principles (Viega & McGraw, 2001).

---

## 3. Remediation Steps

After identifying key vulnerabilities across the codebase and container configuration, several mitigation measures were applied. These steps align with secure software development practices, container security guidelines, and compliance recommendations outlined in NIST SP 800-53 Rev. 5 (NIST, 2020) and the OWASP Docker Top 10.

---

### 3.1 Application Code Fixes (`app.py`)

#### 🧠 Replacing `eval()` with `ast.literal_eval`
The use of `eval()` was replaced by `ast.literal_eval`, a safer alternative that restricts evaluation to Python literals (e.g., integers, lists, strings), preventing arbitrary code execution.

**Figure 6:** Secured expression evaluation

![ast.literal_eval](../images/Part02/000-2.png)

#### 🔐 Validating IP Input
Input to the `ping` endpoint was validated using the `ipaddress module`, ensuring that only syntactically correct IPs are accepted:

**Figure 7:** Input validation

![input validation](../images/Part02/000-3.png)

#### ❌ Removal of Hardcoded Secrets
`Static passwords` were removed from the code and instead loaded from environment variables:

**Figure 8:** Secured password manage

![secure password](../images/Part02/000-4.png)

---

### 3.2 Dockerfile Enhancements

The Dockerfile was updated to meet best practices for container image security (Turnbull, 2014):

 - Replaced `python:3.9-alpine` with `python:3.13-alpine` to minimize image size and reduce attack surface
 - Added a `non-root user` (appuser)
 - Included a `HEALTHCHECK` directive

**Figure 9:** Hardened Dockerfile

![Dockerfile hardened](../images/Part02/001-1.png)

---

### 3.3 docker-compose.yml Improvements

The `docker-compose.yml` file was modified to add container-level restrictions. Additionally, the web service is now bound only to localhost (127.0.0.1:15000), eliminating external exposure.

**Figure 10:** docker-compose secure configuration

![changes docker-compose](../images/Part02/002-1.png)

---

### 3.4 Docker Daemon Hardening (daemon.json)

A daemon.json file was created/updated to enforce security at the host level:

**Figure 10:** Hardened Docker daemon configuration

![daemon config](../images/Part02/011.png)

These settings prevent inter-container communication (icc: false), block privilege escalation, and ensure containers persist through daemon restarts.
Collectively, these changes remediate the major security risks identified in the initial analysis. They reflect principles of least privilege, input validation, secure defaults, and runtime isolation, as recommended in both academic literature (Viega & McGraw, 2001) and industry guidance (NIST, 2020; Turnbull, 2014).

## 4. Threat Modeling Approach

To better understand the nature of the risks and to align the remediation efforts with standardized practices, three widely recognized threat modeling frameworks were applied: STRIDE, MITRE ATT&CK, and NIST SP 800-53 Rev. 5. Each of these models offers a unique lens through which to view security gaps and corresponding mitigations.

---

### 4.1 STRIDE

STRIDE is a mnemonic developed by Microsoft that categorizes threats into six types: Spoofing, Tampering, Repudiation, Information Disclosure, Denial of Service, and Elevation of Privilege (Microsoft, 2005). Applying STRIDE to the web application revealed several core weaknesses:

| STRIDE Category     | Application Example                                      | Mitigation                           |
|---------------------|----------------------------------------------------------|--------------------------------------|
| Spoofing            | No authentication for any endpoint                      | Recommend OAuth2 / API key auth      |
| Tampering           | `eval()` on user input allows logic modification         | Replaced with `ast.literal_eval`     |
| Repudiation         | No logging of API requests                               | Suggest integration with logging     |
| Information Disclosure | Hardcoded credentials in source code                | Moved to `.env` with restricted access |
| Denial of Service   | Public access and no memory limits                       | Bound to localhost, added limits     |
| Elevation of Privilege | Container ran as root user                          | Now runs as `appuser` non-root       |

This analysis helped structure the hardening process around specific threat categories, improving both coverage and documentation.

---

### 4.2 MITRE ATT&CK for Containers

The MITRE ATT&CK framework provides a matrix of adversarial tactics and techniques based on real-world attack data. Several techniques relevant to container environments were identified:

| Technique ID   | Name                                     | Relevance to App                                              |
|----------------|------------------------------------------|---------------------------------------------------------------|
| T1609          | Container Administration Command         | Compose/Dockerfiles could be abused if misconfigured          |
| T1611          | Escape to Host                           | Container initially ran as root                               |
| T1552.007      | Unsecured Credentials: Env Variables     | Secrets were exposed in the source code                       |
| T1203          | Exploitation for Client Execution        | `eval()` allowed arbitrary code execution                     |

Real-world incidents like the **CVE-2019-5736** runc vulnerability (NVD, 2019) and the **Equifax breach** (GAO, 2018) validate the importance of hardening containers against these threats.

---

### 4.3 NIST SP 800-53 Control Mapping

The NIST framework offers prescriptive controls to secure systems at both the software and infrastructure levels (NIST, 2020). Specific controls were mapped to application vulnerabilities as follows:

| Vulnerability              | NIST Control ID         | Control Objective                        |
|----------------------------|-------------------------|------------------------------------------|
| Use of `eval()`            | SI-10, SA-11            | Input validation and secure development  |
| Root user in container     | AC-6, CM-6              | Least privilege and config enforcement   |
| No resource restrictions   | SC-6, SC-39             | Resource isolation and process control   |
| Hardcoded secrets          | IA-5, SC-28             | Authenticator management and protection  |
| Open network exposure      | SC-7, SC-32             | Boundary protection and system partitioning |

The application of these controls ensures alignment with federal security requirements and best practices for containerized environments.

---

This multifaceted threat modeling effort not only guided practical remediation efforts but also introduced a governance mindset essential for securing cloud-native and containerized architectures.

---

### 5. Security Architecture Overview

This section provides a visual and conceptual comparison between the original vulnerable deployment and the final hardened architecture. The transformation demonstrates the application of fundamental principles such as Defense in Depth (DiD), Least Privilege, and Secure Configuration by Default.

---

### 5.1 Before Hardening: Flat and Exposed

The original deployment relied on insecure defaults, both in the code and infrastructure layers:

- The Flask app ran as `root` inside a container based on `python:3.8`.
- Docker ports were exposed externally (`0.0.0.0:15000`), allowing unrestricted access from the public internet.
- There were no constraints on memory usage, process count, or file system access.
- No `HEALTHCHECK` mechanism existed to detect container failure.
- The application used dangerous code evaluation (`eval()`), and secrets were hardcoded into the source code.

**Figure 11:** Architecture Before Hardening vs After Hardening
![Before vs. After - Full Comparison](../deliverables/architecture_diagram.png)

The left side of the image shows how any user could directly interact with the application, bypassing network boundaries and runtime restrictions.

---

### 5.2 After Hardening: Isolated and Controlled

The redesigned architecture isolates components, minimizes privileges, and enforces container-level protections:

- The Flask app runs under a non-root user (`appuser`) in a `python:3.8-slim` image.
- A `HEALTHCHECK` directive was added to monitor app responsiveness.
- Runtime limits such as `mem_limit`, `pids_limit`, and `read_only` file systems are enforced via `docker-compose.yml`.
- The application is now bound to `127.0.0.1`, restricting access to localhost only.
- The database container is isolated on an internal Docker network with no public port exposure.
- Sensitive data such as credentials are now managed securely using `.env` files and environment variables.

The Docker daemon itself was hardened with `no-new-privileges`, `live-restore`, and `icc=false`, further reinforcing the host container boundary (Turnbull, 2014).

---

### 5.3 Architectural Principles Applied

| Principle              | Application Example                                |
|------------------------|----------------------------------------------------|
| Defense in Depth (DiD) | Multiple layers: code, container, network, daemon |
| Least Privilege        | Non-root user, resource limits                     |
| Segmentation           | Internal Docker network (`backend`)               |
| Fail-Safe Defaults     | Restricted host binding, no external exposure      |
| Monitoring             | `HEALTHCHECK` and daemon flags                    |

These design decisions are aligned with recommendations from secure DevOps, CIS Benchmarks, and container security research (Viega & McGraw, 2001; NIST, 2020).

---

By transitioning from an open and monolithic design to a segmented and policy-enforced architecture, the system now meets fundamental security requirements and is better prepared for production deployment.


## 6. Outcomes and Lessons Learned

---

### 6.1 Key Outcomes

The transformation of this containerized microservice from an intentionally insecure application into a hardened, secure deployment yielded several significant outcomes:

- ✅ **Vulnerability Mitigation**: Critical flaws such as code injection (`eval()`), command injection, hardcoded credentials, and unrestricted root access were all eliminated.
- ✅ **Defense Layers Introduced**:
  - Input validation using `ipaddress` and `ast.literal_eval`
  - Secure secret handling via environment variables and `.env` files
  - Resource isolation and privilege restriction at the container level
  - Health monitoring and fault resilience using `HEALTHCHECK`
  - Daemon-level enforcement of container boundaries (e.g., `no-new-privileges`)
- ✅ **Secure Defaults Established**: Services are now inaccessible from the public internet unless explicitly allowed, aligning with fail-safe and least-privilege defaults (Viega & McGraw, 2001).

---

### 6.2 Lessons Learned

1. **Small Vulnerabilities in Code Can Lead to Major Risks in Production**  
   Simple misuse of functions like `eval()` can escalate into full remote code execution. This highlights the importance of secure development practices and static code analysis during the software development lifecycle (McGraw, 2006).

2. **Containers Are Not Secure by Default**  
   The Docker ecosystem offers flexibility, but not isolation or constraint unless explicitly configured. Hardened containers require user-level, resource, and filesystem restrictions aligned with Docker and CIS best practices (NIST, 2020; Turnbull, 2014).

3. **Threat Modeling Informs Actionable Security Controls**  
   Using frameworks like STRIDE and MITRE ATT&CK enabled a structured and evidence-based identification of vulnerabilities. Mapping these to NIST controls strengthened governance and auditability.

4. **Documentation and Visual Architecture Aid Communication**  
   The inclusion of before-and-after diagrams helped articulate not only what changed, but why those changes matter. This reinforces the importance of visual thinking in secure architecture design (Shostack, 2014).

---

### 6.3 Recommendations for Real-World Implementation

- Integrate **security scans and linting** tools into CI/CD pipelines (e.g., Bandit, Trivy).
- Use **Infrastructure as Code** (IaC) frameworks like Terraform or Ansible to automate security baselines.
- Centralize **logs and metrics** for observability (e.g., ELK stack, Prometheus/Grafana).
- Regularly revisit **threat modeling** as new features and components are added.
- Promote a **security-aware development culture** through training, reviews, and collaboration between DevOps and security teams.

---

### Final Reflection

This exercise demonstrated that containerized applications, while modular and flexible, require deliberate attention to security at all layers. By applying layered defenses and referencing industry frameworks, developers can build systems that are resilient not just to academic critique, but to real-world adversaries as well.

---

## 7. References

- GAO. (2018). *Data Protection: Actions Taken by Equifax and Federal Agencies in Response to the 2017 Breach*. U.S. Government Accountability Office. https://www.gao.gov/products/gao-18-559

- McGraw, G. (2006). *Software Security: Building Security In*. Addison-Wesley.

- Microsoft. (2005). *The STRIDE Threat Model*. Microsoft Developer Network.

- MITRE. (2023). *MITRE ATT&CK for Containers*. https://attack.mitre.org/matrices/enterprise/container/

- National Institute of Standards and Technology. (2020). *Security and Privacy Controls for Information Systems and Organizations (NIST SP 800-53 Rev. 5)*. U.S. Department of Commerce. https://doi.org/10.6028/NIST.SP.800-53r5

- NVD. (2019). *CVE-2019-5736: runc container breakout vulnerability*. National Vulnerability Database. https://nvd.nist.gov/vuln/detail/CVE-2019-5736

- Shostack, A. (2014). *Threat Modeling: Designing for Security*. Wiley.

- Turnbull, J. (2014). *The Docker Book: Containerization is the New Virtualization*. James Turnbull Publishing.

- Viega, J., & McGraw, G. (2001). *Building Secure Software: How to Avoid Security Problems the Right Way*. Addison-Wesley.

