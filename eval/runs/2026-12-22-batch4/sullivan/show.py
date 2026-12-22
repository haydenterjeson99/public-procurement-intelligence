import json,sys
for m in json.load(open(sys.argv[1])):
    print(m["MatterId"],m["MatterFile"],(m.get("MatterIntroDate") or "")[:10],m.get("MatterTypeName"),m.get("MatterStatusName"),"|",(m.get("MatterTitle") or "")[:400])
