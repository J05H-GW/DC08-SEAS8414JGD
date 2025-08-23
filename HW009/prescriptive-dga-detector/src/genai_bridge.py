from __future__ import annotations
import os
from typing import Dict, Any
from dotenv import load_dotenv
try:
    import google.generativeai as genai
except Exception:
    genai=None
MODEL_NAME=os.getenv("GENAI_MODEL","gemini-1.5-flash")
def _fmt(items):
    lines=[]; 
    for name, value, hint in items:
        lines.append(f"- {name}: {value:.5f}" + (f" — {hint}" if hint else ""))
    return "\n".join(lines)
def _prompt(summary:Dict[str,Any])->str:
    cls=summary.get("classification","unknown"); score=summary.get("score",0.0)
    risk=_fmt(summary.get("risk_drivers",[])) or "- none -"
    benign=_fmt(summary.get("benign_signals",[])) or "- none -"
    domain=summary.get("domain","[unknown]")
    return f"""You are a senior SOC analyst. Based on the model's decision and SHAP-like contributions, write a prescriptive, step-by-step incident response playbook for: {domain}.
Classification: {cls} (score={score:.4f})
Top drivers toward DGA:
{risk}
Signals toward legitimate:
{benign}
Write Markdown sections: Immediate Triage; Containment; Threat Hunting; Eradication & Hardening; Detections to Implement; Communications & Ticketing; Evidence to Preserve. Keep concrete queries (Splunk SPL/KQL), commands, IOCs placeholders.
"""
def generate_playbook(summary:Dict[str,Any])->str:
    load_dotenv(); api_key=os.getenv("GOOGLE_API_KEY"); prompt=_prompt(summary)
    if not api_key or genai is None:
        return f"""# Prescriptive Playbook (Offline)
**Classification:** {summary.get("classification")} (score={summary.get("score"):.4f})  
**Domain:** {summary.get("domain")}
## Immediate Triage
- Resolve domain and query DNS logs (24h).
## Containment
- Blocklist/sinkhole domain and resolved IPs; isolate affected hosts.
## Threat Hunting
```
index=dns (query="{summary.get("domain")}") | stats count by src_ip, query, answer
```
## Eradication & Hardening
- Remove persistence, restrict egress, enforce approved DNS resolvers.
## Detections
- Alert on high entropy + high digit_ratio in newly observed domains.
## Comms
- Severity: Medium/High depending on host count; notify SOC lead.
## Evidence
- DNS/firewall logs, endpoint DNS cache, PCAPs.
"""
    try:
        genai.configure(api_key=api_key)  # type: ignore
        model=genai.GenerativeModel(MODEL_NAME)  # type: ignore
        resp=model.generate_content(prompt)  # type: ignore
        return getattr(resp,"text",None) or "(No content returned.)"
    except Exception as e:
        return f"Playbook generation failed: {e}\n\nPrompt was:\n{prompt}"
