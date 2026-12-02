# Telephony: Agentforce Voice behind Amazon Connect (PSTN)

Salesforce Help's PSTN articles use Amazon Connect as the worked example; this follows them.
Verified end to end on 2026-12-02 with an Amazon Connect instance in eu-central-1, a UK
inbound number and a US procured Agentforce number, including rep screen pops of the agent leg.

## Architecture

```
Caller → Amazon Connect number
  → Lambda createVoiceCall (VoiceCall leg 1, vendor ContactCenter)
  → Play prompt "Please hold while I connect you to our virtual assistant."
  → Transfer to phone number = procured Agentforce number, Resume flow after disconnect = Yes
      → Salesforce PSTN channel → inbound Copilot RoutingFlow → agent (VoiceCall leg 2, vendor VirtualVoiceAgent)
      → caller asks for a person → @utils.escalate → escalation RoutingFlow → agent leg ends (Transferred)
  → Amazon Connect resumes → Transfer to flow: Omni-Channel subflow
      → Lambda executeOmniFlow (flowDevName = rep RoutingFlow) → Salesforce Route Work + screen pop
      → Omni-Channel offers the CCaaS leg to a rep; Amazon connects the audio → Transfer to flow: callback subflow (hold)
```

The caller's audio stays in Amazon Connect for the whole call. The agent leg is only an outbound
call from Amazon to the procured number. Salesforce never hands the agent leg to a rep: it only
decides **who** takes the CCaaS leg, through the routing flow Amazon asks it to run.

## Channel: use PSTN, not SIP, for Amazon Connect

| Channel protocol | Number | Works for |
|---|---|---|
| SIP or Dynamic Routing | virtual connector number; not dialable | CCaaS that can send SIP (Vonage Bot Connector, Genesys). Amazon Connect SIP usually needs a large AWS commitment. |
| Phone number (PSTN) | real number procured in **Agentforce Voice Setup → New Number** | Amazon Connect "Transfer to phone number"; also a direct test call |

- Procure the number on the Agentforce Voice Setup page; numbers from Communication Channels don't work.
- Channel → Call Routing: the **inbound** flow, never the escalation flow. Then **Activate**.
- PSTN transfer to Agentforce Voice is North America numbers only; each transferred call bills two legs.
- Enable **Connect Related Voice Calls** in Agentforce Voice Setup.
- Calling the procured number directly reaches the agent, but escalation can't work then
  ("For PSTN, call escalation doesn't work if you directly call the procured number").

## Inbound RoutingFlow (Copilot)

`processType RoutingFlow`, input `recordId` (Text), Get Records on VoiceCall, `routeWork` with
`serviceChannelDevName sfdc_phone`, `routingType Copilot`, `copilotId <BotDefinition Id>`, and a
fallback `queueId` whose queue supports VoiceCall. The agent must be active to appear in the picker.
Help also asks for a routing configuration (External Routing, priority 1, capacity inherited, 100%)
on the fallback queue.

## Rep RoutingFlow (called by Amazon after escalation)

The Omni-Channel subflow's `InvokeLambdaFunction` (`InvokeTelephonyIntegrationApiFunction`,
`methodName: executeOmniFlow`) names the Salesforce RoutingFlow in **`flowDevName`** and passes
`flowInput-recordId = $.Attributes.voiceCallId` plus `flowInput-IncomingCallPhoneNumber`.

- **Check `flowDevName` exists in the org.** The sample/demo subflow pointed at
  `SCV_Basic_Routing_Flow_Edited`, which didn't exist. Routing then fell back to the Amazon queue
  set in the inbound flow (`BasicQueueId`), mapped to an unrelated Salesforce queue (Payments).
  Find candidates with `SELECT ApiName, IsActive FROM FlowDefinitionView WHERE ProcessType = 'RoutingFlow'`.
- Declare an input variable for **every** `flowInput-<Name>` the subflow sends (`recordId`,
  `IncomingCallPhoneNumber`), or the flow may reject the call.
- Template: `../assets/rep-routing-flow-with-screen-pop.flow-meta.xml` (replace `__SFDC_PHONE_SERVICECHANNEL_ID__`, `__REP_QUEUE_DEVELOPERNAME__`, `__REP_ROUTING_FLOW_LABEL__`). It reads the VoiceCall,
  looks up the rep queue by DeveloperName, and if `PreviousCallId` (the agent leg) is set, adds a
  screen pop and passes `<AddScreenPop>.routingInteractionInfoList` to Route Work as
  `psrInteractionInfo`. Otherwise it routes without the pop, so the caller still reaches a rep.
- Fill in the `sfdc_phone` ServiceChannel Id (`SELECT Id FROM ServiceChannel WHERE RelatedEntity = 'VoiceCall'`)
  and the queue DeveloperName (`SCV Basic Queue` is `SCV_Basic_Queue_CCQ_<id>`, not the label).
- Precedence (Execute an Omni-Channel Flow API): the phone channel that matches the dialed number
  wins over `flowDevName`/`fallbackQueue`. The response returns agent/queue as the
  `CallCenterRoutingMap` ExternalId, and Amazon uses that to connect the call.
- Verified 2026-12-02: the pop opened on both test calls, so `PreviousCallId` is already set
  when Amazon asks for routing. AgentWork still showed `OriginalQueue = Payments`, so the queue
  name the rep sees can come from the Amazon queue mapping, not the routing flow. Look at
  `CallCenterRoutingMap` and the Amazon queue in the inbound flow (`UpdateContactTargetQueue`).

### Screen pops: where they go

| Flow | Screen pop works? | Why |
|---|---|---|
| Escalation RoutingFlow (agent leg) | **No** | No Route Work; the agent leg is ending. Help: pops are used only when passed to Route Work, and not on transferred work |
| Rep RoutingFlow (CCaaS leg) | **Yes** | This is where Omni offers the call to a rep |

The current VoiceCall opens by default as the work record. The useful pop is the **agent leg**
(`PreviousCallId`), which holds the conversation with the agent. Max three records/flows. The rep
must use a console app; standard navigation ignores pops.
Source: Help *Add Screen Pops to Give Reps More Context about Conversations*
(`service.omnichannel_add_screen_pop_action`).

## Escalation RoutingFlow

Template: `../assets/escalation-routing-flow.flow-meta.xml` (replace `__ESCALATION_FLOW_LABEL__`). Input `recordId`, at least one element
(a read-only Get Records on VoiceCall), active. Running it ends the agent leg; the CCaaS routes the
caller. To route on data, update the VoiceCall here (DisconnectReason updates asynchronously).

Flow generation through `automation-flow-generate` needs the `execute_metadata_action` MCP tool. If
it isn't connected, write the minimal flow by hand from the template, dry-run, deploy, and say so.

## Telephony connection (Agent Script)

```agentscript
connection telephony:
    outbound_route_type: "OmniChannelFlow"
    outbound_route_name: "flow://<Escalation_RoutingFlow>"
    escalation_message: "One moment, I'm transferring your call to a member of our team."
    label: "Telephony"
    ...Builder-generated reasoning/response_formats; keep them
```

Builder creates this block with `outbound_route_name: "flow://"` (empty). Fill it in the script,
or select the escalation flow in Builder (agent must be deactivated or on a new version).

## Amazon Connect flow change

Export the existing inbound flow (the Sample SCV Inbound Flow copy). Run:

```bash
python3 -I scripts/add_agentforce_transfer_to_connect_flow.py "<export>.json" "<new>.json" "+1XXXXXXXXXX"
```

It inserts, after the `voiceCallId` attribute step: a `MessageParticipant` prompt and a
`TransferParticipantToThirdParty` block (`ContinueFlowExecution: True` = resume after disconnect,
30 s timeout). Success, call failure and timeout all continue to the existing `TransferToFlow`
(SCV Omni-Channel subflow), so nobody is dropped. The original file isn't modified.

The user imports or rebuilds it in Amazon Connect, checks the transfer block shows the number with
**Resume flow after disconnect = Yes**, publishes, and attaches it to the phone number. In the first
build the user created a new flow in the console and attached it; that worked too. The instance must
be allowed to dial US numbers.

## Cleaning up the Salesforce sample Amazon flows

The sample SCV flows ship with test prompts. In this build the Omni-Channel subflow started with
a `MessageParticipant` "Welcome to filebased flow" that every escalated caller heard, and the
inbound flow had both "Thank you for calling." and "Please hold while I connect you…".

- List every `MessageParticipant` text in **each** flow in the chain (inbound → Omni-Channel
  subflow → callback subflow) before go-live; prompts can hide in subflows.
- Drop a prompt by re-pointing its predecessors (or `StartAction`) to its `NextAction`, then delete
  the block and its `Metadata.ActionMetadata` entry. Keep the error prompts.
- Don't delete the Omni-Channel subflow from the inbound flow: it is the only path to a rep after
  escalation and after a failed or timed-out transfer to the agent. Without it the caller is dropped.

### Import/export rules learned

- Export, change a **copy**, import into the existing flow (Import replaces the whole flow), **Save
  and Publish**, then export again and diff against your copy. Twice the "published" export was
  still the old version; always re-export to confirm.
- A new flow gets its ID on import. Import subflows first, then put the real ID in the parent's
  `TransferToFlow.ContactFlowId` (`…/contact-flow/<id>`). Amazon also resolves the target by the
  display name in `Metadata.ActionMetadata.<id>.ContactFlow.text` on import, but a placeholder ID is
  fragile; use the real one.
- Amazon adds defaults on import (`TargetContact: Current`, `InvocationType: SYNCHRONOUS`,
  `ResponseValidation`, `SkipWhenDTMFBufferEnabled`). They don't change behavior; ignore them in diffs.
- If you delete sample flows in the console, keep every flow still referenced by a `TransferToFlow`
  (the Omni-Channel subflow hands on to **Sample SCV Callback Subflow**).

### Case creation

Neither sample Amazon flow creates a Case, despite "with Case Creation" in the subflow's name. The
Salesforce routing flow named in `flowDevName` does that (for example
`Voice_Calls_Routed_to_Basic_Queue_with_Case_Creation_V2` creates Contact + Case and pops both).
The agent itself can create a Case through its case action.

## Other CCaaS (from the Vonage guide)

Vonage: SIP channel per agent and language with a virtual E.164 number; Bot Connector applet
(Provider Agentforce, Route calls using SIP, phone number = channel number); escalation writes the
target onto VoiceCall and a Vonage call plan picks it up; a Salesforce queue synced to a Vonage queue.
Needs Vonage packages and a partner telephony contact center with rotated keys.

## Service Cloud Voice developer guide (APIs behind the Amazon flows)

Read these with `essential-skills:fetching-salesforce-docs` when you need exact parameters. They're
written for Service Cloud Voice with Amazon Connect and apply to the partner-telephony pattern here.

| Page | Use it for |
|---|---|
| [Salesforce Voice Lambda functions](https://developer.salesforce.com/docs/service/voice-dev-guide/guide/voice-lambda-overview.md) | `InvokeTelephonyIntegrationApiFunction` `methodName` values (`createVoiceCall`, `executeOmniFlow`, `createTransferVC`, route, callback), `InvokeSalesforceRestApiFunction` for CRUD from a flow, CTR sync, transcription Lambdas, keeping Lambdas warm. Agentforce-specific methods: `reserveRoutableNumber`, `createVoiceCallContext` (SIP X-header correlation) |
| [Amazon Connect flows](https://developer.salesforce.com/docs/service/voice-dev-guide/guide/voice-contact-flows.md) | How the Sample SCV inbound flow daisy-chains subflows (Omni-Channel, callback, voicemail, transcription); links to the GitHub sample flows |
| [Telephony Integration REST API](https://developer.salesforce.com/docs/service/voice-dev-guide/guide/voice-rest-overview.md) | The endpoints the Lambdas call: create/update VoiceCall, transcripts, **Execute an Omni-Channel Flow** (`PATCH /telephony/v1/voiceCalls/{id}/omniFlow`: `dialedNumber`, `flowDevName`, `fallbackQueue`, `flowInputParameters`; precedence rules), route a call; JWT auth, including partner-signed JWT for Agentforce Voice over SIP/Dynamic Routing |
| [Connect REST API for transcripts](https://developer.salesforce.com/docs/service/voice-dev-guide/guide/voice-connect-overview.md) | Upload, read or redact conversation entries on a VoiceCall (`/connect/conversation/{id}/entries`, bulk upload) |
| [Voice Toolkit API (LWC/Aura)](https://developer.salesforce.com/docs/service/voice-dev-guide/guide/voice-lc-toolkit-overview.md) | Console components that listen to call events or act on the call; not in a background utility item |
| [Customer alerts (CloudWatch)](https://developer.salesforce.com/docs/service/voice-dev-guide/guide/voice-customer-alerts-overview.md) | Dashboards, alarms and the `RealtimeAlertEvent` platform event; contact center v8.0+ |
| [Limits and scaling](https://developer.salesforce.com/docs/service/voice-dev-guide/guide/voice-limits-scaling-overview.md) | Per-org call/transcription limits (points to Help *Salesforce Voice Limits and Limitations*) and error-handling best practices |
