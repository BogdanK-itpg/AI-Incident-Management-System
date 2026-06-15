"""Incident model with inheritance hierarchy for AI Incident Management System."""

from datetime import datetime
from typing import Optional, Dict, Any


class Incident:
    """Base class for all incidents.

    Attributes:
        id: Unique identifier for the incident
        title: Short title of the incident
        description: Detailed description of the incident
        category: Category of the incident
        created_at: Timestamp when the incident was created
        status: Current status ('Open', 'In Progress', 'Closed')
        priority: Priority level ('Low', 'Medium', 'High')
        assigned_technician: ID of the assigned technician
    """

    incident_type = "general"

    def __init__(
        self,
        id: int,
        title: str,
        description: str,
        category: str,
        created_at: Optional[datetime] = None,
        status: str = "Open",
        priority: str = "Low",
        assigned_technician: Optional[int] = None
    ):
        self.id = id
        self.title = title
        self.description = description
        self.category = category
        self.created_at = created_at or datetime.now()
        self.status = status
        self.priority = priority
        self.assigned_technician = assigned_technician

    def update_status(self, new_status: str) -> None:
        valid_statuses = ["Open", "In Progress", "Closed"]
        if new_status not in valid_statuses:
            raise ValueError(f"Invalid status. Must be one of: {valid_statuses}")
        self.status = new_status

    def assign_technician(self, technician_id: int) -> None:
        self.assigned_technician = technician_id
        if self.status == "Open":
            self.status = "In Progress"

    def close_incident(self) -> None:
        self.status = "Closed"

    def extra_info(self) -> Dict[str, Any]:
        return {}

    def to_dict(self) -> dict:
        created = self.created_at
        if hasattr(created, 'isoformat'):
            created = created.isoformat()
        base = {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "category": self.category,
            "created_at": str(created) if created else None,
            "status": self.status,
            "priority": self.priority,
            "assigned_technician": self.assigned_technician,
            "incident_type": self.incident_type
        }
        base.update(self.extra_info())
        return base

    def __repr__(self) -> str:
        return f"{type(self).__name__}(id={self.id}, title='{self.title}', status='{self.status}', priority='{self.priority}')"


class HardwareIncident(Incident):
    """Hardware-related incident with warranty tracking."""

    incident_type = "hardware"

    def __init__(self, *args, warranty_status: str = "unknown", **kwargs):
        super().__init__(*args, **kwargs)
        self.warranty_status = warranty_status

    def assign_technician(self, technician_id: int) -> None:
        super().assign_technician(technician_id)
        if self.status == "Open":
            self.status = "In Progress"

    def extra_info(self) -> Dict[str, Any]:
        return {"warranty_status": self.warranty_status}


class SoftwareIncident(Incident):
    """Software-related incident with version tracking."""

    incident_type = "software"

    def __init__(self, *args, software_version: str = "unknown", **kwargs):
        super().__init__(*args, **kwargs)
        self.software_version = software_version

    def update_status(self, new_status: str) -> None:
        super().update_status(new_status)
        if new_status == "In Progress":
            pass

    def extra_info(self) -> Dict[str, Any]:
        return {"software_version": self.software_version}


class NetworkIncident(Incident):
    """Network-related incident with affected devices count."""

    incident_type = "network"

    def __init__(self, *args, affected_devices: int = 0, **kwargs):
        super().__init__(*args, **kwargs)
        self.affected_devices = affected_devices

    def extra_info(self) -> Dict[str, Any]:
        return {"affected_devices": self.affected_devices}


class SecurityIncident(Incident):
    """Security-related incident with data sensitivity and auto-escalation."""

    incident_type = "security"

    def __init__(self, *args, data_sensitivity: str = "low", **kwargs):
        super().__init__(*args, **kwargs)
        self.data_sensitivity = data_sensitivity
        if self.priority == "Low":
            self.priority = "Medium"

    def assign_technician(self, technician_id: int) -> None:
        super().assign_technician(technician_id)

    def extra_info(self) -> Dict[str, Any]:
        return {"data_sensitivity": self.data_sensitivity}


CATEGORY_SUBCLASS_MAP = {
    "Хардуер": HardwareIncident,
    "Софтуер": SoftwareIncident,
    "Мрежа": NetworkIncident,
    "Сигурност": SecurityIncident,
}


def create_incident_from_category(
    id: int,
    title: str,
    description: str,
    category: str,
    **kwargs
) -> Incident:
    """Factory: creates the right Incident subclass based on category."""
    cls = CATEGORY_SUBCLASS_MAP.get(category, Incident)
    return cls(id=id, title=title, description=description, category=category, **kwargs)
