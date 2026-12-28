from datetime import datetime
from app.extensions import db
from app.models import Framework


def resolve_framework(identifier):
    """Look up a framework by numeric ID or slug."""
    if identifier is None:
        return None
    text = str(identifier).strip()
    if text.isdigit():
        return db.session.get(Framework, int(text))
    return Framework.query.filter_by(slug=text.lower()).first()


def parse_iso_date(value: str, end_of_day: bool = False):
    if not value or not isinstance(value, str):
        return None
    raw = value.strip()
    try:
        if len(raw) == 10:
            dt = datetime.strptime(raw, "%Y-%m-%d")
            if end_of_day:
                return dt.replace(hour=23, minute=59, second=59, microsecond=999999)
            return dt
        return datetime.fromisoformat(raw.replace("Z", "+00:00")).replace(tzinfo=None)
    except ValueError:
        return None


def apply_data_scope(query, model, data_scope: str):
    """Filter rows strictly between real student records, demo records, or all."""
    scope = (data_scope or "real").lower()
    if scope == "demo":
        return query.filter(model.is_demo.is_(True))
    if scope == "all":
        return query
    return query.filter(model.is_demo.is_(False))
