"""Add an Agentforce Voice transfer to an exported Amazon Connect inbound flow.

Usage:
    python3 -I add_agentforce_transfer_to_connect_flow.py <export.json> <output.json> <+E164 number>
        [--prompt "Please hold while I connect you to our virtual assistant."] [--timeout 30]

Follows Salesforce Help "Configure Inbound Call Transfers Using PSTN" and "Configure Call
Escalation When Using PSTN". Expects the Sample SCV Inbound Flow shape: an
UpdateContactAttributes step that sets voiceCallId (after the createVoiceCall Lambda) leading
straight to a TransferToFlow (the SCV Omni-Channel subflow). Inserts:
    voiceCallId step -> MessageParticipant prompt -> TransferParticipantToThirdParty
    (ContinueFlowExecution = resume after the agent disconnects) -> existing TransferToFlow.
Call failure and timeout also go to the existing TransferToFlow. The input file is not changed.
"""
import argparse
import copy
import json
import re
import sys
import uuid


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("number")
    ap.add_argument("--prompt", default="Please hold while I connect you to our virtual assistant.")
    ap.add_argument("--timeout", default="30")
    a = ap.parse_args()

    if not re.fullmatch(r"\+[1-9]\d{6,14}", a.number):
        sys.exit("number must be E.164, e.g. +12255551234")
    if a.src == a.dst:
        sys.exit("write to a new file; the original export must stay unchanged")

    flow = json.load(open(a.src))
    out = copy.deepcopy(flow)
    actions = out["Actions"]
    ids = {x["Identifier"] for x in actions}

    set_vc = [x for x in actions if x["Type"] == "UpdateContactAttributes"
              and "voiceCallId" in x.get("Parameters", {}).get("Attributes", {})]
    to_flow = [x for x in actions if x["Type"] == "TransferToFlow"]
    if len(set_vc) != 1 or len(to_flow) != 1:
        sys.exit("unexpected flow shape: need exactly one voiceCallId step and one TransferToFlow")
    set_vc, to_flow = set_vc[0], to_flow[0]
    if any(x["Type"] == "TransferParticipantToThirdParty" for x in actions):
        sys.exit("flow already has a Transfer to phone number block; edit it in the console instead")
    omni = to_flow["Identifier"]
    if set_vc["Transitions"].get("NextAction") != omni:
        sys.exit("the voiceCallId step doesn't lead straight to the Omni-Channel subflow")

    prompt_id, transfer_id = str(uuid.uuid4()), str(uuid.uuid4())
    actions.append({
        "Parameters": {"Text": a.prompt},
        "Identifier": prompt_id,
        "Type": "MessageParticipant",
        "Transitions": {"NextAction": transfer_id,
                        "Errors": [{"NextAction": transfer_id, "ErrorType": "NoMatchingError"}]},
    })
    actions.append({
        "Parameters": {"ThirdPartyPhoneNumber": a.number,
                       "ThirdPartyConnectionTimeLimitSeconds": a.timeout,
                       "ContinueFlowExecution": "True"},
        "Identifier": transfer_id,
        "Type": "TransferParticipantToThirdParty",
        "Transitions": {"NextAction": omni,
                        "Errors": [{"NextAction": omni, "ErrorType": e}
                                   for e in ("CallFailed", "ConnectionTimeLimitExceeded", "NoMatchingError")]},
    })
    set_vc["Transitions"]["NextAction"] = prompt_id

    meta = out.setdefault("Metadata", {})
    meta["name"] = (meta.get("name") or "Inbound") + " - to Agentforce Voice"
    meta.pop("hash", None)
    pos = meta.setdefault("ActionMetadata", {})
    base = pos.get(omni, {}).get("position", {"x": 0, "y": 0})
    pos[prompt_id] = {"position": {"x": base["x"], "y": base["y"] + 420}}
    pos[transfer_id] = {"position": {"x": base["x"] + 240, "y": base["y"] + 420}}

    all_ids = ids | {prompt_id, transfer_id}
    for x in actions:
        t = x.get("Transitions", {})
        for n in [t.get("NextAction")] + [e.get("NextAction") for e in t.get("Errors", [])] \
                + [c.get("NextAction") for c in t.get("Conditions", [])]:
            if n and n not in all_ids:
                sys.exit(f"dangling transition {n}")

    json.dump(out, open(a.dst, "w"), indent=2)
    print(json.dumps({"written": a.dst, "prompt": prompt_id, "transfer": transfer_id, "resumesTo": omni}))


if __name__ == "__main__":
    main()
