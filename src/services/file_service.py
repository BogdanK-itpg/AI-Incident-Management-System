import json
import os
from datetime import datetime
from typing import List, Dict, Any
from services.database_service import DatabaseService

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXPORTS_DIR = os.path.join(BASE_DIR, "exports")

os.makedirs(EXPORTS_DIR, exist_ok=True)

def export_incidents_to_json() -> str:
    db = DatabaseService()
    incidents = db.select_all_incidents()
    data = []
    for inc in incidents:
        tech_name = None
        if inc.assigned_technician:
            tech = db.select_technician(inc.assigned_technician)
            tech_name = tech.name if tech else None
        data.append({
            "id": inc.id,
            "title": inc.title,
            "description": inc.description,
            "category": inc.category,
            "priority": inc.priority,
            "status": inc.status,
            "assigned_technician": tech_name,
            "assigned_technician_id": inc.assigned_technician,
            "created_at": str(inc.created_at) if inc.created_at else None
        })
    filename = f"incidents_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    filepath = os.path.join(EXPORTS_DIR, filename)
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump({
            "export_date": datetime.now().isoformat(),
            "total": len(data),
            "incidents": data
        }, f, ensure_ascii=False, indent=2)
    return filepath

def export_incidents_to_json_string() -> str:
    db = DatabaseService()
    incidents = db.select_all_incidents()
    data = []
    for inc in incidents:
        tech_name = None
        if inc.assigned_technician:
            tech = db.select_technician(inc.assigned_technician)
            tech_name = tech.name if tech else None
        data.append({
            "id": inc.id,
            "title": inc.title,
            "description": inc.description,
            "category": inc.category,
            "priority": inc.priority,
            "status": inc.status,
            "assigned_technician": tech_name,
            "assigned_technician_id": inc.assigned_technician,
            "created_at": str(inc.created_at) if inc.created_at else None
        })
    return json.dumps({
        "export_date": datetime.now().isoformat(),
        "total": len(data),
        "incidents": data
    }, ensure_ascii=False, indent=2)

def import_incidents_from_json(data: List[Dict[str, Any]]) -> Dict[str, Any]:
    db = DatabaseService()
    imported = 0
    errors = []
    for item in data:
        title = item.get("title", "").strip()
        description = item.get("description", "").strip()
        category = item.get("category", "Друго").strip()
        if not title or not description:
            errors.append(f"Пропуснат инцидент с липсващи данни: {item}")
            continue
        from models.incident import Incident
        from ai.classifier import IncidentClassifier
        classifier = IncidentClassifier()
        incident = Incident(
            id=None, title=title, description=description,
            category=category, status="Open", priority="Low"
        )
        incident.priority = classifier.predict_priority(incident)
        incident_id = db.insert_incident(incident)
        if incident_id:
            imported += 1
    return {"imported": imported, "errors": errors, "total": len(data)}

def list_exports() -> List[str]:
    if not os.path.exists(EXPORTS_DIR):
        return []
    files = [f for f in os.listdir(EXPORTS_DIR) if f.endswith('.json')]
    files.sort(reverse=True)
    return files[:20]
