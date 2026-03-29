"""
audit_logger.py
Logs every agent decision with inputs, outputs, formulas, and data sources.
Provides explainability for the "How was this calculated?" UI panel.
"""

import json
import time
from datetime import datetime
from typing import Any


class AuditLogger:
    """In-memory audit trail. Entries stored as a list of dicts."""

    def __init__(self):
        self.entries: list[dict] = []

    def log(
        self,
        agent_name: str,
        action: str,
        input_data: Any,
        output_data: Any,
        formula: str = "",
        data_source: str = "",
        extra: dict | None = None,
    ) -> dict:
        """
        Add one audit entry.

        Parameters
        ----------
        agent_name  : name of the agent (e.g. "TaxWizardAgent")
        action      : what was done (e.g. "calculate_tax_old_regime")
        input_data  : the inputs passed to the calculation
        output_data : the result returned
        formula     : human-readable formula string
        data_source : where the data came from (e.g. "Form-16 PDF", "CAMS statement")
        extra       : any additional key-value context
        """
        entry = {
            "id": len(self.entries) + 1,
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "agent": agent_name,
            "action": action,
            "input": _serialize(input_data),
            "output": _serialize(output_data),
            "formula": formula,
            "data_source": data_source,
            **(extra or {}),
        }
        self.entries.append(entry)
        return entry

    def get_entries_for_agent(self, agent_name: str) -> list[dict]:
        return [e for e in self.entries if e["agent"] == agent_name]

    def get_all(self) -> list[dict]:
        return list(self.entries)

    def to_json(self) -> str:
        return json.dumps(self.entries, indent=2, default=str)

    def clear(self):
        self.entries = []


def _serialize(obj: Any) -> Any:
    """Convert numpy / datetime objects to JSON-safe types."""
    if obj is None:
        return None
    try:
        import numpy as np
        if isinstance(obj, (np.integer,)):
            return int(obj)
        if isinstance(obj, (np.floating,)):
            return float(obj)
        if isinstance(obj, np.ndarray):
            return obj.tolist()
    except ImportError:
        pass
    if isinstance(obj, (datetime,)):
        return obj.isoformat()
    if isinstance(obj, dict):
        return {k: _serialize(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_serialize(v) for v in obj]
    return obj


# ─── Module-level singleton used across agents ─────────────────────────────────
_logger = AuditLogger()


def get_logger() -> AuditLogger:
    """Return the shared audit logger instance."""
    return _logger


def reset_logger():
    """Clear all entries — call at the start of a new analysis run."""
    _logger.clear()
