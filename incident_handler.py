import asyncio
import json
from datetime import datetime
from supervisor import run_subagents_parallel

class IncidentReport:
    def __init__(self, incident_id: str, description: str):
        self.incident_id = incident_id
        self.description = description
        self.timestamp = datetime.now().isoformat()
        self.findings = {}
    
    def add_findings(self, findings: dict):
        self.findings = findings
    
    def generate_slack_message(self) -> str:
        return f"""
🚨 **DevOps Incident Report** 🚨
ID: {self.incident_id}
Time: {self.timestamp}

**Summary:**
{self.description}

**Code Analysis:**
{self.findings.get('code_analysis', 'Pending...')}

**Log Analysis:**
{self.findings.get('log_analysis', 'Pending...')}

**Security Findings:**
{self.findings.get('security_scan', 'Pending...')}

**Remediation:**
{self.findings.get('remediation', 'Pending...')}
"""
    
    def generate_jira_ticket(self) -> dict:
        return {
            "summary": f"Incident {self.incident_id}: {self.description[:50]}",
            "description": json.dumps(self.findings, indent=2),
            "priority": "High",
            "labels": ["incident", "devops", "auto-generated"]
        }
    
    def to_dict(self) -> dict:
        return {
            "incident_id": self.incident_id,
            "timestamp": self.timestamp,
            "description": self.description,
            "findings": self.findings
        }

async def handle_incident(incident_description: str) -> IncidentReport:
    """Main incident handling orchestration"""
    
    incident_id = f"INC-{datetime.now().strftime('%Y%m%d%H%M%S')}"
    report = IncidentReport(incident_id, incident_description)
    
    print(f"\n{'='*60}")
    print(f"🔍 Starting incident investigation: {incident_id}")
    print(f"Description: {incident_description}")
    print(f"{'='*60}\n")
    
    # Run all subagents in parallel
    findings = await run_subagents_parallel(incident_description)
    report.add_findings(findings)
    
    # Generate outputs
    slack_msg = report.generate_slack_message()
    jira_ticket = report.generate_jira_ticket()
    
    print("\n" + "="*60)
    print("✅ Incident investigation complete!")
    print("="*60)
    
    print("\n📊 Slack Message:")
    print("-" * 60)
    print(slack_msg)
    
    print("\n🎫 Jira Ticket:")
    print("-" * 60)
    print(json.dumps(jira_ticket, indent=2))
    
    print("\n📋 Full Report:")
    print("-" * 60)
    print(json.dumps(report.to_dict(), indent=2))
    
    return report

# ============ DEMO ============
if __name__ == "__main__":
    incident = "Deployment failed at 2024-01-15 02:30 UTC. Build error: Cannot find module 'lodash'. Recent commit updated dependencies."
    
    report = asyncio.run(handle_incident(incident))
