"""EventManager - Core Event System for AI Incident Management System.

This module provides a reusable event dispatcher system that supports:
- Subscribing to events with callbacks
- Priority-aware subscriptions (callbacks filtered by incident priority)
- Triggering events with data payloads
- Multiple listeners per event
"""

from typing import Callable, Dict, List, Any, Optional, Union


class PriorityAwareCallback:
    """Wrapper for callbacks that should only trigger for specific priority levels."""

    def __init__(self, callback: Callable[[Any], None], priority: Optional[str] = None):
        self.callback = callback
        self.priority = priority

    def should_trigger(self, data: Any) -> bool:
        if self.priority is None:
            return True
        if isinstance(data, dict):
            return data.get("priority") == self.priority
        return False

    def __call__(self, data: Any) -> None:
        self.callback(data)

    def __eq__(self, other):
        if isinstance(other, PriorityAwareCallback):
            return self.callback is other.callback and self.priority == other.priority
        if callable(other):
            return self.callback is other
        return NotImplemented


class EventManager:
    """Event manager for publish-subscribe pattern implementation.

    Provides methods to subscribe to events and trigger events with data.
    Multiple callbacks can be registered for the same event name.
    Supports priority-aware subscriptions that only fire for matching priority.

    Usage:
        event_manager = EventManager()
        event_manager.subscribe('on_incident_created', callback_function)
        event_manager.subscribe_with_priority('on_incident_created', high_priority_callback, 'High')
        event_manager.trigger('on_incident_created', {'id': 1, 'title': 'Test', 'priority': 'High'})
    """

    def __init__(self):
        """Initialize the event manager with an empty subscriptions dictionary."""
        self._subscriptions: Dict[str, List[Union[Callable, PriorityAwareCallback]]] = {}

    def subscribe(self, event_name: str, callback: Callable[[Any], None]) -> None:
        """Subscribe to an event with a callback function.

        Args:
            event_name: Name of the event to subscribe to
            callback: Function to call when the event is triggered
        """
        if event_name not in self._subscriptions:
            self._subscriptions[event_name] = []
        self._subscriptions[event_name].append(callback)

    def subscribe_with_priority(self, event_name: str, callback: Callable[[Any], None], priority: str) -> None:
        """Subscribe to an event with a priority filter.

        The callback will only be triggered when the event data matches the
        specified priority level.

        Args:
            event_name: Name of the event to subscribe to
            callback: Function to call when the event is triggered
            priority: Priority level to filter ('Low', 'Medium', 'High')
        """
        if event_name not in self._subscriptions:
            self._subscriptions[event_name] = []
        self._subscriptions[event_name].append(PriorityAwareCallback(callback, priority))

    def unsubscribe(self, event_name: str, callback: Callable[[Any], None]) -> None:
        """Unsubscribe a callback from an event.

        Args:
            event_name: Name of the event to unsubscribe from
            callback: Callback function to remove
        """
        if event_name in self._subscriptions:
            self._subscriptions[event_name] = [
                sub for sub in self._subscriptions[event_name]
                if not (sub == callback)
            ]

    def trigger(self, event_name: str, data: Any = None) -> None:
        """Trigger an event, calling all subscribed callbacks with the provided data.

        Priority-aware callbacks are only invoked if their priority filter matches
        the data's priority field.

        Args:
            event_name: Name of the event to trigger
            data: Optional data to pass to the callback functions
        """
        if event_name in self._subscriptions:
            for sub in self._subscriptions[event_name]:
                try:
                    if isinstance(sub, PriorityAwareCallback):
                        if sub.should_trigger(data):
                            sub(data)
                    else:
                        sub(data)
                except Exception as e:
                    print(f"[EVENT ERROR] Error in callback for '{event_name}': {e}")

    def get_subscriptions(self, event_name: str) -> List[Union[Callable, PriorityAwareCallback]]:
        """Get all callbacks subscribed to an event.

        Args:
            event_name: Name of the event

        Returns:
            List of callback functions (including priority-aware wrappers)
        """
        return self._subscriptions.get(event_name, [])

    def clear_event(self, event_name: str) -> None:
        """Clear all subscriptions for a specific event.

        Args:
            event_name: Name of the event to clear
        """
        if event_name in self._subscriptions:
            del self._subscriptions[event_name]

    def clear_all(self) -> None:
        """Clear all event subscriptions."""
        self._subscriptions.clear()

    def list_events(self) -> List[str]:
        """List all registered event names.

        Returns:
            List of event names that have subscribers
        """
        return list(self._subscriptions.keys())