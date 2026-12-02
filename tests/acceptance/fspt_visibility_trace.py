"""Bounded callback observations; these receipts never qualify visible continuity.

Call record_draw for every owned draw *before* image-identity deduplication.
Supply host-monotonic observation times and plain JSON identities, never Blender
objects or image arrays. Intervals describe successive callback observations,
not graphics completion, scan-out, or time a status was continuously onscreen.
The caller owns screenshots/video correlation and the actual presentation guard.
"""
from collections import deque
import hashlib
import json
from math import isfinite
import os
from pathlib import Path
import time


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

    def __init__(self, max_events=2048, max_draw_gap_seconds=None, event_sink=None):
        if type(max_events) is not int or max_events < 1:
            raise ValueError("max_events must be a positive integer")
        if max_draw_gap_seconds is not None:
            max_draw_gap_seconds = _finite(max_draw_gap_seconds, "max_draw_gap_seconds")
            if max_draw_gap_seconds <= 0:
                raise ValueError("max_draw_gap_seconds must be positive")
        self.max_events = max_events
        self.max_draw_gap_seconds = max_draw_gap_seconds
        self.event_sink = event_sink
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
        return self._publish(event)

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
        return self._publish(event)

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
        return self._publish(event)

    def _publish(self, event):
        if self.event_sink is not None:
            self.event_sink(event)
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


def _bounded_json_copy(value, limit):
    """Own one small JSON value without serializing history inside a draw hook."""
    remaining, nodes = limit, 0
    def consume(count):
        nonlocal remaining
        remaining -= count
        if remaining < 0:
            raise ValueError("record byte limit")
    def string_size(text):
        if len(text) + 2 > remaining:
            raise ValueError("record string limit")
        return 2 + sum(2 if char in '\\"\\\\' else
                       (6 if ord(char) < 32 or 127 <= ord(char) <= 65535 else
                        (12 if ord(char) > 65535 else 1)) for char in text)
    def visit(item, depth=0):
        nonlocal nodes
        nodes += 1
        if nodes > 2048 or depth > 12:
            raise ValueError("record structure limit")
        if isinstance(item, str):
            consume(string_size(item))
        elif item is None or isinstance(item, bool):
            consume(5)
        elif isinstance(item, int):
            if item.bit_length() > 1024:
                raise ValueError("record integer limit")
            consume(len(str(item)))
        elif isinstance(item, float) and isfinite(item):
            consume(len(repr(item)))
        elif isinstance(item, (list, tuple)):
            consume(2 + len(item))
            return [visit(child, depth + 1) for child in item]
        elif isinstance(item, dict):
            consume(2 + 2 * len(item))
            result = {}
            for key, child in item.items():
                if not isinstance(key, str):
                    raise ValueError("record keys must be strings")
                consume(string_size(key))
                result[key] = visit(child, depth + 1)
            return result
        else:
            raise ValueError("record must contain finite plain JSON values")
        return item
    owned = visit(value)
    return owned, limit - remaining


class VisibilityJournal:
    """Bounded append-only prefix; enqueue is memory-only, flush is caller-owned IO.

    Receipt order uses one host-monotonic sequence. Payload callback times remain
    separate. No live flush walks old records or writes more than one bounded
    batch. Only finish writes a terminal marker; absence means missing tail.
    """
    CONTROL_BYTES = 4096
    def __init__(self, path, *, header, max_events=65536, max_bytes=64 * 1024 * 1024,
                 max_pending=1024, max_pending_bytes=8 * 1024 * 1024,
                 batch_events=256, batch_bytes=1024 * 1024, max_record_bytes=16384,
                 clock=time.monotonic):
        limits = (max_events, max_bytes, max_pending, max_pending_bytes,
                  batch_events, batch_bytes, max_record_bytes)
        if any(type(value) is not int or value <= 0 for value in limits):
            raise ValueError("journal limits must be positive integers")
        if (max_bytes > 64 * 1024 * 1024 or max_bytes < 3 * self.CONTROL_BYTES
                or max_events > 65536 or max_pending > 4096 or max_pending_bytes > 8 * 1024 * 1024
                or max_record_bytes > 32768 or batch_events > 256 or batch_bytes > 1024 * 1024
                or max_record_bytes < 1024 or max_record_bytes + self.CONTROL_BYTES > batch_bytes):
            raise ValueError("journal limits exceed bounded work or leave no control reserve")
        self.path, self.clock = Path(path), clock
        self.max_events, self.max_bytes, self.max_pending = max_events, max_bytes, max_pending
        self.max_pending_bytes = max_pending_bytes
        self.batch_events, self.batch_bytes, self.max_record_bytes = batch_events, batch_bytes, max_record_bytes
        self.header, _ = _bounded_json_copy(header, 3072)
        self.pending = deque()
        self.pending_bytes = self.seen = self.written = self.bytes_written = self.batches = 0
        self.dropped = self.omitted = 0
        self.drop_reasons = {}
        self.created = self.closed = self.stopped = self.byte_cap = False
        self.error = self.last_timing = None
        self._digest = hashlib.sha256()
        self._reported_drops = 0
        self.timings = {"flush_count": 0, "serialization_seconds": 0.0,
                        "persistence_seconds": 0.0, "maximum_flush_seconds": 0.0}
        self.last_sequence = None

    def _drop(self, reason, count=1):
        self.dropped += count
        self.drop_reasons[reason] = self.drop_reasons.get(reason, 0) + count

    def enqueue(self, kind, payload):
        self.seen += 1
        if self.stopped or self.error or self.byte_cap:
            self._drop("closed_or_unwritable")
            return False
        if self.written + len(self.pending) >= self.max_events:
            self._drop("event_limit")
            return False
        if len(self.pending) >= self.max_pending:
            self._drop("pending_event_limit")
            return False
        try:
            owned, size = _bounded_json_copy(payload, self.max_record_bytes - 512)
        except ValueError as exc:
            owned = {"details_omitted": True, "reason": str(exc)}
            size = 256
            self.omitted += 1
        size += 512  # Bound envelope/sequence/clock metadata without JSON work here.
        if self.pending_bytes + size > self.max_pending_bytes:
            self._drop("pending_byte_limit")
            return False
        if not isinstance(kind, str) or len(kind) > 64:
            raise ValueError("journal kind must be a short string")
        self.pending.append(({"record": "event", "sequence": self.seen,
                              "recorded_at": _finite(self.clock(), "journal clock"),
                              "kind": kind, "payload": owned}, size))
        self.pending_bytes += size
        return True

    @staticmethod
    def _line(value):
        return (json.dumps(value, allow_nan=False, separators=(",", ":")) + "\n").encode("utf-8")

    def _encode_event(self, event):
        encoded = self._line(event)
        if len(encoded) > self.max_record_bytes:
            raise ValueError("bounded journal envelope exceeded its byte reservation")
        return encoded

    def _write(self, data):
        with self.path.open("r+b" if self.created else "xb") as stream:
            stream.seek(0, os.SEEK_END)
            if stream.tell() != self.bytes_written:
                raise RuntimeError("Journal prefix changed outside its owner")
            if stream.write(data) != len(data):
                raise OSError("Short journal write")
            stream.flush()
            os.fsync(stream.fileno())

    def flush(self, *, terminal=False):
        if self.closed or self.error:
            return self.summary()
        if terminal and (not self.stopped or self.pending):
            raise ValueError("terminal marker requires orderly stop and drained pending records")
        if self.created and not terminal and (self.byte_cap or self.written >= self.max_events):
            return self.summary()
        if self.created and not self.pending and self._reported_drops == self.dropped and not terminal:
            return self.summary()
        started = self.clock()
        count, last_sequence, lines = 0, self.last_sequence, []
        serial_started = self.clock()
        try:
            if not self.created:
                header = {"record": "header", "schema_version": 1, "metadata": self.header,
                          "clock": "time.monotonic", "opened_at": started,
                          "continuous_visible_status": "NOT_EVALUATED", "limits": self.limits()}
                lines.append(self._line(header))
            size = sum(map(len, lines))
            if not terminal and self.bytes_written + size + 2 * self.CONTROL_BYTES > self.max_bytes:
                self.byte_cap = True
            for event, _reserved in self.pending:
                if self.byte_cap or count >= self.batch_events:
                    break
                encoded = self._encode_event(event)
                # Reserve separate bounded checkpoint and terminal lines.
                if self.bytes_written + size + len(encoded) + 2 * self.CONTROL_BYTES > self.max_bytes:
                    self.byte_cap = True
                    break
                if size + len(encoded) + self.CONTROL_BYTES > self.batch_bytes:
                    break
                lines.append(encoded)
                size += len(encoded)
                count += 1
                last_sequence = event["sequence"]
            for _ in range(count):
                _, reserved = self.pending.popleft()
                self.pending_bytes -= reserved
            if self.byte_cap:
                self._drop("journal_byte_limit", len(self.pending))
                self.pending.clear()
                self.pending_bytes = 0
            marker = {"record": "batch_complete", "batch_sequence": self.batches + 1,
                      "event_count": count, "written_events": self.written + count,
                      "last_event_sequence": last_sequence, "recorded_at": self.clock(),
                      "dropped_events": self.dropped, "drop_reasons": self.drop_reasons,
                      "omitted_details": self.omitted, "pending_events": len(self.pending),
                      "previous_batch_timing": self.last_timing,
                      "timing_boundary": "current batch IO is confirmed by next checkpoint or final report"}
            lines.append(self._line(marker))
            if terminal:
                lines.append(self._line({"record": "terminal", "batch_sequence": self.batches + 1,
                    "recorded_at": self.clock(), "written_events": self.written + count,
                    "dropped_events": self.dropped, "omitted_details": self.omitted,
                    "continuous_visible_status": "NOT_EVALUATED"}))
            data = b"".join(lines)
            if len(data) > self.batch_bytes + self.CONTROL_BYTES or self.bytes_written + len(data) > self.max_bytes:
                raise RuntimeError("Journal control reserve exhausted")
            serialized = self.clock()
            self._write(data)
            finished = self.clock()
            self._digest.update(data)
            self.created, self.closed = True, terminal
            self.bytes_written += len(data)
            self.written += count
            self.batches += 1
            self.last_sequence = last_sequence
            self._reported_drops = self.dropped
            self.last_timing = {"batch_sequence": self.batches,
                "serialization_seconds": serialized - serial_started,
                "persistence_seconds": finished - serialized,
                "total_seconds": self.clock() - started}
            self.timings["flush_count"] += 1
            for name in ("serialization_seconds", "persistence_seconds"):
                self.timings[name] += self.last_timing[name]
            self.timings["maximum_flush_seconds"] = max(
                self.timings["maximum_flush_seconds"], self.last_timing["total_seconds"])
        except Exception as exc:
            self.error = f"{type(exc).__name__}: {exc}"[:1024]
            self.last_timing = {"failed": True, "total_seconds": self.clock() - started}
        return self.summary()

    def finish(self):
        if self.closed:
            return self.summary()
        self.stopped = True
        while self.pending and not self.error:
            self.flush()
        return self.flush(terminal=True)

    def limits(self):
        return {"events": self.max_events, "bytes": self.max_bytes, "pending_events": self.max_pending,
                "pending_bytes": self.max_pending_bytes, "batch_events": self.batch_events,
                "batch_bytes": self.batch_bytes, "record_bytes": self.max_record_bytes}

    def summary(self):
        return {"status": "ERROR" if self.error else ("CLOSED" if self.closed else "INCOMPLETE_PREFIX"),
                "path": str(self.path), "limits": self.limits(), "seen_events": self.seen,
                "written_events": self.written, "pending_events": len(self.pending),
                "pending_bytes": self.pending_bytes, "dropped_events": self.dropped,
                "drop_reasons": dict(self.drop_reasons), "omitted_details": self.omitted,
                "prefix_bytes": self.bytes_written, "prefix_sha256": self._digest.hexdigest(),
                "batch_count": self.batches, "last_event_sequence": self.last_sequence,
                "missing_tail": not self.closed, "error": self.error,
                "coverage": "MISSING" if self.dropped or self.omitted or not self.closed else "CALLBACKS_ONLY",
                "continuous_visible_status": "NOT_EVALUATED",
                "timing_scope": "host batch serialization/write/flush/fsync; no recursive timing events",
                "last_batch_timing": dict(self.last_timing) if self.last_timing else None,
                "timings": dict(self.timings)}


def inspect_visibility_journal(path):
    """Read only complete batches from a bounded file; never infer a killed tail."""
    committed = prefix = batches = pending = observed = 0
    previous_sequence = 0
    header = terminal = False
    dropped = omitted = 0
    tail_error = None
    with Path(path).open("rb") as stream:
        while True:
            line = stream.readline(65537)
            if not line:
                break
            observed += len(line)
            try:
                if observed > 64 * 1024 * 1024 or len(line) > 65536 or not line.endswith(b"\n"):
                    raise ValueError("partial or over-limit journal line")
                row = json.loads(line)
                kind = row.get("record")
                if terminal:
                    raise ValueError("data after terminal marker")
                if not header:
                    if kind != "header" or row.get("schema_version") != 1:
                        raise ValueError("missing journal header")
                    header = True
                elif kind == "event":
                    sequence = row.get("sequence")
                    if type(sequence) is not int or sequence <= previous_sequence:
                        raise ValueError("non-increasing receipt sequence")
                    previous_sequence = sequence
                    pending += 1
                elif kind == "batch_complete":
                    if (row.get("batch_sequence") != batches + 1 or row.get("event_count") != pending
                            or row.get("written_events") != committed + pending
                            or row.get("last_event_sequence") != (previous_sequence or None)):
                        raise ValueError("incomplete or inconsistent batch")
                    batches += 1
                    committed += pending
                    pending = 0
                    prefix = observed
                    dropped, omitted = row.get("dropped_events", 0), row.get("omitted_details", 0)
                elif kind == "terminal":
                    if pending or row.get("batch_sequence") != batches or row.get("written_events") != committed:
                        raise ValueError("terminal marker has an incomplete batch")
                    terminal, prefix = True, observed
                else:
                    raise ValueError("unknown journal record")
            except (ValueError, TypeError, AttributeError) as exc:
                tail_error = str(exc)
                break
    closed = terminal and tail_error is None
    return {"status": "CLOSED" if closed else "INCOMPLETE_PREFIX",
            "continuous_visible_status": "NOT_EVALUATED", "missing_tail": not closed,
            "coverage": "MISSING" if dropped or omitted or not closed else "CALLBACKS_ONLY",
            "committed_events": committed, "batch_count": batches, "valid_prefix_bytes": prefix,
            "uncommitted_events": pending, "terminal_marker": terminal,
            "dropped_events": dropped, "omitted_details": omitted, "tail_error": tail_error}
