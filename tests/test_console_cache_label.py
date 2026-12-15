"""T-034: a zero cache read is labelled as a provider data limit, not a misleading zero."""
import glob, os, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
H = os.path.join(ROOT, "project-template", "Claude", "hooks")
LABEL = "not reported by this provider"
bad = 0


def ok(condition, message):
    global bad
    print(("PASS " if condition else "FAIL ") + message)
    bad += 0 if condition else 1


pages = sorted(glob.glob(os.path.join(H, "agent-console*.html")))
ok(len(pages) == 8, "eight console pages carry the shared header")
for page in pages:
    text = open(page, encoding="utf-8").read()
    ok('(t.cache_read>0?n(t.cache_read):"%s")' % LABEL in text, os.path.basename(page) + ": zero cache read is labelled as not reported")

main = open(os.path.join(H, "agent-console.html"), encoding="utf-8").read()
ok('(t.cache_read>0?fmtNumber(t.cache_read):"%s")' % LABEL in main, "agent-console.html token card labels a zero cache read")

ps1 = open(os.path.join(H, "agent-console-tokens.ps1"), encoding="utf-8").read()
sh = open(os.path.join(H, "agent-console-tokens.sh"), encoding="utf-8").read()
ok("cache_read_input_tokens" in ps1 and "cache_read += [int64]$usage.cache_read_input_tokens" in ps1, "the PowerShell hook still reads cache_read_input_tokens")
ok("cache_read: ($u.cache_read_input_tokens // 0)" in sh and ".totals.cache_read += $d.cache_read" in sh, "the bash hook still reads cache_read_input_tokens")

doc = open(os.path.join(ROOT, "docs", "manual", "the-console.md"), encoding="utf-8").read()
html = open(os.path.join(H, "manual", "the-console.html"), encoding="utf-8-sig").read()
wiki = open(os.path.join(ROOT, "second-brain-template", "wiki", "kit", "the-console.md"), encoding="utf-8").read()
ok(LABEL in doc and LABEL in html and LABEL in wiki, "the data limit is documented in the manual source, its generated page and the kit wiki")

sys.exit(1 if bad else 0)
