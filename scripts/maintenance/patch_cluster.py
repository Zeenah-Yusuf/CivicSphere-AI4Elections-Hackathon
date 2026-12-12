"""Two safety rules for reports, both inside the human review queue (nothing is sent anywhere):
1. Intimidation reports always get severity 3 or more, so reviewers see threats to people early.
2. When CLUSTER_MIN or more open reports come from one polling unit within CLUSTER_WINDOW_HOURS, they all move
   to the top of the reviewer queue with a "[Cluster: n open reports at this unit ...]" label.
Run from the backend folder (laptop and VM):  python scripts/maintenance/patch_cluster.py   (safe to run twice)"""
import pathlib
import sys

svc = pathlib.Path("app/services/observe_service.py")
cfg = pathlib.Path("app/core/config.py")
s = svc.read_text(encoding="utf-8")
c = cfg.read_text(encoding="utf-8")

if "_flag_cluster" in s:
    print("observe_service: already patched")
else:
    steps = [
        ("from datetime import datetime, timezone\n",
         "import re\nfrom datetime import datetime, timedelta, timezone\n"),
        ("from app.core import audit\n",
         "from app.core import audit\nfrom app.core.config import settings\n"),
        ("\n\nasync def file_report(",
         '''

SAFETY_CATEGORIES = {"intimidation"}


async def _flag_cluster(db: AsyncSession, pu_id: str) -> None:
    """Several open reports from one polling unit in a short time: move them to the top of the reviewer queue
    and label them. Reviewers still decide what to do; nothing is sent to anyone automatically."""
    since = datetime.utcnow() - timedelta(hours=settings.CLUSTER_WINDOW_HOURS)
    items = (await db.execute(select(ReviewItem).where(
        ReviewItem.source_module == "observe", ReviewItem.pu_id == pu_id, ReviewItem.status == "open",
        ReviewItem.created_at >= since))).scalars().all()
    n = len(items)
    if n < settings.CLUSTER_MIN:
        return
    label = f"[Cluster: {n} open reports at this unit in {settings.CLUSTER_WINDOW_HOURS} h] "
    for it in items:
        it.priority = max(it.priority, 1.0)
        it.summary = label + re.sub(r"^\\[Cluster: [^\\]]*\\] ", "", it.summary)
    await db.flush()
    await audit.append(db, "observe", "report_cluster", {"pu_id": pu_id, "open_reports": n})


async def file_report('''),
        ('        severity = triage.predict(op["category"], desc)[0]\n',
         '        severity = triage.predict(op["category"], desc)[0]\n'
         '    if op["category"] in SAFETY_CATEGORIES:\n'
         '        severity = max(severity, 3)  # threats to people always reach reviewers early\n'),
        ('"incident_id": incident_id, "pu_id": unit.pu_id, "category": op["category"], "severity": severity})\n',
         '"incident_id": incident_id, "pu_id": unit.pu_id, "category": op["category"], "severity": severity})\n'
         '    await _flag_cluster(db, unit.pu_id)\n'),
    ]
    for old, new in steps:
        if s.count(old) != 1:
            sys.exit(f"observe_service: anchor not found exactly once, nothing changed: {old.strip()[:60]}")
        s = s.replace(old, new, 1)
    svc.write_text(s, encoding="utf-8")
    print("observe_service: added the intimidation floor and report clusters")

if "CLUSTER_MIN" in c:
    print("config: already has CLUSTER_MIN")
else:
    anchor = "    EVIDENCE_DIR"
    if anchor not in c:
        sys.exit("config: EVIDENCE_DIR not found; add CLUSTER_MIN: int = 3 and CLUSTER_WINDOW_HOURS: int = 2 by hand")
    c = c.replace(anchor, "    CLUSTER_MIN: int = 3\n    CLUSTER_WINDOW_HOURS: int = 2\n" + anchor, 1)
    cfg.write_text(c, encoding="utf-8")
    print("config: added CLUSTER_MIN = 3 and CLUSTER_WINDOW_HOURS = 2")
