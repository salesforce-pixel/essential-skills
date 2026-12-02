# Verify a voice test with records

Run through `salesforce-development:platform-soql-query`.

```sql
-- 1. Is the intended version live?
SELECT VersionNumber, Status, LastModifiedDate FROM BotVersion
WHERE BotDefinition.DeveloperName = '<Agent>' ORDER BY VersionNumber

-- 2. Today's call legs
SELECT Id, CallType, VendorType, CallCenter.Name, FromPhoneNumber, ToPhoneNumber,
       CallDurationInSeconds, CallDisposition, DisconnectReason, QueueName, Owner.Name,
       PreviousCallId, NextCallId, ConversationId, CreatedDate
FROM VoiceCall WHERE CreatedDate = TODAY ORDER BY CreatedDate

-- 3. Who handled each leg, and from which queue
SELECT WorkItemId, User.Name, OriginalQueue.Name, RoutingType, Status,
       RequestDateTime, AcceptDateTime, CloseDateTime
FROM AgentWork WHERE CreatedDate >= <call start UTC> ORDER BY CreatedDate

-- 4. Is the flow Amazon asks for (flowDevName) there and active?
SELECT ApiName, IsActive FROM FlowDefinitionView WHERE ProcessType = 'RoutingFlow'
```

## Reading a successful escalated call

| Leg | VendorType | To | Owner / AgentWork | Key fields |
|---|---|---|---|---|
| CCaaS leg | `ContactCenter` | CCaaS number | the rep (accepted) | `QueueName` = rep queue, `PreviousCallId` = agent leg |
| Agent leg | `VirtualVoiceAgent` | procured number | `Automated Process` | `DisconnectReason = Transferred`, `NextCallId` = CCaaS leg |

Both legs share one `ConversationId` once **Connect Related Voice Calls** is on.
A direct call to the procured number shows only an agent leg with
`DisconnectReason = Disconnected by Customer`.

First build, 2026-12-02: CCaaS leg created 09:39:46, agent leg 09:39:53 (7 s transfer), agent leg
102 s then `Transferred`, Omni offered the rep at 09:41:40 and they accepted 5 s later.
After the rep routing flow with screen pop (13:33 and 13:38 calls): agent leg 9 s after the CCaaS
leg, rep offered ~3 s after the agent leg ended, accepted within 5 s, agent-leg pop opened both times.

## What the records can't tell you

- **Whether a routing flow ran.** A finished RoutingFlow leaves no `FlowInterview`, and the
  agent legs' AgentWork queue comes from the **inbound** flow's fallback queue, not the rep flow.
  Ask the user what the rep saw (the screen pop is the proof), or turn on a debug log and call again.
- **Where the rep queue name comes from.** `AgentWork.OriginalQueue` on the CCaaS leg can be the
  Salesforce queue mapped to the Amazon queue (`CallCenterRoutingMap`) even when the routing flow
  asked for a different queue.
- **Case creation.** Check `SELECT COUNT() FROM Case WHERE CreatedDate = TODAY` and
  `VoiceCall.RelatedRecordId`; the sample Amazon flows don't create Cases.

## Other checks

- `FlowDefinitionView` `IsActive` for the inbound and escalation flows.
- `MessagingChannel` `MessageType IN ('SipVoice','PstnVoice')`: one active channel per number.
- Session traces in Data 360 lag 10–15 minutes.
- Silent calls right after an activation self-recover; redial.
