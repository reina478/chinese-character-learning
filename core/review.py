from datetime import datetime, timezone, timedelta

def update_review(old, known, at=None):
    at = at or datetime.now(timezone.utc)
    streak = old.get('streak', 0)+1 if known else 0
    days = min(30, 2**min(streak-1,5)) if streak else 0
    return {'streak':streak,'due':(at+timedelta(days=days)).isoformat(),'response':'Know' if known else "Don't know"}
