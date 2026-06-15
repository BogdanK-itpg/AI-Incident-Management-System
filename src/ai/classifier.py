import os
import numpy as np
from typing import List, Optional

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "priority_model.pkl")

class IncidentClassifier:
    _model = None

    def __init__(self):
        self._load_model()

    def _load_model(self):
        if IncidentClassifier._model is not None:
            return
        if os.path.exists(MODEL_PATH):
            try:
                import joblib
                IncidentClassifier._model = joblib.load(MODEL_PATH)
            except Exception:
                IncidentClassifier._model = None

    def _is_model_loaded(self) -> bool:
        return IncidentClassifier._model is not None

    def predict_priority(self, incident) -> str:
        if not self._is_model_loaded():
            return self._fallback_predict(incident.description)
        try:
            text = f"{incident.title} {incident.description}"
            probs = IncidentClassifier._model.predict_proba([text])[0]
            classes = IncidentClassifier._model.classes_
            idx = int(np.argmax(probs))
            confidence = float(probs[idx])
            if confidence >= 0.45:
                return classes[idx]
            return self._fallback_predict(incident.description)
        except Exception:
            return self._fallback_predict(incident.description)

    def predict_proba(self, incident) -> dict:
        if not self._is_model_loaded():
            pred = self._fallback_predict(incident.description)
            return {pred: 0.85}
        try:
            text = f"{incident.title} {incident.description}"
            probs = IncidentClassifier._model.predict_proba([text])[0]
            classes = IncidentClassifier._model.classes_
            return {classes[i]: round(float(probs[i]), 3) for i in range(len(classes))}
        except Exception:
            pred = self._fallback_predict(incident.description)
            return {pred: 0.85}

    def batch_predict(self, incidents: List) -> List[str]:
        return [self.predict_priority(inc) for inc in incidents]

    def _fallback_predict(self, description: str) -> str:
        desc = description.lower()
        high_keywords = ["server", "crash", "down", "critical", "emergency",
            "failure", "outage", "breach", "hack", "attack", "dead", "broken",
            "not working", "unavailable", "сървър", "срив", "не работи", "критичен",
            "авария", "хакер", "пробив", "повреда", "атака", "спиране"]
        medium_keywords = ["slow", "delay", "performance", "lag", "glitch",
            "intermittent", "unstable", "error", "issue", "problem",
            "бавен", "забавяне", "бавна", "проблем", "грешка", "лоша", "лошо",
            "неефективност", "прекъсване", "нестабилен"]

        for kw in high_keywords:
            if kw in desc:
                return "High"
        for kw in medium_keywords:
            if kw in desc:
                return "Medium"
        return "Low"
