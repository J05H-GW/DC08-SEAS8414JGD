# MITRE ATT&CK Mapping for Log4Shell Exploitation (Assignment 9)

This document provides a comprehensive mapping of the tactics and techniques involved in the exploitation of the Log4Shell vulnerability (CVE-2021-44228), using the MITRE ATT&CK framework. The purpose of this mapping is to understand how adversaries exploit vulnerable applications using JNDI injection and what defensive measures can be taken to detect, mitigate, and respond effectively.

---

## 💥 Initial Access (TA0001)

### Technique: Exploit Public-Facing Application ([T1190](https://attack.mitre.org/techniques/T1190/))
- **Description:** The attacker targets a web application with a crafted payload in an HTTP header (`X-Api-Version`) that exploits a vulnerable logging library (Log4j).
- **Context in Assignment:** Using `curl`, the attacker sends `${jndi:ldap://...}` as input, exploiting the remote logging functionality.

---

## 🎯 Execution (TA0002)

### Technique: Command and Scripting Interpreter – Java ([T1059.005](https://attack.mitre.org/techniques/T1059/005/))
- **Description:** Execution of attacker-supplied code when Log4j processes the JNDI payload and contacts the fake LDAP server, which responds with malicious Java bytecode.
- **Context in Assignment:** The Spring Boot application loads a malicious class if the vulnerability is not patched.

---

## 🔄 Persistence (TA0003)

> Although not explicitly implemented in this simulation, an attacker could use this vulnerability to deploy backdoors or modify system configurations to maintain access.

### Potential Technique: Create or Modify System Process ([T1543](https://attack.mitre.org/techniques/T1543/))

---

## 📡 Command and Control (TA0011)

### Technique: Application Layer Protocol – LDAP ([T1071.003](https://attack.mitre.org/techniques/T1071/003/))
- **Description:** The attacker abuses the LDAP protocol to deliver a malicious payload back to the vulnerable system.
- **Context in Assignment:** The fake_ldap.py server simulates this communication.

### Technique: Ingress Tool Transfer ([T1105](https://attack.mitre.org/techniques/T1105/))
- **Description:** The attacker uses LDAP to transfer malicious Java class files.
- **Context in Assignment:** The Java app performs a JNDI lookup and downloads remote code.

---

## 🕵️ Defense Evasion (TA0005)

### Technique: Obfuscated Files or Information ([T1027](https://attack.mitre.org/techniques/T1027/))
- **Description:** The attacker can obfuscate the payload (e.g., use DNS or Base64-encoded JNDI payloads) to evade detection.
- **Context in Assignment:** Not implemented, but noted as a variant in real-world attacks.

---

## 🧪 Detection and Mitigation Recommendations

### Detection:
- Monitor for unusual outbound LDAP/RMI traffic
- Look for JNDI patterns like `${jndi:` in logs
- Alert on use of old Log4j libraries (e.g., 2.14.1)

### Mitigation:
- Upgrade Log4j to 2.17.0 or later
- Disable JNDI lookups explicitly
- Sanitize all user inputs before logging
- Use runtime policies to block dynamic class loading

---

## 📎 References

- MITRE ATT&CK®. (2024). [MITRE ATT&CK Framework](https://attack.mitre.org/)
- Apache Foundation. (2021). [Log4j Security Vulnerability CVE-2021-44228](https://logging.apache.org/log4j/2.x/security.html)
- National Vulnerability Database (NVD). (2021). [CVE-2021-44228](https://nvd.nist.gov/vuln/detail/CVE-2021-44228)
- CERT/CC. (2021). [Log4Shell Guidance and Mitigation](https://kb.cert.org/vuls/id/930724)
