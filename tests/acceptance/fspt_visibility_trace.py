"""Bounded callback observations; these receipts never qualify visible continuity.

Call record_draw for every owned draw *before* image-identity deduplication.
Supply host-monotonic observation times and plain JSON identities, never Blender
objects or image arrays. Intervals describe successive callback observations,
not graphics completion, scan-out, or time a status was continuously onscreen.
The caller owns screenshots/video correlation and the actual presentation guard.
"""
from collections import deque
import json
from math import isfinite


_STATES = ("CURRENT", "RETAINED", "WAITING", "ERROR")
# Reserve room for the bounded interval metadata added after the details copy.
_DETAIL_LIMIT = 7680


def _finite(value, name):
    if isinstance(value, bool):
        raise ValueError(f"{name} must be a finite monotonic number")
    value = float(value)
    if not isfinite(value):
        raise ValueError(f"{name} must be finite")
    return value


def _span(started_at, finished_at, observed_at):
    start = None if started_at is None else _finite(started_at, "started_at")
    finish = None if finished_at is None else _finite(finished_at, "finished_at")
    if start is not None and finish is not None and finish < start:
        raise ValueError("callback completion precedes callback start")
    if any(value is not None and value > observed_at for value in (start, finish)):
        raise ValueError("callback timestamps exceed observed_at")
    return start, finish, None if start is None or finish is None else finish - start


class VisibilityTrace:
    """One owned observer's bounded history and full scalar aggregates.

    max_draw_gap_seconds is an optional *observation coverage* limit. It does
    not replace or change the product's 250 ms publication retention policy.
    Snapshot tails are unobserved and are never attributed to the last state.
    """

    def __init__(self, max_events=2048, max_draw_gap_seconds=None):
        if type(max_events) is not int or max_events < 1:
            raise ValueError("max_events must be a positive integer")
        if max_draw_gap_seconds is not None:
            max_draw_gap_seconds = _finite(max_draw_gap_seconds, "max_draw_gap_seconds")
            if max_draw_gap_seconds <= 0:
                raise ValueError("max_draw_gap_seconds must be positive")
        self.max_events = max_events
        self.max_draw_gap_seconds = max_draw_gap_seconds
        self._events = deque(maxlen=max_events)
        self._count = self._pump_count = self._omitted = 0
        self._draw_counts = dict.fromkeys(_STATES, 0)
        self._intervals = {state: {"count": 0, "seconds": 0.0, "longest_seconds": 0.0}
                           for state in _STATES}
        self._first_at = self._last_at = self._first_draw_at = None
        self._last_draw = None
        self._longest_draw_gap = None
        self._draw_gaps = self._scope_changes = self._explicit_gaps = 0
        self._interrupted = False

    def _observed_at(self, value):
        value = _finite(value, "observed_at")
        if self._last_at is not None and value < self._last_at:
            raise ValueError("observed_at reversed the monotonic event clock")
        return value

    def _append(self, event):
        # JSON owns all nested identity values and refuses nonfinite details.
        # Large payloads are omitted explicitly rather than retained without bound.
        event["sequence"] = self._count + 1
        encoded = json.dumps(event, allow_nan=False)
        if len(encoded) > _DETAIL_LIMIT:
            event = {key: event[key] for key in
                     ("sequence", "kind", "observed_at", "state", "action")
                     if key in event}
            event["details_omitted"] = True
            encoded = json.dumps(event, allow_nan=False)
            self._omitted += 1
        event = json.loads(encoded)
        self._count += 1
        self._events.append(event)
        if event["observed_at"] is not None:
            if self._first_at is None:
                self._first_at = event["observed_at"]
            self._last_at = event["observed_at"]
        return event

    def record_draw(self, *, observed_at, state, stage=None, view_identity=None,
                    request_identity=None, source_identity=None,
                    publication_age_seconds=None, solver_state_age_seconds=None,
                    reason=None, draw_started_at=None, draw_finished_at=None):
        """Record an actual callback result; do not infer or change eligibility."""
        at = self._observed_at(observed_at)
        if state not in _STATES:
            raise ValueError("normalize COMPLETE to its CURRENT or RETAINED presentation state")
        start, finish, duration = _span(draw_started_at, draw_finished_at, at)
        ages = {}
        for name, value in (("publication_age_seconds", publication_age_seconds),
                            ("solver_state_age_seconds", solver_state_age_seconds)):
            ages[name] = None if value is None else _finite(value, name)
            if ages[name] is not None and ages[name] < 0:
                raise ValueError(f"{name} cannot be negative")
        event = self._append(dict(
            kind="draw", observed_at=at, state=state, stage=stage,
            view_identity=view_identity, request_identity=request_identity,
            source_identity=source_identity, reason=reason, draw_started_at=start,
            draw_finished_at=finish, duration_seconds=duration, **ages))
        prior = self._last_draw
        gap = None if prior is None else at - prior["observed_at"]
        scope_changed = prior is not None and any(
            prior.get(name) != event.get(name) for name in ("stage", "view_identity"))
        exceeded = (gap is not None and self.max_draw_gap_seconds is not None
                    and gap > self.max_draw_gap_seconds)
        attributed = (prior is not None and not scope_changed and not exceeded
                      and not self._interrupted and not event.get("details_omitted")
                      and not prior.get("details_omitted"))
        event.update(draw_interval_seconds=gap, scope_changed=scope_changed,
                     draw_gap_exceeded=exceeded, interval_attributed=attributed)
        if gap is not None:
            self._longest_draw_gap = (gap if self._longest_draw_gap is None
                                      else max(self._longest_draw_gap, gap))
        if attributed:
            interval = self._intervals[prior["state"]]
            interval["count"] += 1
            interval["seconds"] += gap
            interval["longest_seconds"] = max(interval["longest_seconds"], gap)
        self._draw_gaps += int(exceeded)
        self._scope_changes += int(scope_changed)
        self._draw_counts[state] += 1
        if self._first_draw_at is None:
            self._first_draw_at = at
        self._last_draw = event
        self._interrupted = False
        return event["sequence"]

    def record_pump(self, *, observed_at, action, stage=None, view_identity=None,
                    request_identity=None, source_identity=None, eligibility=None,
                    rejection_reason=None, started_at=None, finished_at=None):
        """Keep timer action and named eligibility decisions, including rejection."""
        at = self._observed_at(observed_at)
        if not isinstance(action, str) or not action or len(action) > 128:
            raise ValueError("action must be a nonempty short string")
        start, finish, duration = _span(started_at, finished_at, at)
        event = self._append(dict(
            kind="pump", observed_at=at, action=action, stage=stage,
            view_identity=view_identity, request_identity=request_identity,
            source_identity=source_identity, eligibility=eligibility,
            rejection_reason=rejection_reason, started_at=start, finished_at=finish,
            duration_seconds=duration))
        self._pump_count += 1
        return event["sequence"]

    def mark_coverage_gap(self, *, reason, started_at=None, finished_at=None):
        """Record a chronological omission before any later callback is recorded."""
        if not isinstance(reason, str) or not reason:
            raise ValueError("coverage gaps require a reason")
        start = None if started_at is None else _finite(started_at, "started_at")
        finish = None if finished_at is None else _finite(finished_at, "finished_at")
        if start is not None and finish is not None and finish < start:
            raise ValueError("coverage gap end precedes its start")
        if self._last_at is not None and any(
                value is not None and value < self._last_at for value in (start, finish)):
            raise ValueError("retrospective coverage gaps would invalidate recorded intervals")
        known = [value for value in (start, finish, self._last_at) if value is not None]
        event = self._append(dict(
            kind="coverage_gap", observed_at=max(known) if known else None,
            reason=reason, started_at=start, finished_at=finish))
        self._explicit_gaps += 1
        self._interrupted = True
        return event["sequence"]

    def snapshot(self, *, finished_at=None):
        """Return the bounded raw history; callers should serialize it after stopping."""
        return self._snapshot(finished_at=finished_at, include_events=True)

    def checkpoint(self, *, finished_at=None):
        """Constant-size live summary: do not iterate or serialize retained events."""
        return self._snapshot(finished_at=finished_at, include_events=False)

    def _snapshot(self, *, finished_at, include_events):
        end = self._last_at if finished_at is None else self._observed_at(finished_at)
        last_draw_at = None if self._last_draw is None else self._last_draw["observed_at"]
        lead = (None if self._first_at is None or self._first_draw_at is None
                else self._first_draw_at - self._first_at)
        lead_exceeded = (lead is not None and self.max_draw_gap_seconds is not None
                         and lead > self.max_draw_gap_seconds)
        tail = None if end is None or last_draw_at is None else end - last_draw_at
        tail_exceeded = (tail is not None and self.max_draw_gap_seconds is not None
                         and tail > self.max_draw_gap_seconds)
        dropped = self._count - len(self._events)
        missing = bool(self._last_draw is None or dropped or self._omitted
                       or self._draw_gaps or self._scope_changes or self._explicit_gaps
                       or lead_exceeded or tail_exceeded)
        result = {
            "schema_version": 1,
            "measurement_boundary": "host monotonic callback observation; not graphics completion or scan-out",
            "interval_semantics": "time between callback observations following a state; continuity between them is unproven",
            "continuous_visible_status": "NOT_EVALUATED",
            "visual_correlation": "NOT_PROVIDED",
            "limits": {"max_events": self.max_events, "max_event_bytes": 8192,
                       "max_draw_gap_seconds": self.max_draw_gap_seconds},
            "summary": {
                "event_count": self._count, "retained_event_count": len(self._events),
                "dropped_event_count": dropped, "pump_count": self._pump_count,
                "serialized_event_count": len(self._events) if include_events else 0,
                "draw_counts": self._draw_counts, "state_intervals": self._intervals,
                "first_observed_at": self._first_at, "last_observed_at": self._last_at,
                "first_draw_at": self._first_draw_at, "last_draw_at": last_draw_at,
                "finished_at": end, "longest_draw_gap_seconds": self._longest_draw_gap},
            "coverage": {
                "status": "MISSING" if missing else "CALLBACKS_ONLY",
                "no_draw_observations": self._last_draw is None,
                "event_history_truncated": bool(dropped),
                "omitted_event_details": self._omitted,
                "draw_gap_count": self._draw_gaps,
                "scope_change_count": self._scope_changes,
                "explicit_gap_count": self._explicit_gaps,
                "unobserved_lead_seconds": lead,
                "lead_exceeds_gap_limit": lead_exceeded,
                "unobserved_tail_seconds": tail,
                "tail_exceeds_gap_limit": tail_exceeded,
                "gap_limit_configured": self.max_draw_gap_seconds is not None,
                "events_omitted_from_checkpoint": 0 if include_events else len(self._events)},
            "events": list(self._events) if include_events else [],
        }
        return json.loads(json.dumps(result, allow_nan=False))
