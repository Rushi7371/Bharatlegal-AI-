"""Source-specific freshness evaluation for indexed court records.

Freshness describes when a record was last successfully verified by an authorised
ingestion run. It is not a statement about the live status of a court case.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any


@dataclass(frozen=True)
class FreshnessPolicy:
    source_id: str
    max_age_hours: float
    enabled: bool = True

    def __post_init__(self) -> None:
        if not isinstance(self.source_id, str) or not self.source_id.strip():
            raise ValueError("source_id is required.")
        if isinstance(self.max_age_hours, bool) or self.max_age_hours <= 0:
            raise ValueError("max_age_hours must be a positive number.")


@dataclass(frozen=True)
class FreshnessResult:
    source_id: str
    status: str
    age_hours: float | None
    max_age_hours: float
    last_verified_at: datetime | None


def _parse_timestamp(value: Any) -> datetime | None:
    if value is None:
        return None
    if isinstance(value, str):
        try:
            value = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return None
    if not isinstance(value, datetime):
        return None
    if value.tzinfo is None or value.utcoffset() is None:
        return None
    return value.astimezone(timezone.utc)


def evaluate_freshness(
    last_verified_at: datetime | str | None,
    policy: FreshnessPolicy,
    *,
    now: datetime | None = None,
) -> FreshnessResult:
    """Evaluate record age against an operator-configured source policy."""
    if not policy.enabled:
        return FreshnessResult(policy.source_id, "unavailable", None,
                               policy.max_age_hours, None)

    verified = _parse_timestamp(last_verified_at)
    if last_verified_at is None:
        return FreshnessResult(policy.source_id, "never_verified", None,
                               policy.max_age_hours, None)
    if verified is None:
        return FreshnessResult(policy.source_id, "unknown", None,
                               policy.max_age_hours, None)

    current = _parse_timestamp(now if now is not None else datetime.now(timezone.utc))
    if current is None:
        raise ValueError("now must be a timezone-aware datetime.")
    age_hours = max(0.0, (current - verified).total_seconds() / 3600)
    status = "fresh" if age_hours <= policy.max_age_hours else "stale"
    return FreshnessResult(policy.source_id, status, round(age_hours, 3),
                           policy.max_age_hours, verified)
