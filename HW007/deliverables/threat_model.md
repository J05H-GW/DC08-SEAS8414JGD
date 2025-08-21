
# Threat Model for Containerized Microservices Application

## 1. System Overview

The system under analysis is a containerized microservice built using Python 3 and the Flask web framework. It is deployed in a secure and isolated environment using Docker containers orchestrated with Docker Compose. The application is designed to simulate a vulnerable Flask-based web service for cybersecurity training purposes.

### Components Required for Deployment

To deploy and run this system securely, the following components and configurations are used:

- **Python 3.8**: Programming language and runtime environment for the Flask web application.
- **Flask**: A lightweight Python web framework used to define HTTP endpoints and handle web requests.
- **Docker**: Containerization platform used to encapsulate the application along with its dependencies.
- **Docker Compose**: Orchestration tool for defining and running multi-container Docker applications.
- **`.env` file**: Externalized configuration to manage sensitive values such as database credentials or secrets.
- **Security tools**: Includes Trivy for container vulnerability scanning and Lynis for host-level auditing.

### Application Architecture

The application architecture is based on two main services defined via `docker-compose.yml`:

1. **`web` service** – the Flask web application
2. **`db` service** – a PostgreSQL database container

These services are executed together using Docker Compose for simplicity and reproducibility.

#### Initial (Unsecured) State

In its original form, the application exhibited several critical security weaknesses, including:

- **Web service:**
  - The Flask app ran with default settings, exposed to all interfaces (`0.0.0.0`), allowing unrestricted network access.
  - Used `eval()` to process arbitrary expressions via the `/calculate` endpoint, allowing remote code execution.
  - Used `subprocess.check_output` with `shell=True` on the `/ping` endpoint, vulnerable to command injection.
  - Contained a hardcoded password in plaintext within the source code.
  - Ran as the `root` user inside the container.
  - Used the full `python:3.9` image, which increased the attack surface.
  - Lacked resource constraints or runtime protections.

- **Database service:**
  - Credentials were defined directly inside `docker-compose.yml`, in plaintext.
  - No port restriction or isolation was applied.

#### Hardened State

In its current secured version, the architecture has been redesigned to incorporate key security best practices:

- **Web service:**
  - The app is now bound to `127.0.0.1`, accessible only locally.
  - The dangerous `eval()` has been replaced with `ast.literal_eval`, safely handling literal expressions.
  - The `ping` endpoint now validates IP addresses using the `ipaddress` module and avoids shell execution (use of ping3 python library to improve security).
  - The hardcoded password has been removed; the application reads it from an environment variable via `.env`.
  - The container runs as a non-root user (`appuser`) defined in the Dockerfile.
  - Resource limits (`mem_limit`, `pids_limit`) and `read_only` file systems are enforced.
  - A `HEALTHCHECK` has been implemented to monitor container availability.
  - The base image was changed to `python:3.13-alpine`, significantly reducing attack surface.

- **Database service:**
  - Environment variables are loaded securely from a `.env` file.
  - The container is isolated within a private Docker network (`backend`).
  - No ports are exposed externally.

This progression from a deliberately vulnerable system to a security-aware deployment illustrates key principles in application hardening, threat mitigation, and secure DevOps.

---

## 2. STRIDE Threat Modeling

The STRIDE threat modeling framework, developed by Microsoft, is used to systematically identify and categorize potential threats in a system. STRIDE is an acronym representing six key categories of security threats:

- **S**poofing: Pretending to be someone or something else.
- **T**ampering: Unauthorized modification of data or code.
- **R**epudiation: Lack of proper logging or audit trails to trace actions.
- **I**nformation Disclosure: Exposing sensitive data to unauthorized entities.
- **D**enial of Service (DoS): Interrupting or degrading system availability.
- **E**levation of Privilege: Gaining higher access rights than intended.

By applying the STRIDE model to the microservice architecture of this application, we can identify security risks specific to each component (e.g., web API, container runtime, host network).

The following table summarizes how each threat category maps to elements of the application:

| Component      | Threat      | Description                                                                 | Mitigation Strategy                                     |
|----------------|-------------|-----------------------------------------------------------------------------|----------------------------------------------------------|
| Web API        | Spoofing    | Lack of authentication on `/calculate` or `/ping`                           | Introduce authentication and rate-limiting               |
| Web API        | Tampering   | Unsanitized input could attempt to manipulate expression evaluation         | Use `ast.literal_eval` with exception handling           |
| Web API        | Repudiation | No access logs or user tracking                                             | Enable logging for all endpoint accesses                 |
| Container      | Information Disclosure | Sensitive data via environment variables or error messages         | Use `.env` and sanitize error responses                  |
| Host Binding   | Denial of Service | Public access to ports may be abused                                 | Restricted to `127.0.0.1` binding                        |
| Container OS   | Elevation of Privilege | Root user in container can lead to host-level attack                 | Use of non-root user (`appuser`) in Dockerfile           |

### Narrative Assessment

The most notable STRIDE risks are **Spoofing**, **Tampering**, and **Elevation of Privilege**. Initially, the system allowed users to access `/ping` and `/calculate` without any authentication or input restrictions, making it vulnerable to remote code execution and command injection. This represents a combination of spoofing (no identity check) and tampering (ability to influence internal logic).

Moreover, the use of a root user inside the Docker container without resource limits introduced a potential privilege escalation vector—where a compromised container could affect the host. Through the adoption of a non-root user, use of `ast.literal_eval`, IP validation, and limiting exposed ports, these threats have been significantly mitigated.

While the application is now more resilient, implementing structured logging and rate-limiting mechanisms would further improve resistance to repudiation and denial-of-service scenarios.

---

## 3. MITRE ATT&CK for Containers

The MITRE ATT&CK framework is a globally recognized knowledge base of adversary tactics and techniques based on real-world observations. The **ATT&CK for Containers** matrix focuses specifically on tactics used to exploit containerized environments like Docker and Kubernetes. By referencing known techniques and mapping them to our architecture, we gain a clearer understanding of how adversaries might attempt to compromise or misuse the system.

The following table outlines relevant techniques and their application to this project:

| Technique ID   | Technique Name                             | Application Context                                                  |
|----------------|---------------------------------------------|-----------------------------------------------------------------------|
| T1609          | Container Administration Command            | Dockerfile and Compose scripts control build/runtime behavior.       |
| T1611          | Escape to Host                              | Originally ran as root; now mitigated with non-root user and flags.  |
| T1612          | Modify Cloud Compute Infrastructure         | Relevant for scaling to orchestration platforms.                     |
| T1552.007      | Unsecured Credentials: Environment Variables| Application loads credentials from `.env`, avoiding hardcoded values.|
| T1203          | Exploitation for Client Execution           | Legacy use of `eval()` and shell commands allowed arbitrary execution.|

---

### Technique Breakdown with Real-World Examples

#### **T1609 – Container Administration Command**  
This technique involves the use of Docker control commands to manipulate container behavior. In this application, administrative instructions are defined in the `Dockerfile` and `docker-compose.yml`. While this is standard for deployment, misconfigurations or overly permissive scripts could be exploited.

**Real-world example:**  
In 2019, attackers exploited misconfigured Docker APIs exposed to the internet to spin up unauthorized containers for cryptomining.

**Reference:**  
Trend Micro. (2019). Exposed Docker APIs Being Abused in Cryptojacking Attacks. https://www.trendmicro.com/vinfo/us/security/news/virtualization-and-cloud/exposed-docker-api-cryptojacking

---

#### **T1611 – Escape to Host**  
A high-severity threat occurs when a process inside a container escapes to the host OS. This application originally ran as `root` inside the container, heightening the risk of such an escape. This has been mitigated using a non-root user and `security_opt`.

**Real-world example:**  
In 2019, CVE-2019-5736 affected runc (used by Docker), allowing attackers to overwrite the host’s runc binary and gain host-level control.

**Reference:**  
CVE-2019-5736. (2019). runc container breakout vulnerability. https://nvd.nist.gov/vuln/detail/CVE-2019-5736

---

#### **T1612 – Modify Cloud Compute Infrastructure**  
Although not directly applicable in this simple setup, it becomes critical in production with tools like Kubernetes or ECS. Attackers may manipulate infrastructure resources like IAM roles or deployment configurations.

**Real-world example:**  
In the 2020 Capital One breach, attackers exploited misconfigured IAM roles on AWS Lambda functions to pivot into data buckets.

**Reference:**  
U.S. DOJ. (2020). Paige Thompson indictment (Capital One). https://www.justice.gov/opa/pr/seattle-tech-worker-arrested-accessing-capital-one-customer-information

---

#### **T1552.007 – Unsecured Credentials: Environment Variables**  
Environment variables are often used to pass secrets in containers. Insecure storage or exposure of these files (e.g., via version control) is a major attack vector.

**Real-world example:**  
In 2017, Uber accidentally exposed AWS credentials in a public GitHub repository, enabling unauthorized access to cloud storage.

**Reference:**  
The Verge. (2017). Uber paid hackers to delete stolen data on 57 million people. https://www.theverge.com/2017/11/21/16686000/uber-hack-stolen-user-data-paid-hackers

---

#### **T1203 – Exploitation for Client Execution**  
This occurs when user input is executed as code. The original app used `eval()` and `shell=True`, which allowed unvalidated user input to trigger system-level commands.

**Real-world example:**  
The 2017 Equifax breach stemmed from an Apache Struts vulnerability that allowed remote code execution (RCE) via user-submitted expressions.

**Reference:**  
GAO. (2018). *Data Protection: Actions Taken by Equifax and Federal Agencies in Response to the 2017 Breach*. https://www.gao.gov/products/gao-18-559

---

By mapping our system to MITRE ATT&CK techniques and referencing real-world breaches, we can better understand the risks and reinforce the importance of container hardening and secure coding practices.



---

## 4. Vulnerability to Control Mapping (NIST 800-53)

The National Institute of Standards and Technology (NIST) Special Publication 800-53, Revision 5, provides a comprehensive catalog of security and privacy controls that organizations can implement to protect information systems. This framework is particularly useful in aligning cybersecurity initiatives with best practices across government, industry, and regulated sectors.

The table below maps observed vulnerabilities in the original and hardened versions of the application to applicable NIST 800-53 control families. Each mapping is followed by a narrative explanation on how the identified control mitigates the specific threat or systemic weakness.

| Vulnerability                         | Control ID    | Description                                   |
|--------------------------------------|---------------|-----------------------------------------------|
| Use of `eval()`                      | SI-10, SA-11  | Input validation and software design practices |
| Hardcoded or exposed secrets         | IA-5, SC-28   | Password control and data confidentiality     |
| Lack of container resource isolation | SC-39, SC-6   | Memory, CPU, and PID limits                   |
| Root user in container               | AC-6, CM-6    | Least privilege and configuration management  |
| No network isolation                 | SC-7, SC-32   | Boundary protection and port restriction      |

---

### Control-Based Mitigation Narratives

#### 🔐 Use of `eval()` → **SI-10 (Input Validation), SA-11 (Developer Testing and Evaluation)**

The `eval()` function executes arbitrary code and was initially used in the `/calculate` endpoint. This created a severe risk of **remote code execution** (RCE). NIST's **SI-10** requires strict validation and sanitization of all inputs before processing, which directly applies here. Furthermore, **SA-11** mandates the use of secure coding practices and validation during development phases. By replacing `eval()` with `ast.literal_eval()` and wrapping it in exception handling, this control is properly enforced.

#### 🧾 Hardcoded or Exposed Secrets → **IA-5 (Authenticator Management), SC-28 (Protection of Information at Rest)**

In the initial code, a hardcoded password (`PASSWORD = "supersecret"`) was embedded in the source. This violates **IA-5**, which emphasizes lifecycle management of authenticators, including avoidance of hardcoding. Additionally, secrets stored in source files may inadvertently be exposed in backups or logs, violating **SC-28**, which ensures sensitive data is protected even when stored or handled indirectly. The introduction of a `.env` file and environment variable retrieval remediates these risks.

#### ⚙️ Lack of Container Resource Isolation → **SC-39 (Process Isolation), SC-6 (Resource Allocation)**

The original container configuration allowed unrestricted memory and process usage, which could lead to **denial-of-service (DoS)** conditions. **SC-6** mandates that resource allocation be governed to ensure system availability. **SC-39** goes further by requiring separation of execution contexts (such as namespaces or cgroups in Docker). The updated `docker-compose.yml` includes `mem_limit`, `pids_limit`, and `read_only`, which align with these principles and help contain the blast radius of a compromised service.

#### 👤 Root User in Container → **AC-6 (Least Privilege), CM-6 (Configuration Settings)**

Running processes as `root` inside a container contradicts the **principle of least privilege** (AC-6), as any container escape results in full host compromise. By creating and switching to a non-root user (`appuser`) within the `Dockerfile`, and adding `security_opt: no-new-privileges:true`, this risk is reduced. Additionally, **CM-6** requires that security-relevant configuration settings (e.g., user contexts) be managed, documented, and enforced.

#### 🌐 No Network Isolation → **SC-7 (Boundary Protection), SC-32 (Information System Partitioning)**

The application was originally exposed to all interfaces via `0.0.0.0`, making it accessible externally and susceptible to scanning, probing, or brute-force attacks. **SC-7** encourages organizations to implement logical boundaries between trust zones. Binding the service to `127.0.0.1` and controlling network-level exposure via Docker Compose supports **SC-32**, which ensures partitioning based on criticality and trust level.

---

### Summary

By mapping key application vulnerabilities to specific NIST 800-53 controls, this project ensures its hardening actions are not only technically effective but also aligned with mature security governance frameworks. These mappings serve as a blueprint for auditing, continuous improvement, and risk reduction in containerized deployments.

---

## 5. Security Posture Summary

The current security posture of the application reflects a deliberate shift from an intentionally vulnerable design toward one aligned with industry standards and security best practices. The transformation addresses both **application-layer risks** and **container-level attack surfaces**, with measurable improvements in code safety, deployment hygiene, and runtime hardening.

### ✅ Improvements Implemented

- **Application Hardening**:
  - The dangerous use of `eval()` for expression evaluation has been removed and replaced with `ast.literal_eval`, ensuring only safe, literal data types are parsed.
  - IP addresses passed to the `/ping` endpoint are now validated using Python’s `ipaddress` module, preventing command injection.
  - All user input is validated for format, type, and length, reducing attack vectors such as parameter pollution and injection.

- **Secrets and Configuration Management**:
  - Static credentials have been eliminated from the codebase.
  - All secrets and sensitive values are now handled via environment variables loaded through an external `.env` file, following principles of separation of configuration and code.

- **Container Hardening**:
  - The application is now built using a newest version base image (`python:3.13-alpine`) to reduce the number of system-level packages that could be exploited. Actually we could try to test a minimal base image too.
  - Containers run as a non-root user (`appuser`), enforcing the principle of least privilege.
  - Security options such as `read_only`, `no-new-privileges:true`, memory (`mem_limit`) and process (`pids_limit`) limits are enforced.
  - A `HEALTHCHECK` directive ensures real-time monitoring of the app’s responsiveness.

- **Reduced Exposure**:
  - The service is bound to `127.0.0.1`, making it accessible only locally and protecting it from external probing or exploitation.
  - No external database port is exposed; communication between services happens over an internal Docker network.

### 🔄 Areas for Further Enhancement

Despite significant improvements, some controls remain recommended for a production-grade deployment:

- **Authentication and Authorization**:
  - The current application does not enforce user authentication for any endpoints. Integration with token-based systems such as OAuth2 or API keys is advisable.
  - Role-based access control (RBAC) is not yet defined, which may be necessary for multi-user environments.

- **Logging and Monitoring**:
  - Logging is minimal and lacks a centralized mechanism.
  - Integration with monitoring tools like Prometheus or Grafana, as well as logging stacks (e.g., ELK/EFK), would enhance visibility.

- **Continuous Integration and Testing**:
  - Security-focused test cases (e.g., fuzzing, boundary checks, vulnerability scanning) should be added to the CI/CD pipeline.
  - Tools like Trivy and Bandit are used manually but should be automated.

### 📌 Overall Assessment

The application now reflects a hardened, reduced-risk footprint suitable for educational and development purposes. Its architecture provides a solid foundation for extension into secure production environments when combined with authentication, monitoring, and DevSecOps integrations.


---

## 6. References

- CVE-2019-5736. (2019). *runc container breakout vulnerability*. https://nvd.nist.gov/vuln/detail/CVE-2019-5736  
- GAO. (2018). *Data Protection: Actions Taken by Equifax and Federal Agencies in Response to the 2017 Breach*. https://www.gao.gov/products/gao-18-559  
- Microsoft. (2005). *The STRIDE Threat Model*. Microsoft Developer Network.  
- MITRE. (2023). *MITRE ATT&CK for Containers*. https://attack.mitre.org/matrices/enterprise/container/  
- National Institute of Standards and Technology. (2020). *Security and Privacy Controls for Information Systems and Organizations (NIST SP 800-53 Rev. 5)*. https://doi.org/10.6028/NIST.SP.800-53r5  
- The Verge. (2017). *Uber Paid Hackers to Delete Stolen Data on 57 Million People*. https://www.theverge.com/2017/11/21/16686000/uber-hack-stolen-user-data-paid-hackers  
- Trend Micro. (2019). *Exposed Docker APIs Being Abused in Cryptojacking Attacks*. https://www.trendmicro.com/vinfo/us/security/news/virtualization-and-cloud/exposed-docker-api-cryptojacking  
- Turnbull, J. (2014). *The Docker Book: Containerization is the New Virtualization*. James Turnbull Publishing.  
- U.S. Department of Justice. (2020). *Seattle Tech Worker Indicted in Capital One Breach*. https://www.justice.gov/opa/pr/seattle-tech-worker-arrested-accessing-capital-one-customer-information  
- Viega, J., & McGraw, G. (2001). *Building Secure Software: How to Avoid Security Problems the Right Way*. Addison-Wesley.      
