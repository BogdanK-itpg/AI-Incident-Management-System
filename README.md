# AI Система за управление на инциденти

**Проект по Обектно-ориентирано програмиране (ООП)**

**Ученик:** Кристиан Юлианов Айков  
**Клас:** 11В  
**Учебна година:** 2025/2026

---

## 1. Идея на проекта

Системата представлява интелигентна платформа за управление на ИТ инциденти.
Нейната основна цел е да автоматизира процеса по регистриране, класифициране,
приоритизиране и назначаване на технически специалисти за разрешаване на проблеми.

Потребителите могат да създават инциденти чрез **уеб интерфейс** или **чатбот с
естествен език**. Системата използва **AI класификатор** (ML модел + keyword
fallback) за автоматично определяне на приоритет и автоматично назначаване на
техник за високоприоритетни инциденти.

### Основни функционалности

- **Уеб интерфейс** (Flask + HTML/CSS/JS) – табло, CRUD инциденти, техници,
  статистика, анализ
- **CLI чатбот** – команден интерфейс на български език с NLU разпознаване
- **ML класификация** – TF-IDF + LogisticRegression за приоритет (High/Medium/Low)
- **Event система** – publish-subscribe модел с real-time SSE нотификации
- **SQLite база данни** – локално съхранение на инциденти, техници, история
- **JSON импорт/експорт** – пренос на данни между инсталации
- **Статистика и анализ** – разпределение по приоритет, статус, категория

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

## 2. Структура на проекта

```
AI-Incident-Management-System/
├── docs/
│   ├── OOP.md                  # ООП документация
│   └── Week2_Plan.md           # План за втора седмица
├── src/
│   ├── main.py                 # Точка на влизане – CLI чатбот
│   ├── db.py                   # SQLite връзка и базови операции
│   ├── schema.sql              # DB schema
│   ├── intents.json            # NLU интенции за чатбота
│   ├── seed_data.py            # Примерни данни
│   ├── test_chatbot.py         # Тестове
│   │
│   ├── ai/
│   │   ├── __init__.py
│   │   ├── classifier.py       # IncidentClassifier – ML + keyword класификация
│   │   └── priority_model.pkl  # Pre-trained ML модел
│   │
│   ├── core/
│   │   ├── __init__.py
│   │   └── event_manager.py    # EventManager + PriorityAwareCallback (Observer)
│   │
│   ├── models/
│   │   ├── __init__.py
│   │   ├── incident.py         # Incident + подкласове + factory
│   │   └── technician.py       # Technician модел
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   ├── database_service.py # DatabaseService – CRUD + factory
│   │   ├── incident_service.py # Бизнес логика за инциденти
│   │   ├── incident_manager.py # IncidentManager – алтернативен service слой
│   │   ├── technician_service.py # Бизнес логика за техници
│   │   ├── statistics_service.py # Статистика
│   │   └── file_service.py     # JSON import/export
│   │
│   ├── chatbot/
│   │   ├── __init__.py
│   │   ├── chatbot.py          # parse_and_handle() – входна точка
│   │   ├── nlu.py              # Pattern-matching NLU парсър
│   │   └── router.py           # Маршрутизация към услуги
│   │
│   └── web_app/
│       ├── app.py              # Flask уеб сървър + REST API
│       ├── templates/
│       │   └── index.html      # Уеб интерфейс (HTML)
│       └── static/
│           ├── script.js       # Клиентска логика (JS)
│           └── style.css       # Стилове (CSS)
├── .gitignore
└── README.md
```

---

## 3. Инсталация и стартиране

### Инсталация на зависимостите

```bash
pip install flask scikit-learn pandas joblib
```

### Стартиране на уеб приложението (препоръчвано)

```bash
cd src/web_app
py -3 app.py
```

Отворете `http://127.0.0.1:5000`

### Стартиране на CLI чатбота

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

## 4. Как работи системата

### 4.1. Създаване на инцидент

1. Потребителят въвежда заглавие, описание, категория и (опционално) приоритет
   през уеб формата или чрез чатбот команда.
2. Factory функцията `create_incident_from_category()` създава правилния подклас
   (`HardwareIncident`, `SoftwareIncident`, `NetworkIncident`, `SecurityIncident`
   или базов `Incident`) според категорията.
3. Ако не е зададен ръчен приоритет, `IncidentClassifier.predict_priority()`
   анализира описанието – първо опитва ML модел, при неуспех използва keyword
   fallback (ключови думи като "crash" → High, "slow" → Medium).
4. Инцидентът се записва в SQLite базата.
5. EventManager-ът изстрелва събитие `on_incident_created`.
6. Priority-aware observer (абониран за "High" приоритет) автоматично назначава
   най-свободния техник чрез `get_least_busy_technician()`.
7. Ако приоритетът е High, се изстрелва и `on_critical_detected` събитие.
8. Уеб клиентът получава SSE нотификация и презарежда таблото.

### 4.2. Класификация на приоритет

```
IncidentClassifier
    ├── _load_model() → опитва joblib.load(priority_model.pkl)
    ├── predict_priority(incident)
    │   ├── Ако моделът е зареден и confidence ≥ 45% → връща резултат от ML
    │   └── Иначе → _fallback_predict(description)
    │       ├── Ако съдържа "crash", "срив", "авария"... → "High"
    │       ├── Ако съдържа "slow", "бавен", "проблем"... → "Medium"
    │       └── Иначе → "Low"
```

### 4.3. Наблюдатели (Observer Pattern)

```
EventManager (издател)
    ├── subscribe("on_incident_created", callback)
    ├── subscribe_with_priority("on_incident_created", callback, "High")
    │   → PriorityAwareCallback проверява data.priority преди да извика callback
    └── trigger("on_incident_created", {"priority": "High", ...})
        ├── Извиква всички обикновени callback-ове
        └── Извиква само PriorityAwareCallback с priority="High"
```

### 4.4. Автоматично назначаване на техник

Когато инцидент с приоритет "High" бъде създаден:
1. `get_least_busy_technician()` преброява активните (non-Closed) инциденти на
   всеки техник.
2. Избира техника с най-малко активни задачи.
3. Актуализира `assigned_technician` и сменя статуса на "In Progress".

---

## 5. Класове в проекта

### 5.1. Модели (models/)

```
Incident (базов клас)
    ├── id: int
    ├── title: str
    ├── description: str
    ├── category: str
    ├── created_at: datetime
    ├── status: str (Open / In Progress / Closed)
    ├── priority: str (Low / Medium / High)
    ├── assigned_technician: Optional[int]
    │
    ├── update_status(new_status)
    ├── assign_technician(technician_id)
    ├── close_incident()
    ├── extra_info() → dict
    └── to_dict() → dict
    │
    ├── HardwareIncident(Incident)      – категория "Хардуер"
    │   └── warranty_status: str
    │
    ├── SoftwareIncident(Incident)      – категория "Софтуер"
    │   └── software_version: str
    │
    ├── NetworkIncident(Incident)       – категория "Мрежа"
    │   └── affected_devices: int
    │
    └── SecurityIncident(Incident)      – категория "Сигурност"
        └── data_sensitivity: str
        +  автоматично вдига приоритет от Low на Medium

Technician
    ├── id: int
    ├── name: str
    ├── department: str
    ├── active_tasks: List[int]
    │
    ├── take_incident(incident_id)
    ├── finish_task(incident_id)
    ├── get_task_count() → int
    └── to_dict() → dict
```

### 5.2. Услуги (services/)

```
DatabaseService
    ├── insert_incident(incident) → int
    ├── update_incident(id, updates) → bool
    ├── delete_incident(id) → bool
    ├── select_incident(id) → Incident
    ├── select_all_incidents() → List[Incident]     (сортирани по приоритет)
    ├── select_incidents_by_filter(func) → List[Incident]
    ├── get_least_busy_technician() → Technician | None
    ├── insert_technician(technician) → int
    ├── select_technician(id) → Technician
    ├── select_all_technicians() → List[Technician]
    ├── add_history(incident_id, action, details)
    └── get_history(incident_id) → List[dict]

IncidentManager
    ├── create_incident(incident) → int
    ├── delete_incident(incident_id) → bool
    ├── get_all() → List[Incident]
    ├── get_by_id(incident_id) → Incident | None
    ├── filter_by_priority(priority) → List[Incident]
    ├── filter_by_status(status) → List[Incident]
    ├── filter_by_category(category) → List[Incident]
    └── get_statistics() → dict
```

### 5.3. Ядро (core/)

```
EventManager (издател в Observer pattern-а)
    ├── subscribe(event, callback)
    ├── subscribe_with_priority(event, callback, priority)
    ├── unsubscribe(event, callback)
    ├── trigger(event, data)
    ├── get_subscriptions(event) → List
    ├── clear_event(event)
    ├── clear_all()
    └── list_events() → List[str]

PriorityAwareCallback (обвивка за приоритетно филтриране)
    ├── callback: Callable
    ├── priority: str | None
    ├── should_trigger(data) → bool
    └── __call__(data)
```

### 5.4. AI (ai/)

```
IncidentClassifier (Singleton чрез клас-атрибут _model)
    ├── predict_priority(incident) → str
    ├── predict_proba(incident) → dict
    ├── batch_predict(incidents) → List[str]
    └── _fallback_predict(description) → str
```

### 5.5. Чатбот (chatbot/)

```
parse_and_handle(user_input) → str          # chatbot.py
parse_input(user_input) → (intent, params)  # nlu.py
handle_intent(intent, params) → str         # router.py
```

### 5.6. Уеб приложение (web_app/)

```
Flask app (app.py)
    GET  /                          → index.html
    GET  /api/incidents             → JSON списък (сортиран по приоритет)
    POST /api/incidents             → създаване
    GET  /api/incidents/<id>        → детайли
    DELETE /api/incidents/<id>      → изтриване
    POST /api/incidents/<id>/close  → затваряне
    POST /api/incidents/<id>/assign → назначаване на техник
    PUT  /api/incidents/<id>/status → обновяване на статус
    GET  /api/technicians           → JSON списък техници
    POST /api/technicians           → добавяне на техник
    GET  /api/statistics            → статистика
    GET  /api/history               → история
    GET  /api/events                → SSE (Server-Sent Events) поток
    GET  /api/analysis              → анализ
    GET  /api/export/json           → JSON експорт
    POST /api/import/json           → JSON импорт
```

---

## 6. Обектно-ориентирани принципи (ООП)

### 6.1. Наследяване (Inheritance)

Използва се в `models/incident.py`:

```
Incident (базов клас)
    ├── HardwareIncident   – добавя warranty_status
    ├── SoftwareIncident   – добавя software_version
    ├── NetworkIncident    – добавя affected_devices
    └── SecurityIncident   – добавя data_sensitivity + override на приоритет
```

Всеки подклас наследява общите полета (id, title, description, статус, приоритет)
и методи (update_status, assign_technician, close_incident, to_dict), като някои
ги преопределят (override) – например SecurityIncident винаги вдига минималния
приоритет на Medium, а HardwareIncident променя assign_technician.

### 6.2. Енкапсулация (Encapsulation)

- Приватни атрибути с `_` префикс: `_subscriptions`, `_db`, `_classifier`,
  `_events`, `_model`, `_global_db`, `_history`.
- Публични методи предоставят достъп (get_all, create_incident, trigger, subscribe).
- Вътрешните детайли на `EventManager` (как се съхраняват callback-ове) са
  скрити зад публичния му интерфейс.
- `DatabaseService` скрива SQLite имплементацията зад методи като
  `insert_incident`, `select_all_incidents`.

### 6.3. Полиморфизъм (Polymorphism)

- Методът `to_dict()` се държи различно според типа инцидент:
  - `Incident.to_dict()` → `{..., "incident_type": "general", ...}`
  - `HardwareIncident.to_dict()` → `{..., "incident_type": "hardware", "warranty_status": "active", ...}`
  - `SecurityIncident.to_dict()` → `{..., "incident_type": "security", "data_sensitivity": "high", ...}`
- Методът `extra_info()` е абстрактен по същество – всеки подклас връща
  различни данни, но се извиква еднакво от `to_dict()`.
- `create_incident_from_category()` (Factory) демонстрира полиморфизъм чрез
  връщане на различни подкласове, които се използват еднакво от caller-а.

### 6.4. Абстракция (Abstraction)

- **Factory pattern**: `create_incident_from_category()` абстрахира създаването
  на инцидент – caller-ът не знае кой подклас ще бъде инстанциран.
- **Observer pattern**: `EventManager` абстрахира комуникацията между
  компонентите – създателите на инциденти не знаят кои наблюдатели слушат.
- **Service layer**: `DatabaseService` абстрахира базата данни – бизнес логиката
  не работи директно със SQLite.
- **AI abstraction**: `IncidentClassifier` абстрахира класификацията – caller-ът
  не знае дали се използва ML модел или keyword fallback.

### 6.5. Single Responsibility Principle (SRP)

Всеки клас има една основна отговорност:
- `Incident` – представя данните и поведението на инцидент
- `Technician` – представя техник
- `EventManager` – управлява събития (publish-subscribe)
- `DatabaseService` – комуникира с базата данни
- `IncidentClassifier` – класифицира приоритет
- `IncidentManager` – бизнес логика за инциденти

### 6.6. Open/Closed Principle (OCP)

Системата е отворена за разширение, но затворена за модификация:
- Нови типове инциденти могат да се добавят чрез наследяване на `Incident`,
  без да се променя съществуващият код.
- Нови наблюдатели могат да се добавят чрез `event_manager.subscribe()`,
  без да се променя `EventManager`.
- Нови филтри могат да се добавят във фронтенда без промяна на backend API-то.

### 6.7. Dependency Injection

- `IncidentManager` получава зависимостите си (`db_service`, `classifier`,
  `event_manager`) чрез конструктора (Dependency Injection).
- `DatabaseService` и `EventManager` се инжектират в `IncidentManager`,
  което прави кода тестваем и гъвкав.

### 6.8. Singleton (чрез клас-атрибут)

`IncidentClassifier._model` е споделен между всички инстанции – моделът се
зарежда веднъж и се преизползва.

### 6.9. Factory Method

`create_incident_from_category(category, ...)` в `models/incident.py` е factory,
който връща конкретния подклас според категорията.

### 6.10. Publisher-Subscriber (Observer)

`EventManager` имплементира publish-subscribe вариант на Observer pattern-а:
- `subscribe()` / `subscribe_with_priority()` – абониране
- `trigger()` – публикуване
- `unsubscribe()` – отписване

---

## 7. Употреба

### Уеб интерфейс

| Секция | Описание |
|--------|----------|
| **Табло** | Преглед на статистика и последни инциденти |
| **Инциденти** | Списък, филтриране, детайли, затваряне, назначаване |
| **Създай инцидент** | Нов инцидент с AI класификация или ръчен приоритет |
| **Техници** | Списък и добавяне на техници |
| **Файлове** | Експорт/импорт на JSON |
| **Статистика** | Статистика + история на действията |
| **Анализ** | Разпределение по приоритет/статус/категория с проценти |

### CLI чатбот (примери)

```bash
създай инцидент Срив на сървъра описание Сървърът не работи категория Хардуер
създай инцидент Бавна мрежа описание Мрежата е бавна категория Мрежа приоритет висок
покажи инциденти
покажи инциденти с приоритет висок
затвори инцидент 1
назначи техник 1 за инцидент 1
покажи статистика
помощ
изход
```

---

## 8. Обобщение на ООП принципите

| Принцип | Къде се прилага |
|---------|-----------------|
| **Наследяване** | Incident → HardwareIncident, SoftwareIncident, NetworkIncident, SecurityIncident |
| **Енкапсулация** | Приватни атрибути (_subscriptions, _db, _model) с публични методи |
| **Полиморфизъм** | to_dict(), extra_info(), assign_technician() в подкласовете |
| **Абстракция** | Factory, Observer, Service layer, AI classifier |
| **SRP** | Всеки клас има една отговорност |
| **OCP** | Нови типове чрез наследяване, нови observers чрез subscribe |
| **Dependency Injection** | IncidentManager получава зависимости чрез конструктор |
| **Factory Method** | create_incident_from_category() |
| **Observer (Publish/Subscribe)** | EventManager + PriorityAwareCallback |
