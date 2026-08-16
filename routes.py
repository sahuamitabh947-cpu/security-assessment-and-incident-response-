from datetime import datetime

from flask import Blueprint, jsonify, request

from models import Assessment, Asset, Finding, Incident, IncidentEvent, Playbook, db, utcnow

api = Blueprint("api", __name__, url_prefix="/api")


def parse_datetime(value):
    if not value:
        return None
    if isinstance(value, datetime):
        return value
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


# --- Dashboard ---


@api.route("/dashboard", methods=["GET"])
def dashboard_stats():
    open_incidents = Incident.query.filter(Incident.status.notin_(["closed", "resolved"])).count()
    critical_incidents = Incident.query.filter(
        Incident.severity == "critical",
        Incident.status.notin_(["closed", "resolved"]),
    ).count()
    open_findings = Finding.query.filter_by(status="open").count()
    critical_findings = Finding.query.filter_by(severity="critical", status="open").count()
    active_assessments = Assessment.query.filter(
        Assessment.status.in_(["planned", "in_progress"])
    ).count()
    total_assets = Asset.query.count()

    recent_incidents = (
        Incident.query.order_by(Incident.detected_at.desc()).limit(5).all()
    )
    recent_findings = (
        Finding.query.filter_by(status="open")
        .order_by(Finding.created_at.desc())
        .limit(5)
        .all()
    )

    severity_breakdown = {}
    for sev in ["critical", "high", "medium", "low"]:
        severity_breakdown[sev] = Incident.query.filter(
            Incident.severity == sev,
            Incident.status.notin_(["closed", "resolved"]),
        ).count()

    return jsonify(
        {
            "open_incidents": open_incidents,
            "critical_incidents": critical_incidents,
            "open_findings": open_findings,
            "critical_findings": critical_findings,
            "active_assessments": active_assessments,
            "total_assets": total_assets,
            "severity_breakdown": severity_breakdown,
            "recent_incidents": [i.to_dict() for i in recent_incidents],
            "recent_findings": [f.to_dict() for f in recent_findings],
        }
    )


# --- Assets ---


@api.route("/assets", methods=["GET"])
def list_assets():
    assets = Asset.query.order_by(Asset.name).all()
    return jsonify([a.to_dict() for a in assets])


@api.route("/assets", methods=["POST"])
def create_asset():
    data = request.get_json() or {}
    asset = Asset(
        name=data["name"],
        asset_type=data.get("asset_type", "server"),
        ip_address=data.get("ip_address"),
        owner=data.get("owner"),
        criticality=data.get("criticality", "medium"),
        status=data.get("status", "active"),
    )
    db.session.add(asset)
    db.session.commit()
    return jsonify(asset.to_dict()), 201


@api.route("/assets/<int:asset_id>", methods=["PUT"])
def update_asset(asset_id):
    asset = db.get_or_404(Asset, asset_id)
    data = request.get_json() or {}
    for field in ["name", "asset_type", "ip_address", "owner", "criticality", "status"]:
        if field in data:
            setattr(asset, field, data[field])
    db.session.commit()
    return jsonify(asset.to_dict())


@api.route("/assets/<int:asset_id>", methods=["DELETE"])
def delete_asset(asset_id):
    asset = db.get_or_404(Asset, asset_id)
    db.session.delete(asset)
    db.session.commit()
    return jsonify({"message": "Asset deleted"})


# --- Assessments ---


@api.route("/assessments", methods=["GET"])
def list_assessments():
    assessments = Assessment.query.order_by(Assessment.created_at.desc()).all()
    return jsonify([a.to_dict() for a in assessments])


@api.route("/assessments/<int:assessment_id>", methods=["GET"])
def get_assessment(assessment_id):
    assessment = db.get_or_404(Assessment, assessment_id)
    result = assessment.to_dict()
    result["findings"] = [f.to_dict() for f in assessment.findings]
    return jsonify(result)


@api.route("/assessments", methods=["POST"])
def create_assessment():
    data = request.get_json() or {}
    assessment = Assessment(
        title=data["title"],
        assessment_type=data.get("assessment_type", "security_audit"),
        status=data.get("status", "planned"),
        asset_id=data.get("asset_id"),
        assessor=data.get("assessor"),
        notes=data.get("notes"),
        scheduled_date=parse_datetime(data.get("scheduled_date")),
    )
    db.session.add(assessment)
    db.session.commit()
    return jsonify(assessment.to_dict()), 201


@api.route("/assessments/<int:assessment_id>", methods=["PUT"])
def update_assessment(assessment_id):
    assessment = db.get_or_404(Assessment, assessment_id)
    data = request.get_json() or {}
    for field in ["title", "assessment_type", "status", "asset_id", "assessor", "notes", "risk_score"]:
        if field in data:
            setattr(assessment, field, data[field])
    if "scheduled_date" in data:
        assessment.scheduled_date = parse_datetime(data["scheduled_date"])
    if data.get("status") == "completed" and not assessment.completed_date:
        assessment.completed_date = utcnow()
    db.session.commit()
    return jsonify(assessment.to_dict())


@api.route("/assessments/<int:assessment_id>", methods=["DELETE"])
def delete_assessment(assessment_id):
    assessment = db.get_or_404(Assessment, assessment_id)
    db.session.delete(assessment)
    db.session.commit()
    return jsonify({"message": "Assessment deleted"})


# --- Findings ---


@api.route("/findings", methods=["GET"])
def list_findings():
    severity = request.args.get("severity")
    status = request.args.get("status")
    query = Finding.query
    if severity:
        query = query.filter_by(severity=severity)
    if status:
        query = query.filter_by(status=status)
    findings = query.order_by(Finding.created_at.desc()).all()
    return jsonify([f.to_dict() for f in findings])


@api.route("/findings", methods=["POST"])
def create_finding():
    data = request.get_json() or {}
    finding = Finding(
        assessment_id=data["assessment_id"],
        title=data["title"],
        severity=data.get("severity", "medium"),
        description=data.get("description"),
        remediation=data.get("remediation"),
        status=data.get("status", "open"),
        cvss_score=data.get("cvss_score"),
    )
    db.session.add(finding)
    db.session.commit()
    _recalculate_risk_score(data["assessment_id"])
    return jsonify(finding.to_dict()), 201


@api.route("/findings/<int:finding_id>", methods=["PUT"])
def update_finding(finding_id):
    finding = db.get_or_404(Finding, finding_id)
    data = request.get_json() or {}
    for field in ["title", "severity", "description", "remediation", "status", "cvss_score"]:
        if field in data:
            setattr(finding, field, data[field])
    db.session.commit()
    _recalculate_risk_score(finding.assessment_id)
    return jsonify(finding.to_dict())


def _recalculate_risk_score(assessment_id):
    assessment = db.get_or_404(Assessment, assessment_id)
    open_findings = Finding.query.filter_by(assessment_id=assessment_id, status="open").all()
    if not open_findings:
        assessment.risk_score = 0
    else:
        severity_weights = {"critical": 25, "high": 15, "medium": 8, "low": 3}
        score = sum(severity_weights.get(f.severity, 5) for f in open_findings)
        assessment.risk_score = min(score, 100)
    db.session.commit()


# --- Incidents ---


@api.route("/incidents", methods=["GET"])
def list_incidents():
    status = request.args.get("status")
    severity = request.args.get("severity")
    query = Incident.query
    if status:
        query = query.filter_by(status=status)
    if severity:
        query = query.filter_by(severity=severity)
    incidents = query.order_by(Incident.detected_at.desc()).all()
    return jsonify([i.to_dict() for i in incidents])


@api.route("/incidents/<int:incident_id>", methods=["GET"])
def get_incident(incident_id):
    incident = db.get_or_404(Incident, incident_id)
    result = incident.to_dict()
    result["timeline"] = [e.to_dict() for e in incident.timeline]
    return jsonify(result)


@api.route("/incidents", methods=["POST"])
def create_incident():
    data = request.get_json() or {}
    incident = Incident(
        title=data["title"],
        severity=data.get("severity", "medium"),
        status=data.get("status", "open"),
        category=data.get("category"),
        description=data.get("description"),
        assigned_to=data.get("assigned_to"),
        asset_id=data.get("asset_id"),
        playbook_id=data.get("playbook_id"),
        detected_at=parse_datetime(data.get("detected_at")) or utcnow(),
    )
    db.session.add(incident)
    db.session.flush()

    event = IncidentEvent(
        incident_id=incident.id,
        event_type="creation",
        description=f"Incident created: {incident.title}",
        actor=data.get("assigned_to", "System"),
    )
    db.session.add(event)
    db.session.commit()
    return jsonify(incident.to_dict()), 201


@api.route("/incidents/<int:incident_id>", methods=["PUT"])
def update_incident(incident_id):
    incident = db.get_or_404(Incident, incident_id)
    data = request.get_json() or {}
    old_status = incident.status
    for field in [
        "title",
        "severity",
        "status",
        "category",
        "description",
        "assigned_to",
        "asset_id",
        "playbook_id",
    ]:
        if field in data:
            setattr(incident, field, data[field])

    if data.get("status") in ("closed", "resolved") and not incident.resolved_at:
        incident.resolved_at = utcnow()

    if "status" in data and data["status"] != old_status:
        event = IncidentEvent(
            incident_id=incident.id,
            event_type="status_change",
            description=f"Status changed from '{old_status}' to '{data['status']}'",
            actor=data.get("actor", "System"),
        )
        db.session.add(event)

    db.session.commit()
    return jsonify(incident.to_dict())


@api.route("/incidents/<int:incident_id>/events", methods=["POST"])
def add_incident_event(incident_id):
    incident = db.get_or_404(Incident, incident_id)
    data = request.get_json() or {}
    event = IncidentEvent(
        incident_id=incident.id,
        event_type=data.get("event_type", "note"),
        description=data["description"],
        actor=data.get("actor"),
    )
    db.session.add(event)
    db.session.commit()
    return jsonify(event.to_dict()), 201


# --- Playbooks ---


@api.route("/playbooks", methods=["GET"])
def list_playbooks():
    playbooks = Playbook.query.order_by(Playbook.name).all()
    return jsonify([p.to_dict() for p in playbooks])


@api.route("/playbooks/<int:playbook_id>", methods=["GET"])
def get_playbook(playbook_id):
    playbook = db.get_or_404(Playbook, playbook_id)
    return jsonify(playbook.to_dict())


@api.route("/playbooks", methods=["POST"])
def create_playbook():
    data = request.get_json() or {}
    playbook = Playbook(
        name=data["name"],
        category=data.get("category"),
        description=data.get("description"),
        steps=data.get("steps"),
    )
    db.session.add(playbook)
    db.session.commit()
    return jsonify(playbook.to_dict()), 201
