from datetime import datetime, timezone

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


def utcnow():
    return datetime.now(timezone.utc)


class Asset(db.Model):
    __tablename__ = "assets"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    asset_type = db.Column(db.String(50), nullable=False)
    ip_address = db.Column(db.String(45))
    owner = db.Column(db.String(80))
    criticality = db.Column(db.String(20), default="medium")
    status = db.Column(db.String(20), default="active")
    created_at = db.Column(db.DateTime, default=utcnow)

    assessments = db.relationship("Assessment", backref="asset", lazy=True)
    incidents = db.relationship("Incident", backref="asset", lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "asset_type": self.asset_type,
            "ip_address": self.ip_address,
            "owner": self.owner,
            "criticality": self.criticality,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Assessment(db.Model):
    __tablename__ = "assessments"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    assessment_type = db.Column(db.String(50), nullable=False)
    status = db.Column(db.String(20), default="planned")
    risk_score = db.Column(db.Integer, default=0)
    asset_id = db.Column(db.Integer, db.ForeignKey("assets.id"))
    assessor = db.Column(db.String(80))
    notes = db.Column(db.Text)
    scheduled_date = db.Column(db.DateTime)
    completed_date = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=utcnow)

    findings = db.relationship(
        "Finding", backref="assessment", lazy=True, cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "assessment_type": self.assessment_type,
            "status": self.status,
            "risk_score": self.risk_score,
            "asset_id": self.asset_id,
            "asset_name": self.asset.name if self.asset else None,
            "assessor": self.assessor,
            "notes": self.notes,
            "scheduled_date": self.scheduled_date.isoformat()
            if self.scheduled_date
            else None,
            "completed_date": self.completed_date.isoformat()
            if self.completed_date
            else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "findings_count": len(self.findings),
        }


class Finding(db.Model):
    __tablename__ = "findings"

    id = db.Column(db.Integer, primary_key=True)
    assessment_id = db.Column(db.Integer, db.ForeignKey("assessments.id"), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    severity = db.Column(db.String(20), nullable=False)
    description = db.Column(db.Text)
    remediation = db.Column(db.Text)
    status = db.Column(db.String(20), default="open")
    cvss_score = db.Column(db.Float)
    created_at = db.Column(db.DateTime, default=utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "assessment_id": self.assessment_id,
            "title": self.title,
            "severity": self.severity,
            "description": self.description,
            "remediation": self.remediation,
            "status": self.status,
            "cvss_score": self.cvss_score,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Incident(db.Model):
    __tablename__ = "incidents"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    severity = db.Column(db.String(20), nullable=False)
    status = db.Column(db.String(30), default="open")
    category = db.Column(db.String(50))
    description = db.Column(db.Text)
    assigned_to = db.Column(db.String(80))
    asset_id = db.Column(db.Integer, db.ForeignKey("assets.id"))
    playbook_id = db.Column(db.Integer, db.ForeignKey("playbooks.id"))
    detected_at = db.Column(db.DateTime, default=utcnow)
    resolved_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=utcnow)

    timeline = db.relationship(
        "IncidentEvent",
        backref="incident",
        lazy=True,
        cascade="all, delete-orphan",
        order_by="IncidentEvent.timestamp",
    )

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "severity": self.severity,
            "status": self.status,
            "category": self.category,
            "description": self.description,
            "assigned_to": self.assigned_to,
            "asset_id": self.asset_id,
            "asset_name": self.asset.name if self.asset else None,
            "playbook_id": self.playbook_id,
            "playbook_name": self.playbook.name if self.playbook else None,
            "detected_at": self.detected_at.isoformat() if self.detected_at else None,
            "resolved_at": self.resolved_at.isoformat() if self.resolved_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "timeline_count": len(self.timeline),
        }


class IncidentEvent(db.Model):
    __tablename__ = "incident_events"

    id = db.Column(db.Integer, primary_key=True)
    incident_id = db.Column(db.Integer, db.ForeignKey("incidents.id"), nullable=False)
    event_type = db.Column(db.String(50), nullable=False)
    description = db.Column(db.Text, nullable=False)
    actor = db.Column(db.String(80))
    timestamp = db.Column(db.DateTime, default=utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "incident_id": self.incident_id,
            "event_type": self.event_type,
            "description": self.description,
            "actor": self.actor,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
        }


class Playbook(db.Model):
    __tablename__ = "playbooks"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    category = db.Column(db.String(50))
    description = db.Column(db.Text)
    steps = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=utcnow)

    incidents = db.relationship("Incident", backref="playbook", lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "category": self.category,
            "description": self.description,
            "steps": self.steps,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
