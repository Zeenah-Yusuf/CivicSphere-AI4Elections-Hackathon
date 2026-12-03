"""The cross-module demo scene. Needs the server running and ADMIN_KEY in .env."""
import uuid

import httpx

from app.core.config import settings

B, PU = "http://127.0.0.1:8000/v1", "SIM-00001"
H = {"X-API-Key": settings.ADMIN_KEY}
kinds = lambda r: [a["kind"] for a in r["advisories"]]

with httpx.Client(timeout=60) as c:
    print("1 advisories before:", kinds(c.get(f"{B}/units/{PU}/spine").json()))
    cl = c.post(f"{B}/claim", json={"text": "I heard voting is cancelled at this polling unit", "language": "en", "pu_id": PU,
                                    "channel": "whatsapp", "media_attached": True, "spread_estimate": 90}).json()
    print("2 claim queued:", cl["status"], "| priority", cl["priority"], "| item", cl["review_item_id"])
    a = c.post(f"{B}/ask", json={"text": "Where can I vote?", "language": "en", "pu_id": PU}).json()
    print("3 voter answer now carries advisories:", kinds(a))
    rep = {"operation_id": str(uuid.uuid4()), "pu_id": PU, "category": "queue_management",
           "description": "Very long queue and no shade", "client_timestamp": "2030-01-15T07:00:00Z"}
    r1, r2 = c.post(f"{B}/report", json=rep).json(), c.post(f"{B}/report", json=rep).json()
    print("4 report:", r1["status"], r1["receipt"], "| resend:", r2["status"])
    q = c.get(f"{B}/queue", params={"pu_id": PU}).json()
    print("5 one queue, many modules:", [(i["id"], i["module"], i["priority"]) for i in q["items"]])
    item = next(i for i in q["items"] if i["module"] == "claim")
    print("6 resolved:", c.post(f"{B}/queue/{item['id']}/resolve", headers=H,
                                json={"decision": "confirmed", "note": "Checked with official channel"}).json())
    print("7 advisories after:", kinds(c.get(f"{B}/units/{PU}/spine").json()))
    obs = next(i for i in q["items"] if i["module"] == "observe")
    print("7b observer item resolved:", c.post(f"{B}/queue/{obs['id']}/resolve", headers=H, json={"decision": "confirmed", "note": "Acted on"}).json()["status"])
    print("8 receipt status:", c.get(f"{B}/receipt/{r1['receipt']}").json()["status"])
    print("9 chain:", c.get(f"{B}/verify-chain").json())
