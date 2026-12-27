import sys; sys.path.insert(0, ".")
from engine import resolve
def rule(doc, value, eff, scope="ug", sup=(), ok=True):
    return dict(topic="t", doc=doc, value=value, effective=eff, scope=scope, supersedes=list(sup), approved=ok)
base = [rule("A", "75", "2025-06-15"), rule("B", "80", "2025-11-10", sup=["A"])]
assert resolve(base, "t", "ug", "2025-10-01")["applicable"][0]["doc"] == "A"
assert resolve(base, "t", "ug", "2026-01-01")["applicable"][0]["doc"] == "B"
assert resolve(base, "t", "mtech", "2026-01-01")["status"] == "not_found"
assert resolve(base + [rule("C", "70", "2026-01-01", "cse")], "t", "cse", "2026-03-01")["status"] == "conflict"
base[1]["approved"] = False
assert resolve(base, "t", "ug", "2026-01-01")["status"] == "conflict"
print("engine tests passed")
