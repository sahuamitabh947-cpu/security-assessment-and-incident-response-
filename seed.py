from datetime import timedelta

from models import (
    Assessment,
    Asset,
    Finding,
    Incident,
    IncidentEvent,
    Playbook,
    db,
    utcnow,
)


def seed_database():
    if Asset.query.first():
        return

    assets = [
        Asset(
            name="Web Server - prod-01",
            asset_type="server",
            ip_address="10.0.1.10",
            owner="Platform Team",
            criticality="critical",
        ),
        Asset(
            name="Database Cluster",
            asset_type="database",
            ip_address="10.0.2.20",
            owner="Data Team",
            criticality="critical",
        ),
        Asset(
            name="Employee Workstations",
            asset_type="endpoint",
            ip_address="10.0.3.0/24",
            owner="IT Support",
            criticality="medium",
        ),
        Asset(
            name="API Gateway",
            asset_type="application",
            ip_address="10.0.1.50",
            owner="DevOps",
            criticality="high",
        ),
    ]
    db.session.add_all(assets)
    db.session.flush()

    playbooks = [
        Playbook(
            name="Malware Outbreak Response",
            category="malware",
            description="Standard procedure for containing and eradicating malware infections.",
            steps=(
                "1. Isolate affected endpoints from the network\n"
                "2. Capture memory dump and disk image for forensics\n"
                "3. Identify patient zero and infection vector\n"
                "4. Scan all connected systems for indicators of compromise\n"
                "5. Remove malware and restore from clean backups\n"
                "6. Reset credentials for compromised accounts\n"
                "7. Document lessons learned and update detection rules"
            ),
        ),
        Playbook(
            name="Data Breach Response",
            category="data_breach",
            description="Response plan for unauthorized access to sensitive data.",
            steps=(
                "1. Activate incident response team\n"
                "2. Preserve evidence and enable enhanced logging\n"
                "3. Determine scope of data accessed or exfiltrated\n"
                "4. Contain the breach and block attacker access\n"
                "5. Notify legal, compliance, and affected parties\n"
                "6. Conduct root cause analysis\n"
                "7. Implement remediation and monitoring improvements"
            ),
        ),
        Playbook(
            name="Phishing Attack Response",
            category="phishing",
            description="Steps to handle phishing campaigns targeting employees.",
            steps=(
                "1. Identify and quarantine phishing emails\n"
                "2. Block malicious URLs and sender domains\n"
                "3. Identify users who clicked or submitted credentials\n"
                "4. Force password resets for affected accounts\n"
                "5. Scan endpoints for post-click malware\n"
                "6. Send organization-wide awareness alert\n"
                "7. Update email filtering rules"
            ),
        ),
        Playbook(
            name="DDoS Mitigation",
            category="ddos",
            description="Mitigation steps for distributed denial-of-service attacks.",
            steps=(
                "1. Confirm attack via traffic analytics\n"
                "2. Enable upstream DDoS protection / scrubbing\n"
                "3. Rate-limit and geo-block suspicious sources\n"
                "4. Scale infrastructure if needed\n"
                "5. Monitor service availability\n"
                "6. Coordinate with ISP or CDN provider\n"
                "7. Post-incident review and capacity planning"
            ),
        ),
    ]
    db.session.add_all(playbooks)
    db.session.flush()

    assessments = [
        Assessment(
            title="Q3 Vulnerability Scan - Web Server",
            assessment_type="vulnerability_scan",
            status="completed",
            risk_score=72,
            asset_id=assets[0].id,
            assessor="Security Team",
            notes="Automated Nessus scan with manual verification of critical findings.",
            scheduled_date=utcnow() - timedelta(days=14),
            completed_date=utcnow() - timedelta(days=12),
        ),
        Assessment(
            title="PCI-DSS Compliance Review",
            assessment_type="compliance",
            status="in_progress",
            risk_score=45,
            asset_id=assets[1].id,
            assessor="Compliance Officer",
            notes="Annual PCI-DSS self-assessment questionnaire review.",
            scheduled_date=utcnow() - timedelta(days=3),
        ),
        Assessment(
            title="Penetration Test - API Gateway",
            assessment_type="penetration_test",
            status="planned",
            risk_score=0,
            asset_id=assets[3].id,
            assessor="External Vendor",
            notes="Scheduled external pentest for OWASP Top 10 coverage.",
            scheduled_date=utcnow() + timedelta(days=7),
        ),
        Assessment(
            title="Endpoint Security Posture Review",
            assessment_type="security_audit",
            status="completed",
            risk_score=38,
            asset_id=assets[2].id,
            assessor="Security Team",
            completed_date=utcnow() - timedelta(days=30),
        ),
    ]
    db.session.add_all(assessments)
    db.session.flush()

    findings = [
        Finding(
            assessment_id=assessments[0].id,
            title="Outdated OpenSSL Library (CVE-2024-XXXX)",
            severity="critical",
            description="Web server running OpenSSL 1.0.2 with known remote code execution vulnerability.",
            remediation="Upgrade OpenSSL to version 3.0.13 or later and restart services.",
            status="open",
            cvss_score=9.8,
        ),
        Finding(
            assessment_id=assessments[0].id,
            title="Missing HTTP Security Headers",
            severity="medium",
            description="HSTS, X-Frame-Options, and CSP headers not configured.",
            remediation="Configure security headers in web server configuration.",
            status="in_progress",
            cvss_score=5.3,
        ),
        Finding(
            assessment_id=assessments[0].id,
            title="TLS 1.0/1.1 Enabled",
            severity="high",
            description="Legacy TLS versions still accepted, vulnerable to BEAST and POODLE attacks.",
            remediation="Disable TLS 1.0 and 1.1, enforce TLS 1.2 minimum.",
            status="open",
            cvss_score=7.4,
        ),
        Finding(
            assessment_id=assessments[1].id,
            title="Insufficient Log Retention",
            severity="medium",
            description="Audit logs retained for 30 days; PCI requires minimum 90 days.",
            remediation="Extend log retention policy and configure centralized logging.",
            status="open",
            cvss_score=4.0,
        ),
        Finding(
            assessment_id=assessments[3].id,
            title="Antivirus Definitions Outdated on 12 Endpoints",
            severity="high",
            description="12 workstations have AV definitions older than 7 days.",
            remediation="Force AV definition update via management console.",
            status="resolved",
            cvss_score=6.5,
        ),
    ]
    db.session.add_all(findings)

    incidents = [
        Incident(
            title="Suspicious Login Attempts from Foreign IP",
            severity="high",
            status="investigating",
            category="unauthorized_access",
            description=(
                "Multiple failed login attempts detected on admin portal from IP "
                "185.x.x.x (Russia). 847 attempts in 2 hours."
            ),
            assigned_to="SOC Analyst - John",
            asset_id=assets[0].id,
            playbook_id=playbooks[1].id,
            detected_at=utcnow() - timedelta(hours=6),
        ),
        Incident(
            title="Phishing Email Campaign Detected",
            severity="medium",
            status="contained",
            category="phishing",
            description=(
                "15 employees received phishing emails impersonating IT department "
                "requesting password reset."
            ),
            assigned_to="SOC Analyst - Sarah",
            asset_id=assets[2].id,
            playbook_id=playbooks[2].id,
            detected_at=utcnow() - timedelta(days=2),
        ),
        Incident(
            title="Ransomware Detected on Workstation WS-042",
            severity="critical",
            status="open",
            category="malware",
            description=(
                "EDR alert: ransomware behavior detected on workstation WS-042. "
                "File encryption activity observed in user Documents folder."
            ),
            assigned_to="IR Lead - Mike",
            asset_id=assets[2].id,
            playbook_id=playbooks[0].id,
            detected_at=utcnow() - timedelta(hours=1),
        ),
        Incident(
            title="Resolved: DDoS Attack on API Gateway",
            severity="high",
            status="closed",
            category="ddos",
            description="Volumetric DDoS attack peaked at 2.5 Gbps. Mitigated via CDN scrubbing.",
            assigned_to="Network Team",
            asset_id=assets[3].id,
            playbook_id=playbooks[3].id,
            detected_at=utcnow() - timedelta(days=10),
            resolved_at=utcnow() - timedelta(days=9),
        ),
    ]
    db.session.add_all(incidents)
    db.session.flush()

    events = [
        IncidentEvent(
            incident_id=incidents[0].id,
            event_type="detection",
            description="SIEM alert triggered: brute force login pattern detected",
            actor="SIEM System",
        ),
        IncidentEvent(
            incident_id=incidents[0].id,
            event_type="action",
            description="Blocked source IP 185.x.x.x at firewall",
            actor="John",
        ),
        IncidentEvent(
            incident_id=incidents[0].id,
            event_type="investigation",
            description="Reviewing authentication logs for successful logins from blocked IP",
            actor="John",
        ),
        IncidentEvent(
            incident_id=incidents[2].id,
            event_type="detection",
            description="EDR alert: suspicious file encryption behavior on WS-042",
            actor="CrowdStrike EDR",
        ),
        IncidentEvent(
            incident_id=incidents[2].id,
            event_type="action",
            description="Workstation WS-042 isolated from network",
            actor="Mike",
        ),
        IncidentEvent(
            incident_id=incidents[2].id,
            event_type="action",
            description="Memory dump initiated for forensic analysis",
            actor="Mike",
        ),
    ]
    db.session.add_all(events)
    db.session.commit()
