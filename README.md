# AI Incident Management System

AI-powered **Web + CLI** система за управление на IT инциденти с автоматична приоритизация чрез Machine Learning (TF-IDF + LogisticRegression). Поддържа български и английски език.

---

## Sprint 4 — Финализиран проект

### Функционалности

- **Уеб интерфейс** (Flask + HTML/CSS/JS) — табло, CRUD инциденти, техници, статистика, анализ
- **CLI чатбот** — командeн интерфейс на български език с NLU разпознаване
- **ML класификация** — TF-IDF + LogisticRegression за приоритет (High/Medium/Low)
- **Event система** — publish-subscribe модел с real-time SSE нотификации
- **SQLite база данни** — локално съхранение на инциденти, техници, история
- **JSON импорт/експорт** — пренос на данни между инсталации
- **Статистика и анализ** — разпределение по приоритет, статус, категория

### Технически стек

| Компонент | Технология |
|-----------|-----------|
| Backend | Python 3 + Flask |
| Frontend | HTML5 + CSS3 + Vanilla JS |
| ML модел | scikit-learn (TfidfVectorizer + LogisticRegression) |
| База данни | SQLite (persistence layer) |
| Събития | EventManager (publish-subscribe) |
| Нотификации | Server-Sent Events (SSE) |

---

## Структура на проекта

```
AI-Incident-Management-System/
├── seed_data.py              # Примерни данни за демонстрация
├── src/
│   ├── main.py               # CLI чатбот (entry point)
│   ├── db.py                 # SQLite connection wrapper
│   ├── schema.sql            # DB schema
│   ├── intents.json          # NLU intent patterns
│   ├── ai/
│   │   ├── classifier.py     # ML classifier with fallback
│   │   ├── train_model.py    # Training script
│   │   └── priority_model.pkl# Trained model
│   ├── chatbot/
│   │   ├── chatbot.py        # Chatbot facade
│   │   ├── nlu.py            # NLU parsing
│   │   └── router.py         # Intent routing
│   ├── core/
│   │   └── event_manager.py  # Event system (publish-subscribe)
│   ├── models/
│   │   ├── incident.py       # Incident class
│   │   └── technician.py     # Technician class
│   ├── services/
│   │   ├── incident_service.py   # Incident CRUD
│   │   ├── technician_service.py # Technician CRUD
│   │   ├── statistics_service.py # Statistics
│   │   ├── database_service.py   # DB operations
│   │   ├── incident_manager.py   # Business logic
│   │   └── file_service.py       # JSON import/export
│   └── web_app/
│       ├── app.py            # Flask application
│       ├── templates/
│       │   └── index.html    # Web UI
│       └── static/
│           ├── style.css     # Styles
│           └── script.js     # Client logic
```

---

## Инсталация

```bash
pip install flask scikit-learn pandas joblib
```

## Стартиране

### Уеб приложение (препоръчвано)

```bash
cd src/web_app
py -3 app.py
```

Отворете `http://127.0.0.1:5000`

### CLI чатбот

```bash
cd src
py -3 main.py
```

### Зареждане на примерни данни

```bash
# Докато уеб приложението НЕ работи
py -3 seed_data.py
# След това стартирайте уеб приложението
```

---

## Употреба (уеб интерфейс)

| Секция | Описание |
|--------|----------|
| **Табло** | Преглед на статистика и последни инциденти |
| **Инциденти** | Списък, филтриране, детайли, затваряне, назначаване |
| **Създай инцидент** | Нов инцидент с автоматична ML класификация |
| **Техници** | Списък и добавяне на техници |
| **Файлове** | Експорт/импорт на JSON |
| **Статистика** | Статистика + история на действията |
| **Анализ** | Разпределение по приоритет/статус/категория с проценти |

## Употреба (CLI чатбот)

```bash
създай инцидент Срив на сървъра описание Сървърът не работи категория Хардуер
покажи инциденти
покажи инциденти с приоритет висок
затвори инцидент 1
назначи техник 1 за инцидент 1
покажи статистика
помощ
изход
```

---

## Sprint 1 — Основи + Функционалности

- CLI чатбот с NLU разпознаване на интенции
- SQLite база данни (incidents, technicians, history)
- CRUD операции за инциденти и техници
- Работа с файлове (schema.sql, intents.json)

## Sprint 2 — ООП + Събития + Callback-и

- **Класове:** `Incident`, `Technician`, `EventManager`, `IncidentClassifier`, `DatabaseService`
- **Event система:** Publish-subscribe модел с `subscribe()` / `trigger()`
- **Callback-и:** `on_incident_created`, `on_priority_changed`, `on_critical_detected`
- **Първична логика:** AI класификация, CRUD, назначаване на техници, статистика

## Sprint 3 — AI + Данни + БД + Файлове + Анализ

- **ML модел:** scikit-learn TF-IDF + LogisticRegression (85% точност)
- **SQLite база данни:** Пълна интеграция с persistence layer
- **JSON файлове:** Експорт/импорт на инциденти
- **Анализ с Python:** Разпределение по приоритет/статус/категория с проценти

## Sprint 4 — Финализиране

- Работещ проект с два интерфейса (Web + CLI)
- ML модел с confidence threshold и fallback класификация
- Toast нотификации за потребителски действия
- Seed data скрипт за демонстрация
- Документация и презентация

---

## Презентация (outline)

1. **Въведение** — какво представлява системата
2. **Архитектура** — Python + Flask + SQLite + scikit-learn
3. **Класове (ООП)** — Incident, Technician, EventManager, IncidentClassifier
4. **Event система** — publish-subscribe, callback-и, SSE нотификации
5. **ML модел** — TF-IDF + LogisticRegression, training data, fallback
6. **Уеб интерфейс** — табло, CRUD, статистика, анализ
7. **Демонстрация** — създаване на инцидент, класификация, нотификации
8. **Заключение** — какво е научено, възможни подобрения
