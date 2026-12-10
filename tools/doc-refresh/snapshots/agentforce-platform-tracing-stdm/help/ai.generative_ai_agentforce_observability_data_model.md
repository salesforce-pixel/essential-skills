# Agentforce Observability Data Model | Salesforce Help

Source: https://help.salesforce.com/s/articleView?id=ai.generative_ai_agentforce_observability_data_model.htm&type=5

QUICKSTART YOUR EINSTEIN GENERATIVE AI SOLUTION
Agentforce Observability Data Model

The Agentforce Observability data model combines Agent Analytics and Agent Optimization data with Agentforce Session Tracing. Use it to analyze session traces, intents, large language model (LLM) calls, feedback, and Trust Layer metrics.

REQUIRED EDITIONS
Agentforce Observability is available in Salesforce Enterprise, Performance, and Unlimited Editions with Salesforce Foundations or Agentforce 1 Edition. Required add-on licenses vary by agent type.
Data Model Elements

When you turn on Agentforce Observability, the system provisions a data model in Data 360 to track agent metrics, intents, evaluations, feedback, and generated content. Elements include a data stream and its target Data Lake Object (DLO), and a semantic data model (SDM) with:

Entities such as data model objects (DMOs) and logical views
Relationships that define the joins and connections among different SDM entities
Dimensions and measurements

This illustration shows key elements.

Agentforce Observability Data Model

Data Model Entities

The following entities make up the Agentforce Observability data model. The diagram identifies the primary analytics entities, related physical DMOs, and derived logical views.

CATEGORY DMO
Session and identity
AI Agent Session
AI Agent Session Participant
AI Agent Session Log
Bot
Bot Version
AI Agent Session Participant Extended

Interactions and orchestration
AI Agent Interaction
AI Agent Interaction Step
AI Agent Interaction Message
AI Agent Topic
AI Agent Action
AI Retriever Quality Metric

Intents and evaluations
AI Agent Intent
AI Agent Intent Interaction
AI Agent Tag
AI Agent Tag Definition
AI Agent Tag Definition Association
AI Agent Tag Association
Intent Tag Association
Intent Quality Score
Session Tag Association
Interaction Tag Association

Quality, feedback, and generation
Gen AI Response Generation
Gen AI Content Quality Category
Categorized Content Quality
Gen AI Feedback
Gen AI Feedback Additional Info
Gen AI Gateway Request Object Record
Gen AI Gateway Request Object Record Content

Voice calls
Voice Call

Included when the Voice Call installation succeeds and you have Service Cloud Voice or Native Voice access. Voice Call is added automatically when you enable the Session Tracing Data Model. If you don't have that access or the installation fails, Voice Call appears gray as an unmapped object in the semantic data model.

When Voice Call is mapped, it includes Created Date, Disconnect Reason, ID, and Quality Score.

For the data model objects that receive the Observability.Agentforce tag, and the source of each object, see Agentforce Observability Tagged Data Model Objects.

Calculated Fields

The Agentforce Observability semantic layer represents the links between session tracing, interactions, intents, evaluations, and feedback. To view the model, in Data 360, go to the semantic model tab and open Agentforce Analytics Foundations.

The semantic layer provides calculated fields for querying session and agent performance data. For example, relate session duration and quality ratings by combining the Session_Count and Average_Session_Duration_clc measures with the Quality_Score_clc dimension. Track weekly or monthly performance trends by combining the Unique_Sessions_clc and Abandonment_Rate_clc measures with the Session_Date dimension.

There are two main types of calculated fields in this data model.

Measures are calculated numerical values that quantify agent performance. See Agentforce Observability Measure Formulas.
Dimensions are categorical fields for grouping, filtering, and segmenting those measures. See Agentforce Observability Dimension Formulas.

Agent Optimization contributes intent-level fields, including intent duration and quality scores.

Agentforce Observability Measure Formulas
These formulas show how Agentforce Observability calculates measures in the Agentforce Analytics Foundations semantic data model. Use them to understand the metrics available for reporting.
Agentforce Observability Dimension Formulas
These formulas show how Agentforce Observability calculates dimensions in the Agentforce Analytics Foundations semantic data model. Use them to understand the fields available for reporting.
Customize the Data Model
Edit the Service Agent Analytics Extension SDM or Employee Agent Analytics Extension SDM to adapt the standard Agentforce Observability semantic data model to your business process.
Agentforce Observability Tagged Data Model Objects
Salesforce applies the Observability.Agentforce tag to data model objects (DMOs) that exist in the dataspace. Use the tag to grant access to Agentforce Observability data.
Understand Quality Score
Quality Score is an out-of-the-box, LLM-based scorer in Agentforce Observability. It rates how well an agent's responses serve the user on a scale from 1, lowest, to 5, highest.
