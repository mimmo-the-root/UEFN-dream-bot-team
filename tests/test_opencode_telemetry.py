"""opencode_telemetry.py reads token counters from OpenCode storage and writes relay telemetry."""
import json, os, sqlite3, sys, tempfile
root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(root, "tools"))
import opencode_telemetry as ot


def fake_storage(directory, messages):
    path = os.path.join(directory, "opencode.db")
    connection = sqlite3.connect(path)
    connection.execute("create table message (id text, session_id text, time_created integer, data text)")
    for i, (session, provider, model, tokens) in enumerate(messages):
        data = {"role": "assistant", "providerID": provider, "modelID": model,
                "tokens": tokens, "text": "secret prompt text"}
        connection.execute("insert into message values (?,?,?,?)",
                           ("msg-%d" % i, session, 100 + i, json.dumps(data)))
    connection.commit()
    connection.close()
    return directory


def test_collect_reads_only_latest_session_counters():
    with tempfile.TemporaryDirectory() as directory:
        fake_storage(directory, [
            ("other", "opencode", "other-model", {"input": 999, "output": 999, "reasoning": 0, "cache": {"read": 0, "write": 0}}),
            ("current", "opencode", "big-pickle", {"input": 10, "output": 5, "reasoning": 2, "cache": {"read": 3, "write": 1}}),
            ("current", "opencode", "big-pickle", {"input": 20, "output": 7, "reasoning": 1, "cache": {"read": 4, "write": 2}}),
        ])
        snap = ot.collect(directory)
        assert snap["provider"] == "opencode" and snap["model"] == "big-pickle", snap
        assert snap["session"] == "current" and snap["messages"] == 2, snap
        assert (snap["tokens_in"], snap["tokens_out"], snap["tokens_reasoning"]) == (30, 12, 3), snap
        assert (snap["tokens_cache_read"], snap["tokens_cache_write"], snap["tokens_cache"]) == (7, 3, 10), snap


def test_probe_writes_heartbeat_end_and_one_run_row():
    with tempfile.TemporaryDirectory() as directory:
        fake_storage(directory, [
            ("s1", "opencode", "sonnet", {"input": 4, "output": 2, "reasoning": 1, "cache": {"read": 5, "write": 1}}),
        ])
        events = os.path.join(directory, "events.jsonl")
        runs = os.path.join(directory, "runs.jsonl")
        result = ot.write_probe("330-t-165-opencode-live-telemetry", directory, events, runs, ts=1764000000)
        event_rows = [json.loads(line) for line in open(events, encoding="utf-8")]
        run_rows = [json.loads(line) for line in open(runs, encoding="utf-8")]
        assert [row["event"] for row in event_rows] == ["worker_heartbeat", "worker_end"], event_rows
        assert all(row["worker"] == "opencode" and row["provider"] == "opencode" for row in event_rows), event_rows
        assert event_rows[0]["cmd"] == "330-t-165-opencode-live-telemetry", event_rows[0]
        assert event_rows[1]["tokens_in"] == 4 and event_rows[1]["tokens_out"] == 2, event_rows[1]
        assert len(run_rows) == 1 and run_rows[0]["tokens_cache"] == 6, run_rows
        assert "secret prompt" not in json.dumps(event_rows + run_rows), "prompt text leaked"
        assert result["heartbeat"]["event"] == "worker_heartbeat"


def test_missing_storage_degrades_without_exception():
    with tempfile.TemporaryDirectory() as directory:
        snap = ot.collect(os.path.join(directory, "missing"))
        assert snap["provider"] == "unknown" and snap["model"] == "unknown", snap
        assert snap["tokens_cache"] == 0 and snap["messages"] == 0, snap
        events = os.path.join(directory, "events.jsonl")
        runs = os.path.join(directory, "runs.jsonl")
        ot.write_probe("330", os.path.join(directory, "missing"), events, runs)
        assert len(open(events, encoding="utf-8").read().splitlines()) == 2
        assert len(open(runs, encoding="utf-8").read().splitlines()) == 1


def test_beat_writes_one_heartbeat_only():
    with tempfile.TemporaryDirectory() as directory:
        fake_storage(directory, [("s1", "nvidia", "minimax-m3.1", {"input": 4, "output": 2, "reasoning": 0, "cache": {"read": 1, "write": 0}})])
        events = os.path.join(directory, "events.jsonl")
        ot.beat("352-t-194", directory, events)
        rows = [json.loads(x) for x in open(events, encoding="utf-8").read().splitlines()]
        assert len(rows) == 1 and rows[0]["event"] == "worker_heartbeat", rows
        assert rows[0]["provider"] == "nvidia" and rows[0]["model"] == "minimax-m3.1" and rows[0]["cmd"] == "352-t-194", rows
        assert rows[0]["tokens_in"] == 4 and rows[0]["tokens_out"] == 2, rows
        assert "secret" not in json.dumps(rows)


def test_last_message_time_is_read_in_seconds():
    with tempfile.TemporaryDirectory() as directory:
        fake_storage(directory, [("s1", "nvidia", "m", {"input": 1, "output": 1, "reasoning": 0, "cache": {"read": 0, "write": 0}})])
        c = sqlite3.connect(os.path.join(directory, "opencode.db")); c.execute("update message set time_created = 1795629000123"); c.commit(); c.close()
        snap = ot.collect(directory)
        assert snap["last_ts"] == 1795629000, snap
        events = os.path.join(directory, "events.jsonl")
        assert ot.beat("x", directory, events)["last_msg_ts"] == 1795629000
        assert ot.collect(os.path.join(directory, "missing"))["last_ts"] == 0


test_collect_reads_only_latest_session_counters()
test_last_message_time_is_read_in_seconds()
test_beat_writes_one_heartbeat_only()
test_probe_writes_heartbeat_end_and_one_run_row()
test_missing_storage_degrades_without_exception()
print("opencode_telemetry ok")
