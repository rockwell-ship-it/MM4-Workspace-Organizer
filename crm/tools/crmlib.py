"""Shared helpers for the DD CRM data files.

Canonical data = one JSONL file per entity in crm/data/, one record per line,
sorted by id, keys sorted. That keeps git diffs small and merges between
devices (iPad, iPhone, desktop) easy to reconcile.
"""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
ENTITIES = ["accounts", "sites", "people", "relationships", "systems", "quotes", "interactions", "questions"]
ID_KEY = {"accounts": "id", "sites": "id", "people": "email", "relationships": "id",
          "systems": "sn", "quotes": "number", "interactions": "id", "questions": "id"}
CONFIDENCE = ("verified", "user_stated", "inferred", "needs_review")
RANK = {"verified": 0, "user_stated": 0, "inferred": 1, "needs_review": 2}
SUFFIX = re.compile(r"\b(inc|llc|ltd|corp|corporation|company|co|pharmaceuticals?|therapeutics|plc|ag|sa|gmbh)\b")


# Account types. "channel" = buys our equipment on behalf of an end customer
# (distributor, leasing or finance company). Never the customer itself.
ACCOUNT_TYPES = ("customer", "prospect", "channel", "vendor", "partner", "internal")
RELATIONSHIP_TYPES = ("reports_to", "dotted_line", "same_team", "introduced_by", "purchaser_for",
                      "purchased_via", "works_at")


def norm_name(s):
    s = (s or "").lower()
    s = re.sub(r"\(.*?\)", " ", s)
    s = re.sub(r"[^a-z0-9 ]+", " ", s)
    s = SUFFIX.sub(" ", s)
    return re.sub(r"\s+", " ", s).strip()


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", norm_name(s)).strip("-") or "unknown"


def empty(v):
    return v is None or v == "" or v == [] or v == {}


class Store:
    def __init__(self, data_dir=DATA):
        self.dir = Path(data_dir)
        self.dir.mkdir(parents=True, exist_ok=True)
        self.t = {}
        for e in ENTITIES:
            f = self.dir / f"{e}.jsonl"
            recs = {}
            if f.exists():
                for line in f.read_text().splitlines():
                    if line.strip():
                        r = json.loads(line)
                        recs[r[ID_KEY[e]]] = r
            self.t[e] = recs
        self.changes = []

    def get(self, entity, key):
        return self.t[entity].get(key)

    def upsert(self, entity, key, fields, overwrite=False):
        """Create or update. By default only fills empty fields (never clobbers edits)."""
        k = ID_KEY[entity]
        key = key.lower() if entity == "people" else key
        rec = self.t[entity].get(key)
        if rec is None:
            rec = {k: key}
            self.t[entity][key] = rec
            self.changes.append(("add", entity, key))
        for f, v in fields.items():
            if empty(v):
                continue
            if f in ("warehouse_ids", "domains", "sources"):
                cur = rec.setdefault(f, [])
                for x in v:
                    if x not in cur:
                        cur.append(x)
            elif overwrite or empty(rec.get(f)):
                if rec.get(f) != v:
                    self.changes.append(("set", entity, key, f))
                rec[f] = v
        return rec

    def link_person_system(self, email, sn, role, confidence, source, note=None):
        email = email.lower()
        sysrec = self.t["systems"].get(sn) or self.upsert("systems", sn, {"people": []})
        people = sysrec.setdefault("people", [])
        for p in people:
            if p["email"] == email and p["role"] == role:
                if RANK.get(confidence, 9) < RANK.get(p.get("confidence"), 9):
                    p["confidence"], p["source"] = confidence, source
                return
        people.append({k: v for k, v in {"email": email, "role": role, "confidence": confidence,
                                         "source": source, "note": note}.items() if v})
        self.changes.append(("link", "systems", sn, email))
        self.upsert("people", email, {})

    def relate(self, a, b, rtype, confidence, source, note=None):
        rid = f"{a.lower()}|{rtype}|{b.lower()}"
        return self.upsert("relationships", rid, {"from": a.lower(), "to": b.lower(), "type": rtype,
                                                  "confidence": confidence, "source": source, "note": note})

    def save(self):
        for e, recs in self.t.items():
            f = self.dir / f"{e}.jsonl"
            lines = [json.dumps(recs[k], sort_keys=True, ensure_ascii=False) for k in sorted(recs)]
            f.write_text("\n".join(lines) + ("\n" if lines else ""))

    def summary(self):
        s = {e: len(v) for e, v in self.t.items()}
        s["changes"] = len(self.changes)
        return s
