# Agentforce Session Tracing | Salesforce Help

Source: https://help.salesforce.com/s/articleView?id=ai.generative_ai_session_trace_about.htm&type=5

QUICKSTART YOUR EINSTEIN GENERATIVE AI SOLUTION
Agentforce Session Tracing

Agentforce session tracing captures detailed agent interaction data in a unified data model on Data 360. Build dashboards, reports, and queries on this data to derive insights into agent behavior and trends. Take data-driven action while testing, debugging, and monitoring agents in sandbox or production environments.

REQUIRED EDITIONS
Available in: Enterprise, Performance, and Unlimited Editions with an Einstein for Sales, Einstein for Platform, Einstein for Service, Einstein 1 Service, or Einstein GPT Service add-on. To purchase add-ons, contact your Salesforce account executive.
About Agentforce Session Tracing

Agentforce session tracing captures details on agent interactions with users from start to finish. Agentforce session tracing ingests data from different sources (starting with reasoning engine logs) and combines everything under a session ID. The log provides detailed information into what happened during agent sessions: turn-by-turn interactions, reasoning engine executions, actions, prompt inputs and outputs, gateway inputs and outputs, error messages, and final responses.

For example, you can:

Debug agent setup and configuration issue during build time.
Learn why certain test cases failed during a batch test.
Address why an agent isn’t able to handle a set of user questions and is going off topic.

Agentforce session tracing supports all types of agents. Use session trace data to observe, monitor, investigate, and troubleshoot agent events, incidents, and behavior patterns. Get insights on captured data by running queries and reports on data model objects (DMOs).

Migration from Batch to Streaming Ingestion

Salesforce has moved Agentforce Session Tracing data from an hourly, file-based (batch) ingestion pipeline to a near real-time streaming pipeline. Salesforce is in the process of migrating customer orgs to use the new pipeline.

If you previously built queries and reports on data lake objects (DLOs), update them to query on DMOs instead. DMOs combine historical (batch) and new (streaming) data.
If you have a zero data-copy share created on a DLO for batch ingestion, then move it to a DMO (see Manage Data Shares) for streaming ingestion.

See this Salesforce knowledge article for details: Troubleshoot Agentforce Session Tracing Streaming Migration Issues.

Set Up Agentforce Session Tracing
Turn on Agentforce Session Tracing to collect and store, in Data 360, detailed data about agent sessions. By default, Agentforce Session Tracing is off. For orgs with only one dataspace, it’s turned on by default.
Data Model for Agentforce Session Tracing
The Agentforce Session Tracing data model (STDM) is a collection of Data 360 data model objects (DMOs) that contain detailed agent session trace logs. The data model also includes references to every LLM call that the reasoning engine makes to support joins with feedback data or guardrails metrics. Agent Analytics and other observability tools consume this data to provide insights into agent behavior and performance.
Get Insights from Agentforce Session Tracing Data
To analyze Agentforce session tracing data, you can use observability dashboards, run queries, and build Data 360 reports and dashboards using the Session Tracing Data Model (STDM).
Billing Considerations for Agentforce Session Tracing
Agentforce Session Tracing consumes Data 360 credits for storage used over the allocated amount.
Implement Data Governance Permissions for Agentforce Session Tracing Objects
Use Data Cloud Data Governance to protect sensitive data by setting up dynamic data masking and field-specific data exclusion policies. Grant access to the impacted Data 360 objects according to an access policy.
Agent Platform Tracing
This tracing capability provides comprehensive visibility into the actions and performance of Agentforce Agents, capturing crucial telemetry data across various services. By leveraging Data 360, users can unify this trace data with session information to create detailed reports. These reports are invaluable for monitoring Key Performance Indicators (KPIs), identifying performance bottlenecks, and quickly pinpointing the root cause of issues, ultimately enhancing the reliability and efficiency of Agent implementations.
