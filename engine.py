"""Deterministic rule resolution. No LLM decides what is current."""
AUDIENCE = {"ug": {"all", "ug"}, "cse": {"all", "ug", "cse"}, "mtech": {"all"}}

def resolve(rules, topic, audience, as_of):
    """as_of and dates are ISO strings."""
    mine = [r for r in rules if r["topic"] == topic and r["scope"] in AUDIENCE[audience]]
    active = [r for r in mine if r["effective"] <= as_of]
    replaced = {d for r in active if r["approved"] for d in r["supersedes"]}
    live = [r for r in active if r["doc"] not in replaced]
    status = ("not_found" if not live else
              "conflict" if len({r["value"].strip().lower() for r in live}) > 1 else "current")
    return {"topic": topic, "status": status, "applicable": live,
            "replaced": [r for r in active if r["doc"] in replaced],
            "scheduled": [r for r in mine if r["effective"] > as_of]}
