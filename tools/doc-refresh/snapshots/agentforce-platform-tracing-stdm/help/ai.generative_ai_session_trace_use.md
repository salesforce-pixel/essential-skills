# Get Insights from Agentforce Session Tracing Data | Salesforce Help

Source: https://help.salesforce.com/s/articleView?id=ai.generative_ai_session_trace_use.htm&type=5

QUICKSTART YOUR EINSTEIN GENERATIVE AI SOLUTION
Get Insights from Agentforce Session Tracing Data

To analyze Agentforce session tracing data, you can use observability dashboards, run queries, and build Data 360 reports and dashboards using the Session Tracing Data Model (STDM).

REQUIRED EDITIONS
Available in: Enterprise, Performance, and Unlimited Editions with an Einstein for Sales, Einstein for Platform, Einstein for Service, Einstein 1 Service, or Einstein GPT Service add-on. To purchase add-ons, contact your Salesforce account executive.
USER PERMISSIONS NEEDED
To view and access reports and dashboards Data Cloud User
NOTE To access any pre-built reports and dashboards, make sure that you have Data Cloud User permissions. See Create Data Cloud Users and Assign Permissions.
Observability Dashboards

Visualize session tracing data by using these out-of-the-box observability features:

Agent Analytics analyzes your AI agents’ performance within user and agent sessions. To get started, see Set Up Agentforce Observability.
Optimize Sessions and Intents allows you to inspect agent sessions from the initial user request to the agent’s resolution. To get started, see Set Up Agent Optimization.
Query Considerations
To analyze Agentforce session tracing data, run queries on the applicable DMOs in the session tracing data model. See Query Data in Data 360.
Query on DMOs, not DLOs, especially after your org was migrated to streaming ingestion. DMOs combine historical (batch) and new (streaming) data.
A DMO returns data for its data space only. Therefore, query the DMO in the data space where Session Tracing is provisioned (which is default, unless it was changed to another data space in your Salesforce org).
The query examples use the default dataspace prefix ssot__. If your Salesforce org uses a custom dataspace, replace ssot with your dataspace's prefix (for example, std).
NOT_SET is a literal string value, not null.
Example: Simple Query
SELECT *
FROM "ssot__AiAgentSession__dlm"
JOIN "ssot__AiAgentSessionParticipant__dlm" ON "ssot__AiAgentSession__dlm"."ssot__Id__c" = "ssot__AiAgentSessionParticipant__dlm"."ssot__AiAgentSessionId__c"
JOIN "ssot__AiAgentInteraction__dlm" ON "ssot__AiAgentSession__dlm"."ssot__Id__c" = "ssot__AiAgentInteraction__dlm"."ssot__AiAgentSessionId__c"
JOIN "ssot__AiAgentInteractionMessage__dlm" ON "ssot__AiAgentInteraction__dlm"."ssot__Id__c" = "ssot__AiAgentInteractionMessage__dlm"."ssot__AiAgentInteractionId__c"
JOIN "ssot__AiAgentInteractionStep__dlm" ON "ssot__AiAgentInteraction__dlm"."ssot__Id__c" = "ssot__AiAgentInteractionStep__dlm"."ssot__AiAgentInteractionId__c"
WHERE "ssot__AiAgentSession__dlm"."ssot__Id__c" = 'your_uuid'
LIMIT 10

where your_uuid is a user-specified UUID.

Example: Get Recent Sessions

This example query gets a list of recent sessions. You can change the internal days to see the session count data.

SELECT
ssot__Id__c,
ssot__StartTimestamp__c
FROM ssot__AiAgentSession__dlm s
WHERE s.ssot__StartTimestamp__c >= current_date - INTERVAL '7' DAY
ORDER BY s.ssot__StartTimestamp__c DESC;
NOTE Session counts in STDM and MessagingSession can differ because each system defines a session differently. STDM records a session for each agent invocation, while MessagingSession keeps a persistent context for returning authenticated users.
Example: Get All Messages Within an Interaction

This example query gets all messages (user text or agent text) within a given interaction. It searches by interaction ID.

SELECT
ssot__AiAgentInteractionId__c AS InteractionId,
ssot__AiAgentInteractionMessageType__c, -- user or agent
ssot__AiAgentInteractionMsgContentType__c, -- e.g., text
ssot__ContentText__c,
ssot__AiAgentSessionParticipantId__c AS SenderParticipantId,
ssot__ParentMessageId__c -- if part of a thread
FROM "ssot__AiAgentInteractionMessage__dlm"
WHERE ssot__AiAgentInteractionId__c = '<given-interaction-id>' --'0199aac4-1047-70f3-8311-94d0d1678bb4'
ORDER BY ssot__MessageSentTimestamp__c ASC;
Example: Find Interaction Steps with Errors

This example query gets all interaction steps with errors.

SELECT
ssot__AiAgentInteractionId__c AS InteractionId,
ssot__Id__c AS StepId,
ssot__Name__c AS StepName,
ssot__InputValueText__c AS Input,
ssot__ErrorMessageText__c AS StepErrorMessage
FROM "ssot__AiAgentInteractionStep__dlm"
WHERE length(ssot__ErrorMessageText__c) > 0 AND ssot__ErrorMessageText__c != 'NOT_SET'
LIMIT 100;
Example: Integrate Feedback or Guardrails Metrics

The Session Trace data model includes reference fields for every LLM call the reasoning engine makes (generationRequestId, generationId, and gatewayResponseId). To incorporate feedback data or guardrails metrics in your analysis, join these fields when writing queries and building reports. Example:

SELECT *
FROM "ssot__AiAgentSession__dlm"
JOIN "ssot__AiAgentSessionParticipant__dlm" ON "ssot__AiAgentSession__dlm"."ssot__Id__c" = "ssot__AiAgentSessionParticipant__dlm"."ssot__AiAgentSessionId__c"
JOIN "ssot__AiAgentInteraction__dlm" ON "ssot__AiAgentSession__dlm"."ssot__Id__c" = "ssot__AiAgentInteraction__dlm"."ssot__AiAgentSessionId__c"
JOIN "ssot__AiAgentInteractionMessage__dlm" ON "ssot__AiAgentInteraction__dlm"."ssot__Id__c" = "ssot__AiAgentInteractionMessage__dlm"."ssot__AiAgentInteractionId__c"
JOIN "ssot__AiAgentInteractionStep__dlm" ON "ssot__AiAgentInteraction__dlm"."ssot__Id__c" = "ssot__AiAgentInteractionStep__dlm"."ssot__AiAgentInteractionId__c"
LIMIT 10
Example: Get Interactions from Session Tracing and Feedback Data

This example query gets a list of interactions from session tracing and feedback from Audit and Feedback data.

NOTE The GenAI*__dlm objects come from Audit and Feedback, so they don't use the ssot__ prefix.
SELECT
step.ssot__AiAgentInteractionId__c AS InteractionId,
step.ssot__Name__c AS StepName,
req.prompt__c AS InputPrompt,
gen.responseText__c AS LLMResponse,
fb.feedback__c AS Feedback
FROM ssot__AiAgentInteractionStep__dlm step
JOIN GenAIGatewayRequest__dlm req
ON step.ssot__GenAiGatewayRequestId__c = req.gatewayRequestId__c
JOIN GenAIGeneration__dlm gen
ON step.ssot__GenerationId__c = gen.generationId__c
LEFT JOIN GenAIFeedback__dlm fb
ON req.generationGroupId__c = fb.generationGroupId__c
LIMIT 100
Example: Get a Session’s Related Records in a Flat List

One agent session contains many records from related objects. Use this query to see all of a session’s records in a flattened list sorted by timestamp. Replace <your sessionID> with your session ID.

WITH
-- Keep session ID in temp table for easier reference
params AS (
SELECT '<your sessionID>' AS session_id
),
-- Retrieve the agent interactions and agent interaction messages to see each turn and input/output messages per turn
interactionsWithMessages AS (
SELECT
I.ssot__AiAgentInteractionType__c AS InteractionType,
I.ssot__StartTimestamp__c AS InteractionStartTime,
I.ssot__EndTimestamp__c AS InteractionEndTime,
I.ssot__TopicApiName__c AS TopicName,
M.ssot__MessageSentTimestamp__c AS MessageSentTime,
M.ssot__ContentText__c AS ContextText,
M.ssot__AiAgentInteractionMessageType__c AS InteractionMessageType
FROM ssot__AiAgentSession__dlm AS S
JOIN ssot__AiAgentInteraction__dlm AS I ON S.ssot__Id__c = I.ssot__AiAgentSessionId__c
JOIN ssot__AiAgentInteractionMessage__dlm AS M ON I.ssot__Id__c = M.ssot__AiAgentInteractionId__c
JOIN params AS p ON S.ssot__Id__c = p.session_id
),
-- Retrieve the agent interactions and agent interaction steps performed on each turn by the agent to generate its output
interactionsWithSteps AS (
SELECT
I.ssot__AiAgentInteractionType__c AS InteractionType,
I.ssot__StartTimestamp__c AS InteractionStartTime,
I.ssot__EndTimestamp__c AS InteractionEndTime,
I.ssot__TopicApiName__c AS TopicName,
St.ssot__AiAgentInteractionStepType__c AS InteractionStepType,
St.ssot__Name__c AS Name,
St.ssot__InputValueText__c AS InputValueText,
St.ssot__OutputValueText__c AS OutputValueText,
St.ssot__StartTimestamp__c AS InteractionStepStartTime,
St.ssot__PreStepVariableText__c AS PreStepVariableText,
St.ssot__PostStepVariableText__c AS PostStepVariableText
FROM ssot__AiAgentSession__dlm AS S
JOIN ssot__AiAgentInteraction__dlm AS I ON S.ssot__Id__c = I.ssot__AiAgentSessionId__c
JOIN ssot__AiAgentInteractionStep__dlm AS St ON I.ssot__Id__c = St.ssot__AiAgentInteractionId__c
JOIN params AS p ON S.ssot__Id__c = p.session_id
),
-- Join both data sets
interactionsWithMessagesAndSteps AS (
SELECT
*,
CAST(NULL AS VARCHAR) AS InteractionStepType,
CAST(NULL AS VARCHAR) AS Name,
CAST(NULL AS VARCHAR) AS InputValueText,
CAST(NULL AS VARCHAR) AS OutputValueText,
CAST(NULL AS VARCHAR) AS PreStepVariableText,
CAST(NULL AS VARCHAR) AS PostStepVariableText
FROM interactionsWithMessages
UNION ALL
SELECT
InteractionType,
InteractionStartTime,
InteractionEndTime,
TopicName,
-- Use InteractionStepStartTime as MessageSentTime to sort unified records
InteractionStepStartTime AS MessageSentTime,
CAST(NULL AS VARCHAR) AS ContextText,
CAST(NULL AS VARCHAR) AS InteractionMessageType,
InteractionStepType,
Name,
InputValueText,
OutputValueText,
PreStepVariableText,
PostStepVariableText
FROM interactionsWithSteps
)
-- Reorder fields and sort them by MessageSentTime
SELECT
TopicName, InteractionType, InteractionStartTime, InteractionEndTime,
MessageSentTime, InteractionMessageType, ContextText,
InteractionStepType, Name, InputValueText, OutputValueText, PreStepVariableText, PostStepVariableText
FROM interactionsWithMessagesAndSteps
ORDER BY MessageSentTime ASC

Example: List of Records for a Session

Example: Check for Duplicate Records
NOTE Data 360 streaming ingestion and Agentforce use at-least-once delivery semantics to prioritize data durability and avoid data loss during retry and recovery scenarios. In rare cases, this can result in the delivery of the same logical record more than once. Salesforce is working to reduce significantly the occurrence of duplicate records. For downstream systems that require strict uniqueness, however, be sure to apply an appropriate deduplication or upsert strategy.

These example queries show how to check whether messages from the same logical participant reuse its existing session participant record.

First, query the session participants using the session ID.

SELECT "ssot__Id__c", "ssot__ParticipantObject__c", "ssot__DataSourceObjectId__c"
FROM "ssot__AiAgentSessionParticipant__dlm"
WHERE "ssot__AiAgentSessionId__c" = '<YOUR_AGENT_SESSION_ID>'

Where YOUR_AGENT_SESSION_ID is the agent session ID.

Next, run this query.

SELECT "ssot__AiAgentSessionParticipantId__c", "ssot__ContentText__c"
FROM "ssot__AiAgentInteractionMessage__dlm"
WHERE "ssot__AiAgentSessionId__c" = '<YOUR_AGENT_SESSION_ID>'

Compare each message's ssot__AiAgentSessionParticipantId__c with the participant records' ssot__Id__c. Check whether messages from the same logical participant reuse its existing session participant record.

Here are the expected results:

Within a session involving one agent and one end user, each distinct logical participant should have a single AiAgentSessionParticipant record.
Subsequent AiAgentInteractionMessage records from that participant should reference the existing participant ID, without creating duplicate session participant records.
Ensure that your deduplication or upsert strategy addresses instances in which duplicate records occur.
Link Sessions to Agent Experimentation Cohorts

Use the Agentforce session tracing DMOs and the Experimentation data kit DMOs to see which cohort of an agent experiment to which each session was assigned.

NOTE Deploy the Experimentation data kit so that it uses the experiment DMOs (AbnExperiment, AbnExperimentCohort, and AbnExperimentLog).

How a Session's Cohort is Recorded

When you create an agent experiment, Salesforce creates a session-level tag definition for it and one tag value per cohort. Each session the experiment assigns gets an AIAgentTagAssociation record that references its cohort's tag.

EXPERIMENT OBJECT TAG RECORD IDENTIFYING VALUE
Experiment AIAgentTagDefinition DeveloperName__c = exp_ + the experiment name in lowercase, with non-alphanumeric characters replaced by _ (max 35 characters)
Cohort AIAgentTag Value__c = cohort_ + the cohort's developer name

The Experimentation data kit also logs experiment assignments in Data 360 and adds these experiment DMOs.

AI Agent Tag DMO

A Data Cloud DMO that represents one allowed value of a tag definition. For experiments, there's one tag per cohort. AIAgentTag has these attributes (partial list).

FIELD LABEL FIELD API NAME DATA TYPE DESCRIPTION
AI Agent Tag Id Id__c Text Primary key.
AI Agent Tag Definition Id AiAgentTagDefinitionId__c Text - Reference - Id (Parent) Reference to the tag definition this value belongs to.
Value Value__c Text Tag value. For experiment cohorts: cohort_ + the cohort developer name
Description Description__c Text Description of the tag value.
Order OrderNumber__c Number Display order of the value within its definition.
Is Active IsActive__c Boolean Indicates whether the value is active.

AI Agent Tag Definition DMO

A Data Cloud DMO that represents a tag definition, such as a scorer or an experiment. AIAgentTagDefinition has these attributes (partial list).

FIELD LABEL FIELD API NAME DATA TYPE DESCRIPTION
AI Agent Tag Definition Id Id__c Text Primary key.
Name Name__c Text Label of the tag definition.
Developer Name DeveloperName__c Text API name of the tag definition. For experiments: exp_ + the experiment name
Data Type DataType__c Text Data type of the tag's values.
Input Scope InputScope__c Text What the tag applies to, such as a session.
Source Type SourceType__c Text What produces the tag.
Status Status__c Text Status of the tag definition.

Experiment DMO

Available when the experimentation data kit is deployed. AbnExperiment (label Experiment) has these attributes (partial list).

FIELD LABEL FIELD API NAME DATA TYPE DESCRIPTION
Abn Experiment id Id__c Text Primary key.
Name Name__c Text Experiment name.
Developer Name DeveloperName__c Text Experiment API name.
Experiment State ExperimentState__c Text Lifecycle state of the experiment.
Experiment Source ExperimentSource__c Text The product that created the experiment.
Started DateTime StartedDateTime__c Date - Time When the experiment started.
Stopped DateTime StoppedDateTime__c Date - Time When the experiment stopped.

Experiment Cohort DMO

AbnExperimentCohort (label Experiment Cohort) has these attributes (partial list).

FIELD LABEL FIELD API NAME DATA TYPE DESCRIPTION
Abn Experiment Cohort id Id__c Text Primary key.
Experiment AbnExperimentId__c Text - Reference - Id (Parent) Reference to the experiment.
Name Name__c Text Cohort label.
Developer Name DeveloperName__c Text Cohort API name. Matches the cohort_ suffix of the cohort's AIAgentTag value.
Is Control IsControl__c Text Whether the cohort is the control group. Stored as text; compare to 'true'.
Allocation Weight AllocationWeight__c Number Share of traffic assigned to the cohort.

Experiment Log DMO

Populated by the ExperimentationLog Ingestion API connector, with one record per assignment. AbnExperimentLog (label Experiment Log) has these attributes (partial list).

FIELD LABEL FIELD API NAME DATA TYPE DESCRIPTION
Abn Experiment Log Id Id__c Text Primary key.
Experiment AbnExperimentId__c Text - Reference - Id (Lookup) Reference to the experiment.
Experiment Cohort AbnExperimentCohortId__c Text - Reference - Id (Lookup) Reference to the assigned cohort.
Individual Individualid__c Text The assigned unit's ID. For agent experiments, the AI agent session ID.
Treatment Value TreatmentValueText__c Text Treatment value returned for the assignment.
Request Datetime RequestDatetime__c Date - Time When the assignment was made.
Request id Requestid__c Text ID of the assignment request.

Query the Experiment Cohort Data

To count the sessions in each cohort, query the tag DMOs.

This example joins AIAgentTagAssociation, AIAgentTag, and AIAgentTagDefinition and returns the number of sessions for each experiment cohort.

SELECT td.ssot__DeveloperName__c AS experiment,
g.ssot__Value__c AS cohort,
COUNT(DISTINCT a.ssot__AiAgentSessionId__c) AS sessions
FROM ssot__AiAgentTagAssociation__dlm a
JOIN ssot__AiAgentTag__dlm g ON g.ssot__Id__c = a.ssot__AiAgentTagId__c
JOIN ssot__AiAgentTagDefinition__dlm td ON td.ssot__Id__c = g.ssot__AiAgentTagDefinitionId__c
WHERE td.ssot__DeveloperName__c LIKE 'exp_%'
GROUP BY td.ssot__DeveloperName__c, g.ssot__Value__c
To include experiment details, such as the experiment name and whether a cohort is the control group, query the experiment DMOs.

This example joins AbnExperimentLog, AbnExperimentCohort, AbnExperiment, and AIAgentSession. Replace <experiment ID> with the ID of your experiment.

SELECT e.ssot__Name__c AS experiment,
c.ssot__Name__c AS cohort,
c.ssot__IsControl__c AS is_control,
COUNT(DISTINCT l.ssot__Individualid__c) AS sessions
FROM ssot__AbnExperimentLog__dlm l
JOIN ssot__AbnExperimentCohort__dlm c ON c.ssot__Id__c = l.ssot__AbnExperimentCohortId__c
JOIN ssot__AbnExperiment__dlm e ON e.ssot__Id__c = l.ssot__AbnExperimentId__c
JOIN ssot__AiAgentSession__dlm s ON s.ssot__Id__c = l.ssot__Individualid__c
WHERE l.ssot__AbnExperimentId__c = '<experiment ID>'
GROUP BY e.ssot__Name__c, c.ssot__Name__c, c.ssot__IsControl__c
To compare outcomes by cohort, join AIAgentInteraction, AIAgentSessionLog, or a second AIAgentTagAssociation (for example, a quality scorer) on the session ID.
Build Data 360 Reports and Dashboards

To analyze Agentforce session trace data, you can build Data 360 reports and dashboards that pull relevant information from the applicable DMOs in the session tracing data model.

Build on DMOs, not DLOs, especially after your org was migrated to streaming ingestion. DMOs combine historical (batch) and new (streaming) data.
A DMO returns data for its data space only. Therefore, build on DMOs in the data space where Session Tracing is provisioned (which is default, unless it was changed to another data space in your Salesforce org).
You can use calculated insights to create metrics that can trigger alerts.

To learn more, including required permissions, see Data 360 Reports and Dashboards.
