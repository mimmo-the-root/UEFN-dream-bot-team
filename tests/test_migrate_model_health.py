import json, os, sys, tempfile
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import migrate_model_health as mig
import model_health as mh


def write(p, obj):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f)


def test_normalize_old_schema():
    k, r = mig.normalize_record("groq/llama", {"provider":"groq","model":"llama","state":"quota_429","last_test":100})
    assert k == "groq/llama"
    assert r["state"] == "failing"
    assert r["error_class"] == "quota_429"
    assert r["provider"] == "groq" and r["model"] == "llama"
    assert r["last_test"] == 100


def test_merge_newest_wins_preserves_critical():
    older = mh._new("p","m")
    older.update({"state":"working","error_class":"","last_test":100,"next_test":200,"paid":False,"tool_call_ok":True,"tests_count":2,"successes":2})
    newer = mh._new("p","m")
    newer.update({"state":"failing","error_class":"timeout","last_test":300,"next_test":999,"paid":False,"tool_call_ok":False,"tests_count":3,"fail_streak":1})
    merged = mig.merge_record(older, newer)
    assert merged["state"] == "failing"
    assert merged["last_test"] == 300
    assert merged["next_test"] == 999
    assert merged["paid"] is False
    assert merged["tool_call_ok"] is False
    # missing critical field in newer preserved from older (normalized missing -> None)
    _, older_n = mig.normalize_record("p/m", older)
    _, newer2_n = mig.normalize_record("p/m", {"provider":"p","model":"m","state":"failing","error_class":"server_5xx","last_test":400,"tests_count":1,"fail_streak":1})
    merged2 = mig.merge_record(older_n, newer2_n)
    assert merged2["next_test"] == 200
    assert merged2["paid"] is False
    assert merged2["tool_call_ok"] is True


def test_quota429_preserved():
    a = mh._new("p","m"); a.update({"state":"failing","error_class":"quota_429","last_test":100,"tests_count":1})
    b = mh._new("p","m"); b.update({"state":"untested","error_class":"","last_test":50})
    m = mig.merge_record(a,b)
    assert m["state"] == "failing" and m["error_class"] == "quota_429"


def test_plan_and_apply_dry_run(tmp_path=None):
    td = tempfile.mkdtemp()
    try:
        console = os.path.join(td, "console.json")
        kit = os.path.join(td, "kit.json")
        target = os.path.join(td, "home", ".dream-router", "model-health.json")
        write(console, {
            "p/a": {"provider":"p","model":"a","state":"working","last_test":100,"next_test":200,"tests_count":1,"successes":1,"paid":False,"tool_call_ok":True},
            "p/b": {"provider":"p","model":"b","state":"quota_429","last_test":100,"next_test":300,"tests_count":1},
        })
        write(kit, {
            "p/a": {"provider":"p","model":"a","state":"failing","error_class":"timeout","last_test":50,"next_test":60,"tests_count":1,"fail_streak":1},
            "p/c": {"provider":"p","model":"c","state":"untested","last_test":None,"next_test":0,"tests_count":0},
        })
        p = mig.plan([console, kit], target)
        assert p["target_exists"] is False
        assert p["merged_total"] == 3
        assert p["after"]["p"]["total"] == 3
        assert p["after"]["p"]["working"] == 1
        assert p["after"]["p"]["failing"] == 1  # quota429 normalized
        assert p["after"]["p"]["untested"] == 1
        assert p["changed_state"] == 3  # vs empty target
        # dry-run: no file written
        assert not os.path.exists(target)
        # apply
        backups = mig.apply(p, date_str="2099-01-01")
        assert os.path.exists(target)
        merged = json.load(open(target, encoding="utf-8"))
        assert merged["p/a"]["state"] == "working"  # console newer
        assert merged["p/b"]["error_class"] == "quota_429"
        assert merged["p/b"]["state"] == "failing"
        assert "p/c" in merged
        # backups contain source backups
        assert len(backups) == 2
        for b in backups:
            assert os.path.exists(b)
            assert ".before-migration-2099-01-01" in b
        # re-run apply creates second backup, no source deletion
        backups2 = mig.apply(mig.plan([console, kit], target), date_str="2099-01-01")
        assert any(b.endswith("-2") or "-2" in b for b in backups2)
        assert os.path.exists(console)
        assert os.path.exists(kit)
    finally:
        import shutil
        shutil.rmtree(td, ignore_errors=True)


def test_missing_source_is_empty():
    td = tempfile.mkdtemp()
    try:
        p = mig.plan([os.path.join(td,"nope.json")], os.path.join(td,"target.json"))
        assert p["merged_total"] == 0
        assert p["sources"][0][2] == 0
    finally:
        import shutil
        shutil.rmtree(td, ignore_errors=True)


# run
tests = [test_normalize_old_schema, test_merge_newest_wins_preserves_critical, test_quota429_preserved,
         test_plan_and_apply_dry_run, test_missing_source_is_empty]
for t in tests:
    t()
    print("ok  ", t.__name__)
print("test_migrate_model_health: ok (%d tests)" % len(tests))
