"""Build derived outputs from the canonical JSONL files.

  crm/build/crm.sqlite      queryable copy (tables per entity + person_systems view)
  app/dist/dd-crm.html      single self-contained search app (data inlined) for
                            desktop / iPad / iPhone. Contains customer contact data:
                            keep it private.

Both outputs are rebuilt on every run and are git-ignored; the JSONL files are the source of truth.
"""
import datetime, json, sqlite3, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from crmlib import ENTITIES, ID_KEY, ROOT, Store  # noqa: E402

REPO = ROOT.parent


def build_sqlite(st, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        path.unlink()
    c = sqlite3.connect(path)
    for e in ENTITIES:
        recs = list(st.t[e].values())
        cols = sorted({k for r in recs for k in r}) or [ID_KEY[e]]
        c.execute(f'create table "{e}" ({", ".join(f"[{k}]" for k in cols)})')
        for r in recs:
            vals = [json.dumps(r[k], ensure_ascii=False) if isinstance(r.get(k), (list, dict)) else r.get(k) for k in cols]
            c.execute(f'insert into "{e}" values ({",".join("?" * len(cols))})', vals)
    c.execute("create table person_systems (email, sn, role, confidence, source)")
    for s in st.t["systems"].values():
        for p in s.get("people", []):
            c.execute("insert into person_systems values (?,?,?,?,?)",
                      (p["email"], s["sn"], p.get("role"), p.get("confidence"), p.get("source")))
    c.commit()
    c.close()


def build_app(st, out):
    tpl = (REPO / "app" / "index.html").read_text()
    data = {e: list(st.t[e].values()) for e in ENTITIES}
    logs = sorted((ROOT / "logs").glob("*.md"))
    data["meta"] = {"built_at": datetime.datetime.now().isoformat(timespec="minutes"),
                    "last_run": logs[-1].stem if logs else None}
    blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = tpl.replace('<script src="data.js"></script>', f"<script>window.CRM={blob};</script>")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html)
    (REPO / "app" / "data.js").write_text(f"window.CRM={blob};\n")


if __name__ == "__main__":
    st = Store()
    build_sqlite(st, ROOT / "build" / "crm.sqlite")
    build_app(st, REPO / "app" / "dist" / "dd-crm.html")
    print("built", st.summary())
