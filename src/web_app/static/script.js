function showToast(message, type) {
    const el = document.createElement('div');
    el.className = 'toast toast-' + (type || 'info');
    el.textContent = message;
    document.body.appendChild(el);
    setTimeout(() => el.classList.add('show'), 10);
    setTimeout(() => {
        el.classList.remove('show');
        setTimeout(() => el.remove(), 300);
    }, 3000);
}

document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('.nav-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            document.querySelectorAll('.nav-btn').forEach(b => b.classList.remove('active'));
            document.querySelectorAll('.section').forEach(s => s.classList.remove('active'));
            btn.classList.add('active');
            document.getElementById('section-' + btn.dataset.section).classList.add('active');
        });
    });

    document.getElementById('create-form').addEventListener('submit', async (e) => {
        e.preventDefault();
        const title = document.getElementById('inc-title').value.trim();
        const description = document.getElementById('inc-description').value.trim();
        const category = document.getElementById('inc-category').value;
        const priority = document.getElementById('inc-priority').value;
        if (!title || !description) return;
        try {
            const body = { title, description, category };
            if (priority) body.priority = priority;
            const res = await fetch('/api/incidents', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(body)
            });
            const result = await res.json();
            if (!res.ok) {
                showToast('Грешка: ' + (result.error || 'Неизвестна грешка'), 'error');
                return;
            }
            document.getElementById('create-form').reset();
            showToast('Инцидентът е създаден успешно!', 'success');
            loadDashboard();
            loadIncidents();
            loadStatistics();
            showSection('incidents');
        } catch (err) {
            showToast('Грешка при създаване: ' + err.message, 'error');
        }
    });

    document.getElementById('import-form').addEventListener('submit', async (e) => {
        e.preventDefault();
        const fileInput = document.getElementById('import-file');
        if (!fileInput.files.length) { alert('Изберете файл'); return; }
        const formData = new FormData();
        formData.append('file', fileInput.files[0]);
        try {
            const res = await fetch('/api/import/json', { method: 'POST', body: formData });
            const result = await res.json();
            const div = document.getElementById('import-result');
            if (result.error) {
                div.innerHTML = `<div class="stat-card"><p style="color:#ef4444;">Грешка: ${result.error}</p></div>`;
            } else {
                div.innerHTML = `<div class="stat-card"><p style="color:#22c55e;">Импортирани: ${result.imported} / ${result.total}</p></div>`;
                loadDashboard();
                loadIncidents();
                loadStatistics();
            }
        } catch (err) {
            alert('Грешка при импорт: ' + err);
        }
        fileInput.value = '';
    });

    document.getElementById('tech-form').addEventListener('submit', async (e) => {
        e.preventDefault();
        const name = document.getElementById('tech-name').value.trim();
        const department = document.getElementById('tech-department').value.trim();
        if (!name || !department) return;
        await fetch('/api/technicians', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ name, department })
        });
        document.getElementById('tech-form').reset();
        loadTechnicians();
    });

    loadDashboard();
    loadIncidents();
    loadTechnicians();
    loadStatistics();
    loadAnalysis();
    connectSSE();
    setInterval(loadDashboard, 10000);
});

function showSection(name) {
    document.querySelectorAll('.nav-btn').forEach(b => b.classList.remove('active'));
    document.querySelectorAll('.section').forEach(s => s.classList.remove('active'));
    document.querySelector(`.nav-btn[data-section="${name}"]`).classList.add('active');
    document.getElementById('section-' + name).classList.add('active');
}

async function loadDashboard() {
    try {
        const [incidentsRes, statsRes] = await Promise.all([
            fetch('/api/incidents'),
            fetch('/api/statistics')
        ]);
        const incidents = await incidentsRes.json();
        const stats = await statsRes.json();

        const grid = document.getElementById('dashboard-stats');
        grid.innerHTML = `
            <div class="stat-card"><div class="stat-value">${stats.total}</div><div class="stat-label">Общо инциденти</div></div>
            <div class="stat-card"><div class="stat-value">${stats.by_priority.Висок || 0}</div><div class="stat-label">Висок приоритет</div></div>
            <div class="stat-card"><div class="stat-value">${stats.by_priority.Среден || 0}</div><div class="stat-label">Среден приоритет</div></div>
            <div class="stat-card"><div class="stat-value">${stats.by_priority.Нисък || 0}</div><div class="stat-label">Нисък приоритет</div></div>
            <div class="stat-card"><div class="stat-value">${stats.by_status.Отворен || 0}</div><div class="stat-label">Отворени</div></div>
            <div class="stat-card"><div class="stat-value">${stats.by_status['В работа'] || 0}</div><div class="stat-label">В работа</div></div>
            <div class="stat-card"><div class="stat-value">${stats.by_status.Затворен || 0}</div><div class="stat-label">Затворени</div></div>
        `;

        const container = document.getElementById('dashboard-incidents');
        if (incidents.length === 0) {
            container.innerHTML = '<div class="empty-state">Няма инциденти</div>';
            return;
        }
        container.innerHTML = renderTable(incidents.slice(0, 5));
    } catch (err) {
        console.error('Dashboard load error:', err);
    }
}

async function loadIncidents() {
    try {
        const res = await fetch('/api/incidents');
        const incidents = await res.json();
        const container = document.getElementById('incidents-list');
        if (incidents.length === 0) {
            container.innerHTML = '<div class="empty-state">Няма инциденти</div>';
            return;
        }
        container.innerHTML = renderTable(incidents, true);
    } catch (err) {
        console.error('Incidents load error:', err);
    }
}

async function filterIncidents() {
    const priority = document.getElementById('filter-priority').value;
    const status = document.getElementById('filter-status').value;
    const category = document.getElementById('filter-category').value;
    const search = document.getElementById('filter-search').value.trim().toLowerCase();
    try {
        const res = await fetch('/api/incidents');
        const incidents = await res.json();
        let filtered = incidents;
        if (priority) {
            filtered = filtered.filter(i => i.priority === priority);
        }
        if (status) {
            filtered = filtered.filter(i => i.status === status);
        }
        if (category) {
            filtered = filtered.filter(i => i.category === category);
        }
        if (search) {
            filtered = filtered.filter(i =>
                i.title.toLowerCase().includes(search) ||
                (i.description && i.description.toLowerCase().includes(search))
            );
        }
        const container = document.getElementById('incidents-list');
        if (filtered.length === 0) {
            container.innerHTML = '<div class="empty-state">Няма инциденти, отговарящи на филтрите</div>';
            return;
        }
        container.innerHTML = renderTable(filtered, true);
    } catch (err) {
        console.error('Filter error:', err);
    }
}

function resetFilters() {
    document.getElementById('filter-priority').value = '';
    document.getElementById('filter-status').value = '';
    document.getElementById('filter-category').value = '';
    document.getElementById('filter-search').value = '';
    loadIncidents();
}

async function loadTechnicians() {
    try {
        const res = await fetch('/api/technicians');
        const techs = await res.json();
        const container = document.getElementById('technicians-list');
        if (techs.length === 0) {
            container.innerHTML = '<div class="empty-state">Няма техници</div>';
            return;
        }
        let html = '<table><tr><th>ID</th><th>Име</th><th>Отдел</th><th>Активни задачи</th></tr>';
        techs.forEach(t => {
            html += `<tr><td>${t.id}</td><td>${t.name}</td><td>${t.department}</td><td>${t.active_tasks.length}</td></tr>`;
        });
        html += '</table>';
        container.innerHTML = html;
    } catch (err) {
        console.error('Technicians load error:', err);
    }
}

async function loadStatistics() {
    try {
        const [statsRes, historyRes] = await Promise.all([
            fetch('/api/statistics'),
            fetch('/api/history')
        ]);
        const stats = await statsRes.json();
        const history = await historyRes.json();

        let html = '<div class="stats-grid">';
        html += `<div class="stat-card"><div class="stat-value">${stats.total}</div><div class="stat-label">Общо</div></div>`;
        Object.entries(stats.by_priority).forEach(([k, v]) => {
            html += `<div class="stat-card"><div class="stat-value">${v}</div><div class="stat-label">${k}</div></div>`;
        });
        Object.entries(stats.by_status).forEach(([k, v]) => {
            html += `<div class="stat-card"><div class="stat-value">${v}</div><div class="stat-label">${k}</div></div>`;
        });
        html += '</div>';
        document.getElementById('statistics-content').innerHTML = html;

        const histContainer = document.getElementById('history-content');
        if (history.length === 0) {
            histContainer.innerHTML = '<div class="empty-state">Няма записана история</div>';
            return;
        }
        let hhtml = '<table><tr><th>Време</th><th>Инцидент</th><th>Действие</th><th>Детайли</th></tr>';
        history.forEach(h => {
            const ts = h.timestamp || '';
            hhtml += `<tr><td>${ts}</td><td>${h.incident_id}</td><td>${h.action}</td><td>${h.details || ''}</td></tr>`;
        });
        hhtml += '</table>';
        histContainer.innerHTML = hhtml;
    } catch (err) {
        console.error('Statistics load error:', err);
    }
}

async function deleteIncident(id) {
    if (!confirm('Сигурни ли сте, че искате да изтриете инцидент ' + id + '?')) return;
    await fetch(`/api/incidents/${id}`, { method: 'DELETE' });
    loadIncidents();
    loadDashboard();
    loadStatistics();
}

async function closeIncident(id) {
    await fetch(`/api/incidents/${id}/close`, { method: 'POST' });
    loadIncidents();
    loadDashboard();
    loadStatistics();
}

async function showAssignForm(incidentId) {
    const res = await fetch('/api/technicians');
    const techs = await res.json();
    if (techs.length === 0) { alert('Няма налични техници'); return; }
    const techNames = techs.map(t => `ID ${t.id}: ${t.name} (${t.department})`).join('\n');
    const useTech = prompt(`Назначи техник за инцидент ${incidentId}.\n\nНалични техници:\n${techNames}\n\nВъведете ID на техник:`);
    if (!useTech) return;
    const techId = parseInt(useTech);
    if (isNaN(techId) || !techs.find(t => t.id === techId)) { alert('Невалидно ID. Използвайте ID от списъка: ' + techs.map(t => t.id).join(', ')); return; }
    await fetch(`/api/incidents/${incidentId}/assign`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ technician_id: techId })
    });
    loadIncidents();
    loadDashboard();
}

async function showIncidentDetail(id) {
    try {
        const res = await fetch(`/api/incidents/${id}`);
        const inc = await res.json();
        if (res.status === 404) { alert(inc.error); return; }
        const priorityBg = { 'High': 'Висок', 'Medium': 'Среден', 'Low': 'Нисък' };
        const statusBg = { 'Open': 'Отворен', 'In Progress': 'В работа', 'Closed': 'Затворен' };
        const typeLabels = {'hardware': 'Хардуер', 'software': 'Софтуер', 'network': 'Мрежа', 'security': 'Сигурност', 'general': 'Общ'};
        let extra = '';
        if (inc.incident_type === 'hardware' && inc.warranty_status) { extra += `<p><strong>Гаранция:</strong> ${inc.warranty_status}</p>`; }
        if (inc.incident_type === 'software' && inc.software_version) { extra += `<p><strong>Версия:</strong> ${inc.software_version}</p>`; }
        if (inc.incident_type === 'network' && inc.affected_devices !== undefined) { extra += `<p><strong>Засегнати устройства:</strong> ${inc.affected_devices}</p>`; }
        if (inc.incident_type === 'security' && inc.data_sensitivity) { extra += `<p><strong>Чувствителност:</strong> ${inc.data_sensitivity}</p>`; }
        const html = `
            <div id="incident-detail">
                <p><strong>ID:</strong> ${inc.id}</p>
                <p><strong>Заглавие:</strong> ${inc.title}</p>
                <p><strong>Описание:</strong> ${inc.description}</p>
                <p><strong>Категория:</strong> ${inc.category}</p>
                <p><strong>Тип:</strong> ${typeLabels[inc.incident_type] || inc.incident_type}</p>
                <p><strong>Приоритет:</strong> ${priorityBg[inc.priority] || inc.priority}</p>
                <p><strong>Статус:</strong> ${statusBg[inc.status] || inc.status}</p>
                <p><strong>Създаден:</strong> ${inc.created_at}</p>
                <p><strong>Техник:</strong> ${inc.technician_name || 'Не е назначен'}</p>
                ${extra}
            </div>`;
        const container = document.getElementById('incidents-list');
        const existing = container.querySelector('#incident-detail');
        if (existing) existing.remove();
        container.insertAdjacentHTML('beforeend', html);
    } catch (err) {
        console.error('Detail error:', err);
    }
}

function renderTable(incidents, withActions = false) {
    const priorityBg = { 'High': 'Висок', 'Medium': 'Среден', 'Low': 'Нисък' };
    const statusBg = { 'Open': 'Отворен', 'In Progress': 'В работа', 'Closed': 'Затворен' };
    const typeLabels = {'hardware': 'Хардуер', 'software': 'Софтуер', 'network': 'Мрежа', 'security': 'Сигурност', 'general': 'Общ'};
    let html = '<table><tr><th>ID</th><th>Заглавие</th><th>Категория</th><th>Тип</th><th>Приоритет</th><th>Статус</th><th>Техник</th>';
    if (withActions) html += '<th>Действия</th>';
    html += '</tr>';
    incidents.forEach(inc => {
        const pClass = inc.priority === 'High' ? 'priority-high' : inc.priority === 'Medium' ? 'priority-medium' : 'priority-low';
        const sClass = inc.status === 'Open' ? 'status-open' : inc.status === 'In Progress' ? 'status-inprogress' : 'status-closed';
        html += `<tr>
            <td>${inc.id}</td>
            <td>${inc.title}</td>
            <td>${inc.category}</td>
            <td>${typeLabels[inc.incident_type] || inc.incident_type || '—'}</td>
            <td class="${pClass}">${priorityBg[inc.priority] || inc.priority}</td>
            <td class="${sClass}">${statusBg[inc.status] || inc.status}</td>
            <td>${inc.technician_name || '—'}</td>`;
        if (withActions) {
            html += `<td>
                <button class="btn btn-primary btn-sm" onclick="showIncidentDetail(${inc.id})">Детайли</button>
                <button class="btn btn-success btn-sm" onclick="showAssignForm(${inc.id})">Назначи</button>
                ${inc.status !== 'Closed' ? `<button class="btn btn-success btn-sm" onclick="closeIncident(${inc.id})">Затвори</button>` : ''}
                <button class="btn btn-danger btn-sm" onclick="deleteIncident(${inc.id})">Изтрий</button>
            </td>`;
        }
        html += '</tr>';
    });
    html += '</table>';
    return html;
}

async function exportJSON() {
    try {
        const res = await fetch('/api/export/json?format=string');
        const data = await res.json();
        const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `incidents_${new Date().toISOString().slice(0,10)}.json`;
        a.click();
        URL.revokeObjectURL(url);
    } catch (err) {
        alert('Грешка при експорт: ' + err);
    }
}

async function loadAnalysis() {
    try {
        const res = await fetch('/api/analysis');
        const a = await res.json();
        let html = '<div class="stats-grid">';
        html += `<div class="stat-card"><div class="stat-value">${a.total}</div><div class="stat-label">Общо инциденти</div></div>`;
        html += '</div>';
        html += '<h3>Разпределение по приоритет</h3><table><tr><th>Приоритет</th><th>Брой</th><th>Процент</th></tr>';
        const pBg = {'High':'Висок','Medium':'Среден','Low':'Нисък'};
        Object.entries(a.priority_distribution).forEach(([k, v]) => {
            html += `<tr><td>${pBg[k] || k}</td><td>${v.count}</td><td>${v.percent}%</td></tr>`;
        });
        html += '</table>';
        html += '<h3>Разпределение по статус</h3><table><tr><th>Статус</th><th>Брой</th></tr>';
        const sBg = {'Open':'Отворен','In Progress':'В работа','Closed':'Затворен'};
        Object.entries(a.status_distribution).forEach(([k, v]) => {
            html += `<tr><td>${sBg[k] || k}</td><td>${v}</td></tr>`;
        });
        html += '</table>';
        html += `<h3>Най-честа категория</h3><p>${a.top_category.name} (${a.top_category.count} инцидента)</p>`;
        html += '<h3>Разпределение по категории</h3><table><tr><th>Категория</th><th>Брой</th></tr>';
        Object.entries(a.category_distribution).sort((a,b) => b[1]-a[1]).forEach(([k, v]) => {
            html += `<tr><td>${k}</td><td>${v}</td></tr>`;
        });
        html += '</table>';
        document.getElementById('analysis-content').innerHTML = html;
    } catch (err) {
        console.error('Analysis error:', err);
    }
}

function connectSSE() {
    const evtSource = new EventSource('/api/events');
    evtSource.onmessage = (event) => {
        try {
            const data = JSON.parse(event.data);
            if (data.type === 'ping') return;
            showEventNotification(data);
            loadDashboard();
            loadStatistics();
            loadAnalysis();
        } catch (e) {}
    };
    evtSource.onerror = () => {
        setTimeout(connectSSE, 3000);
    };
}

function showEventNotification(event) {
    const feed = document.getElementById('event-feed');
    const type = event.type || 'unknown';
    let cls = 'created';
    let label = 'СЪБИТИЕ';
    const d = event.data || {};

    if (type === 'on_critical_detected') {
        cls = 'critical';
        label = 'КРИТИЧЕН ИНЦИДЕНТ';
    } else if (type === 'on_priority_changed') {
        cls = 'priority';
        label = 'ПРОМЯНА НА ПРИОРИТЕТ';
    } else if (type === 'on_incident_created') {
        cls = 'created';
        label = 'НОВ ИНЦИДЕНТ';
    } else if (type === 'on_technician_assigned') {
        cls = 'assigned';
        label = 'НАЗНАЧЕН ТЕХНИК';
    }

    let text = `${label}: `;
    if (type === 'on_incident_created') text += `${d.title} (ID: ${d.id}, Приоритет: ${d.priority})`;
    else if (type === 'on_priority_changed') text += `Инцидент ${d.id}: ${d.old_priority} -> ${d.new_priority}`;
    else if (type === 'on_critical_detected') text += `${d.title} (ID: ${d.id})`;
    else if (type === 'on_technician_assigned') text += `Назначен техник ${d.technician_name} за инцидент ${d.incident_id} (${d.title})`;
    else text += JSON.stringify(d);

    const el = document.createElement('div');
    el.className = `event-item ${cls}`;
    el.textContent = text;
    feed.appendChild(el);

    setTimeout(() => { if (el.parentNode) el.remove(); }, 5000);
}
