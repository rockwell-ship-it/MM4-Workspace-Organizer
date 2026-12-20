"""Apply a facts file (crm/facts/*.json) to the canonical data and append a log entry.

A facts file is the audit trail for every enrichment: each fact names its source
(Gmail thread id, Zoho quote, or "user_stated") and a confidence. /dd-crm writes
one facts file per run; this script merges it, so every change can be traced.

Facts file shape:
{
  "run": "2026-12-20-abbvie-pilot", "summary": "...",
  "sites":   [{"id":..., "account":..., "name":..., "address":..., "region":..., "confidence":..., "source":...}],
  "people":  [{"email":..., "fields": {...}, "confidence":..., "source":...}],
  "systems": [{"sn":..., "fields": {...}, "source":...}],
  "links":   [{"email":..., "sn":..., "role":..., "confidence":..., "source":..., "note":...}],
  "accounts": [{"id":..., "name":..., "type": "customer|prospect|channel|vendor|partner", "channel_kind":..., ...}],
  "relationships": [{"from":..., "to":..., "type": "reports_to|dotted_line|introduced_by|same_team|purchaser_for|purchased_via", ...}],
  "questions": [{"id":..., "topic":..., "question":..., "options": [...], "about": [...], "status": "open", "source":...}],
  "interactions": [{"id": thread_id, "date":..., "subject":..., "people": [...], "sns": [...], "summary":..., "source":...}]
}
"""
import datetime, json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from crmlib import ROOT, Store  # noqa: E402


def apply(path, store):
    f = json.loads(Path(path).read_text())
    n0 = len(store.changes)
    for a in f.get("accounts", []):
        store.upsert("accounts", a["id"], {k: v for k, v in a.items() if k != "id"}, overwrite=True)
    for q in f.get("questions", []):
        # An answer (from the app's "Export answers") closes the question; /dd-crm then turns it into facts.
        store.upsert("questions", q["id"], {k: v for k, v in q.items() if k != "id"},
                     overwrite=q.get("status") == "answered")
    for s in f.get("sites", []):
        store.upsert("sites", s["id"], {k: v for k, v in s.items() if k != "id"}, overwrite=True)
    for p in f.get("people", []):
        fields = dict(p.get("fields", {}))
        fields["confidence"] = p.get("confidence")
        rec = store.upsert("people", p["email"], fields, overwrite=True)
        src = rec.setdefault("sources", [])
        if p.get("source") and p["source"] not in src:
            src.append(p["source"])
    for s in f.get("systems", []):
        rec = store.upsert("systems", s["sn"], s.get("fields", {}), overwrite=True)
        rec.setdefault("people", [])
    for l in f.get("links", []):
        store.link_person_system(l["email"], l["sn"], l.get("role", "user"), l["confidence"], l["source"], l.get("note"))
    for r in f.get("relationships", []):
        store.relate(r["from"], r["to"], r["type"], r["confidence"], r["source"], r.get("note"))
    for i in f.get("interactions", []):
        store.upsert("interactions", i["id"], {k: v for k, v in i.items() if k != "id"}, overwrite=True)
    return f, len(store.changes) - n0


def log(f, nchanges, path):
    day = datetime.date.today().isoformat()
    lf = ROOT / "logs" / f"{day}.md"
    lf.parent.mkdir(exist_ok=True)
    head = "" if lf.exists() else f"# CRM update log {day}\n\n"
    counts = {k: len(f.get(k, [])) for k in ("accounts", "questions", "sites", "people", "systems", "links", "relationships", "interactions")}
    with lf.open("a") as h:
        h.write(f"{head}## {f.get('run', Path(path).stem)}\n\n{f.get('summary', '')}\n\n"
                f"- facts file: `{Path(path).relative_to(ROOT)}`\n- facts: {counts}\n- field changes: {nchanges}\n\n")


if __name__ == "__main__":
    st = Store()
    for p in sys.argv[1:]:
        f, n = apply(p, st)
        log(f, n, Path(p).resolve())
        print(p, "->", n, "changes")
    st.save()
    print(st.summary())
