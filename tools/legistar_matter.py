"""Dump one Legistar matter: core fields, legislative history, attachments, and resolution text.

Usage: python tools/legistar_matter.py <client> <matter_id> [--save DIR]
With --save, writes the raw JSON responses to DIR/<client>-<matter_id>-*.json.
"""
import json, os, re, sys, time, urllib.request, html

UA = "ppi-research/0.1 (Claude Code)"
BASE = "https://webapi.legistar.com/v1"

def get(path):
    req = urllib.request.Request(f"{BASE}/{path}", headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    time.sleep(0.5)
    return data

def strip_rtf_html(s):
    s = re.sub(r"<[^>]+>", " ", s or "")
    return re.sub(r"\s+", " ", html.unescape(s)).strip()

if __name__ == "__main__":
    client, mid = sys.argv[1], sys.argv[2]
    save = sys.argv[sys.argv.index("--save") + 1] if "--save" in sys.argv else None
    out = {"matter": get(f"{client}/matters/{mid}"),
           "histories": get(f"{client}/matters/{mid}/histories"),
           "attachments": get(f"{client}/matters/{mid}/attachments"),
           "versions": get(f"{client}/matters/{mid}/versions")}
    texts = []
    for v in out["versions"]:
        t = get(f"{client}/matters/{mid}/texts/{v['Key']}")
        texts.append(t)
    out["texts"] = texts
    if save:
        os.makedirs(save, exist_ok=True)
        with open(os.path.join(save, f"{client}-{mid}.json"), "w") as f:
            json.dump(out, f, indent=1)
    m = out["matter"]
    print("FILE", m["MatterFile"], "| NAME", m.get("MatterName"), "| TYPE", m.get("MatterTypeName"),
          "| STATUS", m.get("MatterStatusName"), "| INTRO", m.get("MatterIntroDate"),
          "| AGENDA", m.get("MatterAgendaDate"), "| PASSED", m.get("MatterPassedDate"),
          "| ENACTMENT", m.get("MatterEnactmentNumber"))
    print("TITLE", m["MatterTitle"])
    print("\nHISTORY")
    for h in out["histories"]:
        print(" ", (h.get("MatterHistoryActionDate") or "")[:10], h.get("MatterHistoryActionBodyName"), "|",
              h.get("MatterHistoryActionName"), "|", h.get("MatterHistoryPassedFlagName"),
              "| tally", h.get("MatterHistoryTally"), "| event", h.get("MatterHistoryEventId"))
    print("\nATTACHMENTS")
    for a in out["attachments"]:
        print(" ", a.get("MatterAttachmentName"), "|", a.get("MatterAttachmentHyperlink"))
    for t in texts:
        print("\nTEXT (version", t.get("MatterTextVersion"), ")")
        print(strip_rtf_html(t.get("MatterTextPlain") or t.get("MatterTextRtf"))[:6000])
