"""Coverage receipts must not turn successful draw counters into visible continuity."""
import importlib.util
import json
from pathlib import Path

import pytest


HELPER = Path(__file__).resolve().parents[1] / "acceptance/fspt_visibility_trace.py"


def trace_type():
    assert HELPER.is_file(), "VisibilityTrace helper has not been implemented"
    spec = importlib.util.spec_from_file_location("fspt_visibility_trace_test", HELPER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.VisibilityTrace


def test_identical_frame_repeats_and_all_display_transitions_are_preserved():
    trace = trace_type()(max_events=20)
    identity = {"key": ["scene", "camera", 32, 16, 6, 31], "samples": 1}
    for at, state in [(10.0, "CURRENT"), (10.05, "CURRENT"), (10.1, "RETAINED"),
                      (10.2, "WAITING"), (10.3, "ERROR"), (10.4, "CURRENT")]:
        trace.record_draw(observed_at=at, state=state, request_identity=identity,
                          reason="expired" if state == "WAITING" else None)
    result = trace.snapshot()
    assert [event["state"] for event in result["events"]] == [
        "CURRENT", "CURRENT", "RETAINED", "WAITING", "ERROR", "CURRENT"]
    assert result["summary"]["draw_counts"] == {
        "CURRENT": 3, "RETAINED": 1, "WAITING": 1, "ERROR": 1}
    intervals = result["summary"]["state_intervals"]
    assert intervals["CURRENT"]["seconds"] == pytest.approx(0.1)
    assert intervals["RETAINED"]["seconds"] == pytest.approx(0.1)
    assert intervals["WAITING"]["seconds"] == pytest.approx(0.1)
    assert intervals["ERROR"]["seconds"] == pytest.approx(0.1)
    assert result["events"][3]["reason"] == "expired"


def test_pump_rejection_and_action_survive_without_any_completed_draw():
    trace = trace_type()()
    decisions = {"submission": {"eligible": False, "reason": "generation changed"},
                 "presentation": {"eligible": False, "reason": "exceeded 250 ms"}}
    trace.record_pump(observed_at=12.0, action="capture", eligibility=decisions,
                      rejection_reason="exceeded 250 ms", started_at=11.98,
                      finished_at=12.0, view_identity={"window": 1, "region": 2})
    result = trace.snapshot()
    event = result["events"][0]
    assert event["kind"] == "pump" and event["action"] == "capture"
    assert event["eligibility"] == decisions
    assert event["rejection_reason"] == "exceeded 250 ms"
    assert event["duration_seconds"] == pytest.approx(0.02)
    assert result["summary"]["pump_count"] == 1
    assert result["coverage"]["no_draw_observations"]
    assert result["continuous_visible_status"] == "NOT_EVALUATED"


def test_publication_and_solver_age_are_preserved_as_distinct_unknownable_clocks():
    trace = trace_type()()
    source = {"epoch": 3, "state_revision": 9, "generation": 10, "state_ready_at": 9.5}
    trace.record_draw(observed_at=10.1, state="RETAINED", source_identity=source,
                      publication_age_seconds=0.04, solver_state_age_seconds=0.6)
    trace.record_draw(observed_at=610.0, state="CURRENT", source_identity=source,
                      publication_age_seconds=599.94, solver_state_age_seconds=None)
    first, last = trace.snapshot()["events"]
    assert first["source_identity"] == source
    assert first["publication_age_seconds"] == 0.04
    assert first["solver_state_age_seconds"] == 0.6
    assert last["state"] == "CURRENT" and last["solver_state_age_seconds"] is None
    assert trace.snapshot()["visual_correlation"] == "NOT_PROVIDED"


def test_bounded_history_reports_overflow_without_losing_aggregate_counts():
    trace = trace_type()(max_events=3)
    for at in range(8):
        trace.record_draw(observed_at=at, state="WAITING")
    result = trace.snapshot()
    assert [event["sequence"] for event in result["events"]] == [6, 7, 8]
    assert result["summary"]["event_count"] == 8
    assert result["summary"]["draw_counts"]["WAITING"] == 8
    assert result["summary"]["dropped_event_count"] == 5
    assert result["coverage"]["event_history_truncated"]
    assert result["coverage"]["status"] == "MISSING"


def test_long_no_draw_gap_is_unknown_and_pump_activity_cannot_fill_it():
    trace = trace_type()(max_draw_gap_seconds=0.25)
    trace.record_draw(observed_at=0.0, state="CURRENT")
    trace.record_draw(observed_at=0.1, state="RETAINED")
    trace.record_pump(observed_at=0.7, action="pending")
    trace.record_draw(observed_at=1.0, state="CURRENT")
    result = trace.snapshot(finished_at=1.5)
    assert result["summary"]["longest_draw_gap_seconds"] == pytest.approx(0.9)
    assert result["summary"]["state_intervals"]["CURRENT"]["seconds"] == pytest.approx(0.1)
    assert result["summary"]["state_intervals"]["RETAINED"]["seconds"] == 0.0
    assert result["coverage"]["draw_gap_count"] == 1
    assert result["coverage"]["unobserved_tail_seconds"] == pytest.approx(0.5)
    assert result["coverage"]["tail_exceeds_gap_limit"]
    assert result["coverage"]["status"] == "MISSING"


def test_observation_gap_threshold_is_inclusive_without_changing_presentation_policy():
    trace = trace_type()(max_draw_gap_seconds=0.25)
    trace.record_draw(observed_at=0.0, state="RETAINED", publication_age_seconds=0.2)
    trace.record_draw(observed_at=0.25, state="WAITING", reason="retained age expired")
    result = trace.snapshot()
    assert result["coverage"]["draw_gap_count"] == 0
    assert result["summary"]["state_intervals"]["RETAINED"]["seconds"] == 0.25
    assert result["events"][-1]["state"] == "WAITING"


def test_explicit_missing_coverage_breaks_interval_attribution():
    trace = trace_type()()
    trace.record_draw(observed_at=2.0, state="CURRENT")
    trace.mark_coverage_gap(reason="observer disabled during stage change",
                            started_at=2.1, finished_at=2.9)
    trace.record_draw(observed_at=3.0, state="WAITING")
    result = trace.snapshot()
    assert result["coverage"]["explicit_gap_count"] == 1
    assert result["summary"]["state_intervals"]["CURRENT"]["seconds"] == 0.0
    assert result["events"][1]["reason"] == "observer disabled during stage change"
    assert result["coverage"]["status"] == "MISSING"


@pytest.mark.parametrize("field", ["stage", "view_identity"])
def test_different_observation_scopes_do_not_share_display_intervals(field):
    trace = trace_type()()
    prior, current = ({"region": 1}, {"region": 2}) if field == "view_identity" else ("live", "soak")
    trace.record_draw(observed_at=1.0, state="CURRENT", **{field: prior})
    trace.record_draw(observed_at=4.0, state="CURRENT", **{field: current})
    result = trace.snapshot()
    assert result["coverage"]["scope_change_count"] == 1
    assert result["summary"]["state_intervals"]["CURRENT"]["seconds"] == 0.0


@pytest.mark.parametrize("bad", [float("nan"), float("inf"), -float("inf"), 0.5])
def test_invalid_or_reversed_monotonic_clock_does_not_mutate_the_trace(bad):
    trace = trace_type()()
    trace.record_draw(observed_at=1.0, state="CURRENT")
    with pytest.raises(ValueError):
        trace.record_draw(observed_at=bad, state="WAITING")
    assert trace.snapshot()["summary"]["event_count"] == 1


def test_callback_timing_is_separate_from_visible_presentation_and_validated():
    trace = trace_type()()
    sequence = trace.record_draw(observed_at=1.2, state="CURRENT",
                                 draw_started_at=1.0, draw_finished_at=1.1)
    result = trace.snapshot()
    assert sequence == 1
    assert result["events"][0]["duration_seconds"] == pytest.approx(0.1)
    assert result["continuous_visible_status"] == "NOT_EVALUATED"
    assert result["visual_correlation"] == "NOT_PROVIDED"
    with pytest.raises(ValueError):
        trace.record_draw(observed_at=2.0, state="CURRENT",
                          draw_started_at=2.1, draw_finished_at=2.0)
    with pytest.raises(ValueError):
        trace.snapshot(finished_at=0.0)


def test_receipts_own_serializable_identity_copies_and_snapshot_is_detached():
    trace = trace_type()()
    identity = {"owner": [1, "surface"], "key": ("scene", "camera")}
    trace.record_draw(observed_at=1.0, state="CURRENT", source_identity=identity)
    identity["owner"][0] = 99
    first = trace.snapshot()
    assert first["events"][0]["source_identity"]["owner"] == [1, "surface"]
    first["events"][0]["source_identity"]["owner"][0] = 88
    second = json.loads(json.dumps(trace.snapshot(), allow_nan=False))
    assert second["events"][0]["source_identity"]["owner"] == [1, "surface"]


def test_missing_events_cannot_establish_coverage_or_visible_qualification():
    result = trace_type()().snapshot(finished_at=10.0)
    assert result["events"] == []
    assert result["coverage"]["no_draw_observations"]
    assert result["coverage"]["status"] == "MISSING"
    assert result["continuous_visible_status"] == "NOT_EVALUATED"


def test_oversized_event_details_are_bounded_and_loss_is_explicit():
    trace = trace_type()(max_events=2)
    trace.record_draw(observed_at=1.0, state="WAITING",
                      source_identity={"oversized": "x" * 100000})
    result = trace.snapshot()
    assert len(json.dumps(result["events"][0])) < 10000
    assert result["events"][0]["state"] == "WAITING"
    assert result["coverage"]["omitted_event_details"] == 1
    assert result["coverage"]["status"] == "MISSING"


@pytest.mark.parametrize("limit", [0, -1, True, 1.5])
def test_invalid_event_capacity_is_rejected(limit):
    with pytest.raises(ValueError):
        trace_type()(max_events=limit)


def test_invalid_state_cannot_be_silently_counted_as_success():
    trace = trace_type()()
    with pytest.raises(ValueError):
        trace.record_draw(observed_at=1.0, state="COMPLETE")
    assert trace.snapshot()["summary"]["event_count"] == 0


def test_single_draw_has_no_cadence_measurement_and_leading_time_is_unobserved():
    trace = trace_type()(max_draw_gap_seconds=0.25)
    trace.record_pump(observed_at=1.0, action="capture")
    trace.record_draw(observed_at=2.0, state="CURRENT")
    result = trace.snapshot()
    assert result["summary"]["longest_draw_gap_seconds"] is None
    assert result["coverage"]["unobserved_lead_seconds"] == 1.0
    assert result["coverage"]["lead_exceeds_gap_limit"]
    assert result["coverage"]["status"] == "MISSING"


def test_snapshot_does_not_attribute_an_unobserved_tail_to_last_known_state():
    trace = trace_type()(max_draw_gap_seconds=0.25)
    trace.record_draw(observed_at=1.0, state="CURRENT")
    result = trace.snapshot(finished_at=2.0)
    assert result["summary"]["state_intervals"]["CURRENT"]["seconds"] == 0.0
    assert result["coverage"]["unobserved_tail_seconds"] == 1.0
    assert result["coverage"]["tail_exceeds_gap_limit"]
    assert trace.snapshot()["summary"]["last_observed_at"] == 1.0


def test_dense_identity_cannot_exceed_the_advertised_serialized_event_bound():
    trace = trace_type()()
    trace.record_draw(observed_at=1.0, state="CURRENT",
                      source_identity={"dense": [0] * 3000})
    result = trace.snapshot()
    assert len(json.dumps(result["events"][0]).encode("utf-8")) <= result["limits"]["max_event_bytes"]
    assert result["coverage"]["omitted_event_details"] == 1


def test_retrospective_gap_is_rejected_before_it_can_misstate_attributed_intervals():
    trace = trace_type()()
    trace.record_draw(observed_at=0.0, state="CURRENT")
    trace.record_draw(observed_at=1.0, state="CURRENT")
    before = trace.snapshot()
    with pytest.raises(ValueError, match="retrospective"):
        trace.mark_coverage_gap(reason="late omission", started_at=0.2, finished_at=0.8)
    assert trace.snapshot() == before


def test_compact_checkpoint_does_not_iterate_retained_raw_history():
    from collections import deque

    trace = trace_type()(max_events=8192)
    for index in range(3):
        trace.record_draw(observed_at=float(index), state="WAITING", reason="pending")
    class NoHistoryIteration(deque):
        def __iter__(self):
            raise AssertionError("compact checkpoint iterated raw history")
    trace._events = NoHistoryIteration(trace._events, maxlen=8192)
    report = trace.checkpoint(finished_at=3.0)
    assert report["events"] == []
    assert report["summary"]["event_count"] == 3
    assert report["summary"]["retained_event_count"] == 3
    assert report["summary"]["serialized_event_count"] == 0
    assert report["coverage"]["events_omitted_from_checkpoint"] == 3
