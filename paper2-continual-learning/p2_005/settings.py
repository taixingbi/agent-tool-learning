"""Origin of a request and word sets; shared by the builder (.venv-bfcl) and the analyses (.venv-p2)."""
import re

HELD = ("B4_metric_entity_resolution", "H08_unit_write", "X1_timezone_answer", "D3_calendar_read_vs_write")          # never in the bank
CONTROL = ("A1_service_status", "A2_incident_lookup", "B2_arithmetic", "D2_metrics_vs_logs", "F2_required_missing", "F3_optional_missing", "G3_missing_record", "H01_id_lookup", "H07_tz_write")          # at most 3 failures each before P2-005


def words(s):
    return set(re.findall(r"[a-z0-9@.:-]+", s.lower()))


def setting(family, group, split):
    """Which question a request answers. Decided by its origin only."""
    if split == "orders":
        return "unseen tools"
    if family in HELD:
        return "unseen family"
    if family in CONTROL:
        return "control"
    return "unseen template" if group.endswith(".t3") and group.count(".") == 1 else "seen template"
