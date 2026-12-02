"""Remove one spoken prompt (MessageParticipant) from an exported Amazon Connect flow.

Usage:
    python3 -I remove_connect_prompt.py <export.json> <output.json> "<exact prompt text>"
    python3 -I remove_connect_prompt.py <export.json> --list

--list prints every MessageParticipant text so you can find test prompts such as
"Welcome to filebased flow". Removing re-points every transition (and StartAction) that led to
the prompt to the prompt's own NextAction, deletes the block and its layout entry, and checks
that no transition dangles. The input file is never changed.
"""
import json
import sys


def targets(t):
    return [t.get("NextAction")] + [e.get("NextAction") for e in t.get("Errors", []) + t.get("Conditions", [])]


def main():
    if len(sys.argv) == 3 and sys.argv[2] == "--list":
        flow = json.load(open(sys.argv[1]))
        for a in flow["Actions"]:
            if a["Type"] == "MessageParticipant":
                start = " (start)" if a["Identifier"] == flow["StartAction"] else ""
                print(f'{a["Identifier"]}{start}: {a["Parameters"].get("Text") or a["Parameters"]}')
        return
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    src, dst, text = sys.argv[1:]
    if src == dst:
        sys.exit("write to a new file; the original export must stay unchanged")
    flow = json.load(open(src))
    hits = [a for a in flow["Actions"] if a["Type"] == "MessageParticipant"
            and (a["Parameters"].get("Text") or "").strip() == text.strip()]
    if len(hits) != 1:
        sys.exit(f"expected exactly one prompt with that text, found {len(hits)}; use --list")
    pid, nxt = hits[0]["Identifier"], hits[0]["Transitions"].get("NextAction")
    if not nxt:
        sys.exit("the prompt has no NextAction; edit it in the console instead")
    if flow["StartAction"] == pid:
        flow["StartAction"] = nxt
    for a in flow["Actions"]:
        t = a.get("Transitions", {})
        if t.get("NextAction") == pid:
            t["NextAction"] = nxt
        for e in t.get("Errors", []) + t.get("Conditions", []):
            if e.get("NextAction") == pid:
                e["NextAction"] = nxt
    flow["Actions"] = [a for a in flow["Actions"] if a["Identifier"] != pid]
    meta = flow.get("Metadata", {})
    meta.get("ActionMetadata", {}).pop(pid, None)
    meta.pop("hash", None)
    ids = {a["Identifier"] for a in flow["Actions"]}
    bad = [n for a in flow["Actions"] for n in targets(a.get("Transitions", {})) if n and n not in ids]
    if bad or flow["StartAction"] not in ids:
        sys.exit(f"dangling transitions after removal: {bad}")
    json.dump(flow, open(dst, "w"), indent=2)
    print(json.dumps({"written": dst, "removed": pid, "now_goes_to": nxt}))


if __name__ == "__main__":
    main()
