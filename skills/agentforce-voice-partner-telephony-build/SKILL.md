---
name: agentforce-voice-partner-telephony-build
description: >-
  End-to-end build of an Agentforce Service Agent for voice behind a partner telephony
  system (Amazon Connect, and the same pattern for Vonage/Genesys): retrieve a legacy
  Agent Builder agent, convert it to Agent Script, make it voice-ready (modality-aware
  replies, voice persona, keywords, fillers), wire a PSTN Agentforce Voice channel, an
  inbound Copilot RoutingFlow, an escalation RoutingFlow and the Telephony connection,
  change the Amazon Connect inbound flow to transfer to the agent and resume on
  escalation, clean test prompts out of the sample Amazon flows, route the rep leg through
  a Salesforce routing flow with a screen pop of the agent call, then verify with VoiceCall
  records. TRIGGER when the user wants to put an
  Agentforce agent on the phone behind Amazon Connect or another CCaaS, convert a legacy
  agent to Agent Script for voice, give a voice agent a persona or voice, set up
  transfer-to-human from a voice agent, edit an Amazon Connect flow to reach Agentforce,
  or check VoiceCall records after a voice test; also when removing unwanted prompts from
  Amazon Connect flows, adding a screen pop for reps after an Agentforce escalation, or
  looking up the Service Cloud Voice Lambda / Telephony Integration REST APIs. DO NOT TRIGGER for chat-only agents,
  native Agentforce Contact Center number setup with no partner telephony (use
  service-agentforce-contact-center-coordinate), or pure Agent Script syntax questions
  (use essential-skills:agentscript).
metadata:
  version: "1.1"
  created: "2026-12-02"
  updated: "2026-12-02"
  provenance: >-
    Built from one complete project (legacy SDO service agent -> Agent Script voice agent
    behind Amazon Connect, EMEA instance, US PSTN number), verified end to end with real
    calls on 2026-12-02. Salesforce Help articles quoted were read the same day.
  relatedSkills:
    - essential-skills:agentscript
    - essential-skills:afagent-metadata-helper
    - agentforce-adlc:agentforce-generate
    - salesforce-development:platform-metadata-retrieve
    - salesforce-development:platform-metadata-deploy
    - service-agentforce-channel-configure
    - service-agentforce-human-escalation-configure
---

<!--
Changelog
1.1 — Escalation path hardened from real calls (2026-12-02): rep RoutingFlow with a screen
      pop of the agent leg (assets/rep-routing-flow-with-screen-pop.flow-meta.xml; screen
      pops never go in the escalation flow), check that the Omni-Channel subflow's
      flowDevName exists, list and remove test prompts from the sample Amazon flows
      (scripts/remove_connect_prompt.py), Amazon import/export rules, Service Cloud Voice
      developer guide map (Lambdas, flows, Telephony Integration REST API), more
      VoiceCall verification checks.
1.0 — New skill (2026-12-02), from one complete build (legacy service agent → Agent Script
      voice agent behind Amazon Connect, PSTN channel), verified end to end with real
      calls: six phases (retrieve, convert, voice-ready, telephony, release, verify),
      references for each, scripts/add_agentforce_transfer_to_connect_flow.py and an
      escalation RoutingFlow template.
-->

# Agentforce voice agent behind partner telephony

Builds a working voice agent in six phases. Each phase ends in something you can check.
Read the matching reference file before each phase; they hold the exact syntax, errors
and fixes found on the first build.

| Phase | Outcome | Reference |
|---|---|---|
| 1. Retrieve | Legacy agent and dependencies in `force-app` | `references/legacy-to-agentscript.md` §1 |
| 2. Convert | New Agent Script agent deployed as a draft | `references/legacy-to-agentscript.md` §2–4 |
| 3. Voice-ready | Modality-aware replies, persona, voice settings | `references/voice-and-persona.md` |
| 4. Telephony | Channel, routing flows, Telephony connection, CCaaS flow | `references/telephony-amazon-connect.md` |
| 5. Release | Version published and activated by the user | below |
| 6. Verify | VoiceCall records prove every hop | `references/verification.md` |

## Rules that apply throughout

1. **Pull before every deploy.** The user also edits in Agent Builder, and the last save
   wins. List `AiAuthoringBundle` at API 68.0, pull the newest `<Agent>_N` in **metadata
   format**, diff with local, merge their changes first. Source-format retrieves of
   authoring bundles can report success and write nothing.
2. **Draft by default.** Deploying the `AiAuthoringBundle` creates a draft. Publishing
   creates a permanent version and activation changes what callers hear: both need the
   user's explicit go-ahead. Never run `sf agent publish` unasked.
3. **Keep `bundle-meta.xml` free of `<target>`** locally. Org copies of published bundles
   carry `<target>Agent.vN</target>`; don't copy that line back.
4. **Validate in three steps:** local compiler (`agentforce-generate/scripts/index-agent.mjs`),
   `sf agent validate authoring-bundle`, `sf project deploy start --dry-run`. The org is
   the authority when the local compiler disagrees (see voice reference).
5. **Read back after every write.** Query `BotVersion` status, `FlowDefinitionView.IsActive`,
   `MessagingChannel.IsActive`. Don't trust exit codes.
6. **Route CLI work through the owning skills.** In Salesforce projects a hook blocks raw
   `sf project retrieve/deploy`, `sf data query` and hand-written manifests that didn't go
   through `platform-metadata-retrieve`, `platform-metadata-deploy`, `platform-soql-query`
   and `platform-manifest-generate`. Invoke the skill, then run the command.
7. **Untrusted inputs.** Parse customer exports (CCaaS flow JSON, PDFs) with `python3 -I`
   and write changed copies to new files; never edit the original.

## Phase 1 — Retrieve the legacy agent

- Check `sourceApiVersion` in `sfdx-project.json` against the org API version.
- With an org on 68+ and a project on 66/67, retrieve with a **68.0 manifest** of
  `AiAgentDefinition`, `AiAgentDefinitionVersion:<Agent>#*` and `AiAuthoringBundle`, plus
  `--root-type-with-dependencies AiAgentDefinitionVersion`. Dependent flows and custom
  `GenAiFunction`s come along.
- A legacy agent has `agentDSLEnabled=false` and **no** `AiAuthoringBundle`; the
  "cannot be found" error for it is expected.
- Read the version XML: `localTopics` (scope, instructions, actions), `plannerSurfaces`
  (escalation route), `role`, `company`, `welcomeMessage`. Read every action's
  `input/output/schema.json` for exact names, types and `required` lists.

## Phase 2 — Convert to Agent Script

Follow `references/legacy-to-agentscript.md`. In short:
- `sf agent generate authoring-bundle --no-spec --name "<Label>" --api-name <Api_Name>`.
- Each legacy topic becomes a subagent; keep the router plus off-topic and ambiguous handlers.
- Copy every action's **`target`** and **`source`** from the legacy `invocationTarget` and
  `source`. Standard template actions fail in Builder without `source`.
- Bind the knowledge action's RAG inputs from a top-level `knowledge` block.
- Gate write actions on a record set from an action output, not on model judgement.
- Deploy the bundle (draft), then smoke-test with
  `sf agent preview start --authoring-bundle <Api_Name> --simulate-actions`.

## Phase 3 — Make it voice-ready

Follow `references/voice-and-persona.md`: branch replies on
`@system_variables.current_modality == "voice"`, put phone-only speaking rules in the
Telephony connection's instructions, choose a persona from the voice catalog, add keywords
and fillers. Simulated CLI preview is text only, so it never exercises the voice branches.

## Phase 4 — Telephony

Follow `references/telephony-amazon-connect.md`. The decisions that matter:
- **SIP channel numbers are virtual.** They only work when the CCaaS sends calls over SIP.
  For Amazon Connect without an AWS SIP arrangement, use a **Phone number (PSTN)** channel.
- **Escalation only works when the CCaaS transferred the call in.** A direct call to the
  procured number has nothing to resume, so transfer-to-human can't work.
- The escalation flow only has to end the agent leg; the CCaaS flow resumes and routes
  to a rep. **Screen pops never go in the escalation flow** (no Route Work, and the agent leg is
  ending). Put them in the rep routing flow the Omni-Channel subflow names in `flowDevName`.
- **Check `flowDevName` points at a flow that exists.** In the sample subflow it didn't, and calls
  silently fell back to the Amazon queue.
- **List every spoken prompt in every Amazon flow in the chain** (`scripts/remove_connect_prompt.py --list`).
  The sample subflow said "Welcome to filebased flow" to every escalated caller.
- **Keep the Omni-Channel subflow** in the inbound flow; it's the only path to a rep.
- After each import: Save **and Publish**, export again and diff with your copy.

## Phase 5 — Release (user-approved)

Show the user: target org, which draft becomes which version, what changes for callers.
After their go-ahead they publish and activate in Builder (or approve `sf agent publish`).
Then check `BotVersion` shows the new version as `Active`. Ask them to make two or three
calls first: the first calls after an activation can be silent for 30–50 seconds.

## Phase 6 — Verify

Run the queries in `references/verification.md` and report each hop with timestamps:
CCaaS leg created, agent leg answered, `DisconnectReason = Transferred`, legs linked via
`PreviousCallId`/`NextCallId` and one `Conversation`, rep `AgentWork` accepted.

## Project close-out

- Regenerate `manifest/package.xml` from the components the project owns, retrieve it
  into a temp folder and diff with `force-app`; pull any org-side differences.
- Write a project `CLAUDE.md` with org alias, agent name, numbers, flows and the
  pull-before-deploy rule.
- Keep only the Amazon exports in use under `docs/amazonConnect/` (inbound flow as published,
  each subflow), plus one rollback copy.

## Sources

- Salesforce Help (read 2026-12-02): *Configure Inbound Call Transfers Using PSTN*
  (`ai.telephony_configure_inbound_call_transfers_pstn`), *Configure Call Escalation When
  Using PSTN* (`ai.telephony_configure_call_escalation`), *Configure Call Routing and Call
  Escalation for the Agent* (`ai.agent_call_routing_escalation`), *Create the Channel for
  Agentforce Voice with PSTN* (`ai.agent_voice_channel`), *Connect Related Voice Calls When
  Using PSTN* (`ai.agent_connect_related_voice_calls_pstn`).
- Agent Script docs: `essential-skills:agentscript` → `ascript-voice.md`, voice catalogs,
  `reference/ascript-ref-variables-system.md`.
- Salesforce Help *Add Screen Pops to Give Reps More Context about Conversations*
  (`service.omnichannel_add_screen_pop_action`).
- Service Cloud Voice developer guide (Lambdas, Amazon flows, Telephony Integration REST API,
  Connect API transcripts, Toolkit API, CloudWatch alerts, limits): links and what each is for in
  `references/telephony-amazon-connect.md` → last section.
- Field canvas "Agentforce Voice Implementation Kickstart" (AI-generated, findings up to
  Nov 2026) and a Vonage implementation guide PDF, for gotchas and the CCaaS pattern.

## Reference file index

| File | When to read |
|---|---|
| `references/legacy-to-agentscript.md` | Phases 1–2: retrieve, map topics/actions, known compile and Builder errors |
| `references/voice-and-persona.md` | Phase 3: voice rules, persona selection, voice block formats |
| `references/telephony-amazon-connect.md` | Phase 4: channel, flows, Telephony connection, Amazon Connect changes |
| `references/verification.md` | Phase 6: SOQL to prove each hop, how to read the results |
| `scripts/add_agentforce_transfer_to_connect_flow.py` | Phase 4: add the transfer-to-agent blocks to an exported Amazon Connect flow |
| `scripts/remove_connect_prompt.py` | Phase 4: list or remove spoken prompts in an exported Amazon Connect flow |
| `assets/escalation-routing-flow.flow-meta.xml` | Phase 4: minimal escalation RoutingFlow template |
| `assets/rep-routing-flow-with-screen-pop.flow-meta.xml` | Phase 4: rep RoutingFlow for `flowDevName`: queue routing plus a screen pop of the agent leg |
