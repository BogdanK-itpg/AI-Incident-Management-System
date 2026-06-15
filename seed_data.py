import sys, os
sys.stdout = open(sys.stdout.fileno(), mode='w', encoding='utf-8', buffering=1)
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))
from services.database_service import DatabaseService
from models.incident import Incident
from ai.classifier import IncidentClassifier

db = DatabaseService()
classifier = IncidentClassifier()

sample_incidents = [
    ("Срив на сървъра", "Продукционният сървър е спрял, няма достъп до системата", "Хардуер"),
    ("Бавна мрежа", "Мрежата работи бавно, потребителите се оплакват от забавяне", "Мрежа"),
    ("Нов потребителски акаунт", "Трябва да се създаде нов акаунт за новия стажант", "Друго"),
    ("Пробив в сигурността", "Открит е неоторизиран достъп до системата, има хакерска атака", "Сигурност"),
    ("Проблем с принтера", "Принтерът не отпечатва, дава грешка при печат", "Хардуер"),
    ("Критична база данни", "Базата данни е срината, данните не са достъпни критично", "Софтуер"),
    ("Заявка за софтуер", "Моля да инсталирате Microsoft Office на новия компютър", "Софтуер"),
    ("Проблем с имейл", "Имейл системата е нестабилна, често прекъсва връзката", "Мрежа"),
    ("Смяна на парола", "Забравена парола за потребителски акаунт, нужна е смяна", "Друго"),
    ("Повреда на хард диск", "Хард дискът е повреден, има риск от загуба на данни", "Хардуер"),
    ("VPN проблем", "VPN връзката постоянно се прекъсва, нестабилна е", "Мрежа"),
    ("Заявка за достъп", "Нужен е достъп до споделената директория на отдел Продажби", "Друго"),
]

print(f"Зареждане на {len(sample_incidents)} примерни инцидента...")
for title, description, category in sample_incidents:
    inc = Incident(id=None, title=title, description=description, category=category, status="Open", priority="Low")
    inc.priority = classifier.predict_priority(inc)
    inc_id = db.insert_incident(inc)
    print(f"  Създаден: {title} -> приоритет: {inc.priority} (ID: {inc_id})")

total = db.count_incidents()
print(f"\nОбщо инциденти в базата: {total}")
print("Готово! Рестартирайте уеб приложението за да видите данните.")
