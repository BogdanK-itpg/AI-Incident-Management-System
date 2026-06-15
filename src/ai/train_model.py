import os
import json
import joblib
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "priority_model.pkl")

TRAINING_DATA = [
    ("High", "Сървърът не работи, критична авария в системата"),
    ("High", "Server is down and not responding to requests"),
    ("High", "Срив на базата данни, няма достъп до информация"),
    ("High", "Database crash, all services unavailable"),
    ("High", "Критичен пробив в сигурността, хакерска атака"),
    ("High", "Security breach detected, sensitive data compromised"),
    ("High", "Пълна повреда на сървърния хардуер"),
    ("High", "Server hardware failure, emergency maintenance required"),
    ("High", "Мрежова атака, системата е компрометирана"),
    ("High", "Network outage affecting all departments"),
    ("High", "Emergency: critical system failure, data loss imminent"),
    ("High", "Аварийно спиране на продукционния сървър"),
    ("High", "Complete system outage, business critical down"),
    ("High", "Total failure of primary storage array"),
    ("High", "Критична грешка в основния софтуер за плащания"),
    ("High", "Payment system crash, customers cannot transact"),
    ("High", "Security incident: unauthorized access detected"),
    ("High", "Хакерска атака, данните са откраднати"),
    ("High", "Server breach, immediate action required"),
    ("High", "Critical vulnerability exploited in production"),

    ("Medium", "Бавна работа на мрежата, забавяне на комуникацията"),
    ("Medium", "Network performance issues, slow connectivity"),
    ("Medium", "Проблем с достъпа до имейл системата"),
    ("Medium", "Email system intermittent connectivity issues"),
    ("Medium", "Софтуерната система дава грешка при запис"),
    ("Medium", "Software application throws errors on save"),
    ("Medium", "Лоша производителност на вътрешния портал"),
    ("Medium", "Internal portal performance degradation"),
    ("Medium", "Проблем с принтера, не отпечатва документи"),
    ("Medium", "Printer not working, driver issues detected"),
    ("Medium", "Intermittent connection drops on VPN"),
    ("Medium", "VPN connection unstable, frequent disconnects"),
    ("Medium", "Забавяне при зареждане на уеб приложението"),
    ("Medium", "Web application loading slowly, high latency"),
    ("Medium", "Application error when generating reports"),
    ("Medium", "Грешка при генериране на месечните отчети"),
    ("Medium", "Performance issue with database queries"),
    ("Medium", "Бавни заявки към базата данни, забавяне"),
    ("Medium", "Software glitch causing minor data inconsistency"),
    ("Medium", "Проблем с лиценза на антивирусния софтуер"),

    ("Low", "Заявка за нов потребителски акаунт"),
    ("Low", "New user account creation request"),
    ("Low", "Инсталиране на Microsoft Office на нов компютър"),
    ("Low", "Install Microsoft Office on new workstation"),
    ("Low", "Заявка за допълнителен монитор"),
    ("Low", "Request for additional monitor for workstation"),
    ("Low", "Reset password for domain user account"),
    ("Low", "Забравена парола за потребителски акаунт"),
    ("Low", "Software update request for application"),
    ("Low", "Заявка за ъпдейт на софтуера"),
    ("Low", "Access request to shared network folder"),
    ("Low", "Заявка за достъп до споделена папка"),
    ("Low", "Install browser extension for internal tool"),
    ("Low", "Инсталиране на разширение за браузъра"),
    ("Low", "Question about software feature usage"),
    ("Low", "Въпрос относно използването на софтуера"),
    ("Low", "Request for documentation on system usage"),
    ("Low", "Заявка за документация за системата"),
    ("Low", "Change user permissions in internal system"),
    ("Low", "Промяна на потребителски права в системата"),
    ("High", "производствен сървър спря аварийно критично"),
    ("High", "данните са загубени срив на хард диска"),
    ("High", "спиране на тока сървърната стая без охлаждане"),
    ("Medium", "екранът трепти нестабилно изображение проблем"),
    ("Medium", "клавиатурата не реагира USB портът е дефектен"),
    ("Medium", "мишката не работи трудно се движи курсора"),
    ("Medium", "операционната система се рестартира постоянно"),
    ("Medium", "интернет връзката прекъсва често нестабилна"),
    ("Medium", "батерията на лаптопа не издържа повече от час"),
    ("Medium", "софтуерът дава грешка записването е невъзможно"),
    ("Medium", "свързването към VPN постоянно се прекъсва"),
    ("Low", "заявка за инсталиране на нов софтуерен пакет"),
    ("Low", "нуждая се от помощ за настройка на имейла"),
    ("Low", "искам достъп до споделената директория на отдела"),
    ("Low", "трябва да създам нов профил за стажанта"),
    ("Low", "заявка за ъпгрейд на паметта на работната станция"),
    ("Low", "въпрос относно функционалностите на програмата"),
    ("Low", "искам ръководство за работа със системата"),
    ("Low", "заявка за смяна на паролата на потребителя"),
    ("Low", "нужно е да се добави нов потребител към групата"),
    ("Low", "заявка за инсталиране на принтер драйвери"),
]

def train():
    texts = [item[1] for item in TRAINING_DATA]
    labels = [item[0] for item in TRAINING_DATA]

    pipeline = Pipeline([
        ('tfidf', TfidfVectorizer(
            max_features=2000,
            ngram_range=(1, 3),
            sublinear_tf=True,
            analyzer='char_wb'
        )),
        ('clf', LogisticRegression(
            C=2.0,
            max_iter=1000,
            solver='lbfgs',
            class_weight='balanced'
        ))
    ])

    X_train, X_test, y_train, y_test = train_test_split(
        texts, labels, test_size=0.15, random_state=42
    )

    pipeline.fit(X_train, y_train)

    y_pred = pipeline.predict(X_test)
    report = classification_report(y_test, y_pred, zero_division=0)

    joblib.dump(pipeline, MODEL_PATH)

    return pipeline, report

if __name__ == '__main__':
    model, report = train()
    print("Model trained and saved to:", MODEL_PATH)
    print("\nClassification Report:")
    print(report)
