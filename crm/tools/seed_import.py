"""One-time / repeatable seed import into the canonical CRM data files.

Sources (all read-only):
  --warehouse  Lynx Sales Dashboard SQLite (accounts, installed_systems, crm_contacts,
               system_contact_roles, state_regions)
  --gmail      people.json produced by aggregating Gmail search metadata per customer domain
  --quotes     estimates_all.json (Zoho Books quote list pages, combined)

Writes/merges crm/data/*.jsonl. Existing records are kept; seed values only fill
fields that are empty, so manual edits and /dd-crm updates are never overwritten.
"""
import argparse, json, re, sqlite3, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from crmlib import Store, norm_name, slug  # noqa: E402

TARGET_DOMAINS = {
    "abbvie.com": "AbbVie",
    "pfizer.com": "Pfizer",
    "sanofi.com": "Sanofi",
    "astrazeneca.com": "AstraZeneca",
    "alexion.com": "Alexion (AstraZeneca Rare Disease)",
    "proteininnovation.org": "Harvard Institute for Protein Innovation",
}
# warehouse canonical_name -> our account name, where they differ
ACCOUNT_ALIASES = {
    "abbvie": "AbbVie", "astrazeneca": "AstraZeneca", "sanofi genzyme": "Sanofi",
    "harvard institute for protein innovation": "Harvard Institute for Protein Innovation",
}
STATE_RE = re.compile(r"\b([A-Z]{2})\s+\d{5}")


def region_for(location, label, states):
    m = STATE_RE.search(location or "")
    if m and m.group(1) in states:
        return states[m.group(1)], "verified"
    lab = label or ""
    if "(E)" in lab and "(W)" not in lab:
        return "Eastern", "inferred"
    if "(W)" in lab and "(E)" not in lab:
        return "Western", "inferred"
    return "Unknown", "needs_review"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--warehouse")
    ap.add_argument("--gmail")
    ap.add_argument("--quotes")
    a = ap.parse_args()
    st = Store()

    for dom, name in TARGET_DOMAINS.items():
        acc = st.upsert("accounts", slug(name), {"name": name, "type": "customer"})
        acc.setdefault("domains", [])
        if dom not in acc["domains"]:
            acc["domains"].append(dom)

    if a.warehouse:
        c = sqlite3.connect(a.warehouse)
        states = {r[0]: r[1] for r in c.execute("select state_code, region from state_regions")}
        acc_name = {}
        for aid, cname, atype in c.execute("select account_id, canonical_name, account_type from accounts"):
            name = ACCOUNT_ALIASES.get(norm_name(cname), cname)
            acc_name[aid] = name
            st.upsert("accounts", slug(name), {"name": name, "type": atype or "customer", "warehouse_ids": [aid]})
        sys_ids = {}
        for row in c.execute("""select installed_system_id, system_serial_number, account_id, account_label,
                 system_status, instrument_configuration, instrument_location, install_date, last_known_pm,
                 raw_json from installed_systems"""):
            isid, sn, aid, label, status, cfg, loc, inst, pm, raw = row
            raw = json.loads(raw or "{}")
            account = slug(acc_name.get(aid, label or "unknown"))
            region, rconf = region_for(loc, label, states)
            site_id = None
            if loc:
                site_id = slug(f"{account}-{loc}")[:80]
                st.upsert("sites", site_id, {"account": account, "address": loc.strip(),
                                             "region": region, "region_confidence": rconf,
                                             "source": "warehouse:installed_systems"})
            sys_ids[isid] = sn
            st.upsert("systems", sn.strip().upper(), {
                "account": account, "account_label": label, "site": site_id, "region": region,
                "configuration": cfg, "status": status, "install_date": inst, "last_known_pm": pm,
                "salesorder": raw.get("salesorder_number"), "contract_end": raw.get("contract_end_date"),
                "contract_status": raw.get("contract_status"), "source": "warehouse:installed_systems",
                "people": []})
            em = (raw.get("user_email") or "").strip().lower()
            if em and "@" in em:
                st.link_person_system(em, sn.strip().upper(), "user", "verified", "warehouse:service_tracker")
        for cid, aid, name, email, phone, title, role in c.execute(
                "select contact_id, account_id, display_name, normalized_email, phone, job_title, role from crm_contacts"):
            if not email:
                continue
            st.upsert("people", email, {"name": name, "account": slug(acc_name.get(aid, "")) if aid else None,
                                        "title": title, "phone": phone, "sources": ["warehouse:crm_contacts"]})
        for isid, cid, role in c.execute("select installed_system_id, contact_id, role from system_contact_roles"):
            em = c.execute("select normalized_email from crm_contacts where contact_id=?", (cid,)).fetchone()
            if em and em[0] and isid in sys_ids:
                st.link_person_system(em[0], sys_ids[isid].strip().upper(), role, "verified", "warehouse:system_contact_roles")

    if a.gmail:
        for p in json.load(open(a.gmail)):
            acc = TARGET_DOMAINS.get(p["domain"])
            if not acc or p.get("noise"):
                continue
            nm = p["name"]
            if "," in nm:  # "Last, First M"
                last, first = [x.strip() for x in nm.split(",", 1)]
                nm = f"{first} {last}"
            rec = st.upsert("people", p["email"], {
                "name": nm or None, "account": slug(acc), "email_confidence": "header_guess",
                "first_seen": p["first"], "last_seen": p["last"], "gmail_threads": p["threads"],
                "dd_contacts": p["dd"]})
            rec["first_seen"] = min(rec.get("first_seen") or "9999", p["first"])
            rec["last_seen"] = max(rec.get("last_seen") or "", p["last"])
            rec["gmail_threads"] = max(rec.get("gmail_threads") or 0, p["threads"])
            rec.setdefault("sources", [])
            if "gmail:metadata" not in rec["sources"]:
                rec["sources"].append("gmail:metadata")

    if a.quotes:
        targets = {norm_name(v): slug(v) for v in TARGET_DOMAINS.values()}
        targets.update({"abbvie chicago": "abbvie", "sanofi genzyme": "sanofi", "alexion": slug(TARGET_DOMAINS["alexion.com"])})
        for e in json.load(open(a.quotes)):
            comp = norm_name(e.get("company_name") or "")
            acc = next((v for k, v in targets.items() if k and (comp == k or comp.startswith(k.split()[0]))), None)
            if not acc and e.get("salesperson_name") != "Seth Rockwell":
                continue
            st.upsert("quotes", e["estimate_number"], {
                "date": e["date"], "customer_name": e["customer_name"], "company": e.get("company_name"),
                "account": acc or slug(e.get("company_name") or e["customer_name"]),
                "salesperson": e.get("salesperson_name"), "total": e.get("total"), "status": e.get("status"),
                "reference": e.get("reference_number"), "zoho_estimate_id": e["estimate_id"],
                "source": "zoho_books:estimates"})

    st.save()
    print(st.summary())


if __name__ == "__main__":
    main()
