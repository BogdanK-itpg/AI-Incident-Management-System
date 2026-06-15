import sys, os, json, queue, time
from flask import Flask, jsonify, request, render_template, Response, stream_with_context, send_file

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from core.event_manager import EventManager
from ai.classifier import IncidentClassifier
from services.database_service import DatabaseService
from services.file_service import export_incidents_to_json, export_incidents_to_json_string, import_incidents_from_json
from models.incident import Incident, create_incident_from_category
from models.technician import Technician

app = Flask(__name__)

db = DatabaseService()
classifier = IncidentClassifier()
event_manager = EventManager()
event_queue = queue.Queue()

def event_callback(data):
    event_queue.put(data)

def on_incident_created(data):
    event_queue.put({"type": "on_incident_created", "data": data})

def on_priority_changed(data):
    event_queue.put({"type": "on_priority_changed", "data": data})

def on_critical_detected(data):
    event_queue.put({"type": "on_critical_detected", "data": data})

def on_high_priority_auto_assign(data):
    incident_id = data.get('id')
    if incident_id:
        tech = db.get_least_busy_technician()
        if tech:
            inc = db.select_incident(incident_id)
            if inc:
                inc.assign_technician(tech.id)
                tech.take_incident(incident_id)
                db.update_incident(incident_id, {"assigned_technician": tech.id, "status": "In Progress"})
                event_queue.put({
                    "type": "on_technician_assigned",
                    "data": {
                        "incident_id": incident_id,
                        "technician_name": tech.name,
                        "title": data.get('title', '')
                    }
                })

event_manager.subscribe("on_incident_created", on_incident_created)
event_manager.subscribe("on_priority_changed", on_priority_changed)
event_manager.subscribe("on_critical_detected", on_critical_detected)
event_manager.subscribe_with_priority("on_incident_created", on_high_priority_auto_assign, "High")

PRIORITY_MAP = {"висок": "High", "high": "High", "среден": "Medium", "medium": "Medium", "нисък": "Low", "low": "Low"}
PRIORITY_BG = {"High": "Висок", "Medium": "Среден", "Low": "Нисък"}
STATUS_BG = {"Open": "Отворен", "In Progress": "В работа", "Closed": "Затворен"}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/incidents', methods=['GET'])
def get_incidents():
    incidents = db.select_all_incidents()
    result = []
    for inc in incidents:
        d = inc.to_dict()
        tech = db.select_technician(inc.assigned_technician) if inc.assigned_technician else None
        d['technician_name'] = tech.name if tech else None
        result.append(d)
    return jsonify(result)

@app.route('/api/incidents', methods=['POST'])
def create_incident():
    data = request.get_json()
    title = data.get('title', '').strip()
    description = data.get('description', '').strip()
    category = data.get('category', 'Друго').strip()
    if not title or not description:
        return jsonify({"error": "Заглавието и описанието са задължителни"}), 400

    manual_priority = data.get('priority', '').strip()
    if manual_priority in ("Low", "Medium", "High"):
        incident = create_incident_from_category(id=None, title=title, description=description, category=category, status="Open", priority=manual_priority)
        new_priority = manual_priority
    else:
        incident = create_incident_from_category(id=None, title=title, description=description, category=category, status="Open", priority="Low")
        new_priority = classifier.predict_priority(incident)
    old_priority = incident.priority
    incident.priority = new_priority

    incident_id = db.insert_incident(incident)
    incident.id = incident_id

    event_manager.trigger("on_incident_created", incident.to_dict())
    if old_priority != new_priority:
        event_manager.trigger("on_priority_changed", {"id": incident_id, "old_priority": old_priority, "new_priority": new_priority})
    if new_priority == "High":
        event_manager.trigger("on_critical_detected", {"id": incident_id, "title": title, "priority": new_priority})

    return jsonify({"message": f"Инцидент '{title}' създаден с ID: {incident_id}", "incident": incident.to_dict()}), 201

@app.route('/api/incidents/<int:incident_id>', methods=['GET'])
def get_incident(incident_id):
    inc = db.select_incident(incident_id)
    if not inc:
        return jsonify({"error": "Инцидентът не е намерен"}), 404
    d = inc.to_dict()
    tech = db.select_technician(inc.assigned_technician) if inc.assigned_technician else None
    d['technician_name'] = tech.name if tech else None
    return jsonify(d)

@app.route('/api/incidents/<int:incident_id>', methods=['DELETE'])
def delete_incident(incident_id):
    if db.delete_incident(incident_id):
        return jsonify({"message": f"Инцидент {incident_id} изтрит"})
    return jsonify({"error": "Инцидентът не е намерен"}), 404

@app.route('/api/incidents/<int:incident_id>/close', methods=['POST'])
def close_incident(incident_id):
    inc = db.select_incident(incident_id)
    if not inc:
        return jsonify({"error": "Инцидентът не е намерен"}), 404
    inc.close_incident()
    db.update_incident(incident_id, {"status": "Closed"})
    return jsonify({"message": f"Инцидент {incident_id} затворен", "status": "Closed"})

@app.route('/api/incidents/<int:incident_id>/assign', methods=['POST'])
def assign_technician(incident_id):
    data = request.get_json()
    tech_id = data.get('technician_id')
    if not tech_id:
        return jsonify({"error": "technician_id е задължителен"}), 400
    tech = db.select_technician(tech_id)
    if not tech:
        return jsonify({"error": "Техникът не е намерен"}), 404
    inc = db.select_incident(incident_id)
    if not inc:
        return jsonify({"error": "Инцидентът не е намерен"}), 404
    inc.assign_technician(tech_id)
    tech.take_incident(incident_id)
    db.update_incident(incident_id, {"assigned_technician": tech_id, "status": "In Progress"})
    return jsonify({"message": f"Техник {tech.name} назначен за инцидент {incident_id}"})

@app.route('/api/incidents/<int:incident_id>/status', methods=['PUT'])
def update_status(incident_id):
    data = request.get_json()
    status = data.get('status', '').strip()
    status_map = {"отворен": "Open", "затворен": "Closed", "в работа": "In Progress", "open": "Open", "closed": "Closed", "in progress": "In Progress"}
    db_status = status_map.get(status.lower(), status)
    valid = ["Open", "In Progress", "Closed"]
    if db_status not in valid:
        return jsonify({"error": f"Невалиден статус. Използвайте: {', '.join(valid)}"}), 400
    inc = db.select_incident(incident_id)
    if not inc:
        return jsonify({"error": "Инцидентът не е намерен"}), 404
    inc.update_status(db_status)
    db.update_incident(incident_id, {"status": db_status})
    return jsonify({"message": f"Статусът обновен на {db_status}"})

@app.route('/api/technicians', methods=['GET'])
def get_technicians():
    techs = db.select_all_technicians()
    return jsonify([t.to_dict() for t in techs])

@app.route('/api/technicians', methods=['POST'])
def add_technician():
    data = request.get_json()
    name = data.get('name', '').strip()
    department = data.get('department', '').strip()
    if not name or not department:
        return jsonify({"error": "Името и отделът са задължителни"}), 400
    tech = Technician(id=None, name=name, department=department, active_tasks=[])
    tech_id = db.insert_technician(tech)
    return jsonify({"message": f"Техник '{name}' добавен", "id": tech_id}), 201

@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    incidents = db.select_all_incidents()
    total = len(incidents)
    priority_stats = {"High": 0, "Medium": 0, "Low": 0}
    status_stats = {"Open": 0, "In Progress": 0, "Closed": 0}
    for inc in incidents:
        if inc.priority in priority_stats:
            priority_stats[inc.priority] += 1
        if inc.status in status_stats:
            status_stats[inc.status] += 1
    return jsonify({
        "total": total,
        "by_priority": {PRIORITY_BG.get(k, k): v for k, v in priority_stats.items()},
        "by_status": {STATUS_BG.get(k, k): v for k, v in status_stats.items()}
    })

@app.route('/api/history', methods=['GET'])
def get_history():
    rows = db.get_history()
    return jsonify(rows)

@app.route('/api/export/json', methods=['GET'])
def export_json():
    format = request.args.get('format', 'download')
    if format == 'string':
        data = export_incidents_to_json_string()
        return data, 200, {'Content-Type': 'application/json; charset=utf-8'}
    filepath = export_incidents_to_json()
    return send_file(filepath, as_attachment=True, download_name=os.path.basename(filepath))

@app.route('/api/import/json', methods=['POST'])
def import_json():
    if 'file' in request.files:
        file = request.files['file']
        try:
            content = json.loads(file.read().decode('utf-8'))
        except Exception as e:
            return jsonify({"error": f"Невалиден JSON файл: {e}"}), 400
    else:
        data = request.get_json()
        content = data if isinstance(data, dict) else {"incidents": data}
    items = content.get("incidents", content if isinstance(content, list) else [])
    if not isinstance(items, list):
        items = [items]
    result = import_incidents_from_json(items)
    return jsonify(result)

@app.route('/api/analysis', methods=['GET'])
def get_analysis():
    data = export_incidents_to_json_string()
    incidents_data = json.loads(data)
    incidents = incidents_data.get("incidents", [])
    total = len(incidents)
    priority_counts = {"High": 0, "Medium": 0, "Low": 0}
    status_counts = {"Open": 0, "In Progress": 0, "Closed": 0}
    category_counts = {}
    for inc in incidents:
        p = inc.get("priority", "Low")
        if p in priority_counts:
            priority_counts[p] += 1
        s = inc.get("status", "Open")
        if s in status_counts:
            status_counts[s] += 1
        c = inc.get("category", "Друго")
        category_counts[c] = category_counts.get(c, 0) + 1
    high_pct = round(priority_counts["High"] / total * 100, 1) if total else 0
    medium_pct = round(priority_counts["Medium"] / total * 100, 1) if total else 0
    low_pct = round(priority_counts["Low"] / total * 100, 1) if total else 0
    top_category = max(category_counts, key=category_counts.get) if category_counts else "—"
    return jsonify({
        "total": total,
        "priority_distribution": {
            "High": {"count": priority_counts["High"], "percent": high_pct},
            "Medium": {"count": priority_counts["Medium"], "percent": medium_pct},
            "Low": {"count": priority_counts["Low"], "percent": low_pct}
        },
        "status_distribution": {
            "Open": status_counts["Open"],
            "In Progress": status_counts["In Progress"],
            "Closed": status_counts["Closed"]
        },
        "top_category": {"name": top_category, "count": category_counts.get(top_category, 0)},
        "category_distribution": category_counts
    })

@app.route('/api/events', methods=['GET'])
def event_stream():
    def generate():
        while True:
            try:
                event = event_queue.get(timeout=30)
                yield f"data: {json.dumps(event, default=str)}\n\n"
            except queue.Empty:
                yield f"data: {json.dumps({'type': 'ping'})}\n\n"
    return Response(stream_with_context(generate()), mimetype='text/event-stream')

if __name__ == '__main__':
    app.run(debug=True, port=5000)
