"""Router hardening (CodeQL): header values cannot split a response, the transcript finder is linear, Origin must match exactly."""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, os.path.join(HERE, "..", "user-level-hooks")):
    if os.path.isfile(os.path.join(p, "dream_router.py")):
        sys.path.insert(0, p)
import tempfile
os.environ["DREAM_ROUTER_HOME"] = tempfile.mkdtemp()
import dream_router as dr

def check(ok, what):
    print(("PASS " if ok else "FAIL ") + what)
    assert ok, what

# 1. response splitting: no CR/LF/control char survives in a header name or value
for bad in ("claude-plan/x\r\nSet-Cookie: a=b", "a\nb", "a\rb", "a\x00b", "a\x7fb"):
    v = dr._hv(bad)
    check(not any(c in v for c in "\r\n\x00\x7f"), "header value cleaned: %r" % bad)
check(dr._hv("text/event-stream") == "text/event-stream", "a normal value is unchanged")
check(dr._hv(42) == "42", "non-string values are accepted")

# 2. Origin: a trailing newline must not pass the allow-list
check(dr.ALLOWED_ORIGINS.match("http://127.0.0.1:8787"), "local origin accepted")
check(dr.ALLOWED_ORIGINS.match("http://localhost"), "localhost accepted")
check(not dr.ALLOWED_ORIGINS.match("http://localhost\nX: y"), "origin with a newline refused")
check(not dr.ALLOWED_ORIGINS.match("http://127.0.0.1.evil.com"), "look-alike origin refused")

# 3. transcript finder: same meaning as the old regex, and linear
R = dr.TRANSCRIPT_RX
check(R.search("a<transcript>hello</transcript>b").group(1) == "hello", "search finds the inner text")
check(R.search("no tags") is None and R.search("<transcript>open only") is None, "no match without both tags")
check(R.sub(lambda m: "<transcript>" + m.group(1).upper() + "</transcript>", "x<transcript>a</transcript>y<transcript>b</transcript>z")
      == "x<transcript>A</transcript>y<transcript>B</transcript>z", "sub replaces every block, keeps the rest")
check(R.sub(lambda m: "X", "keep <transcript>unclosed") == "keep <transcript>unclosed", "an unclosed opener stays as it is")
big = "<transcript>" * 60000
t = time.time(); R.search(big); R.sub(lambda m: "", big)
check(time.time() - t < 1.0, "60000 openers without a closer: linear time (%.3fs)" % (time.time() - t))
print("ok router_security")
