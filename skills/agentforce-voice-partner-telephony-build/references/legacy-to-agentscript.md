# Legacy Agent Builder agent → Agent Script

Verified on one conversion (Dec 2026): 7 legacy topics, 8 actions, project at API 66.0, org at 68.0,
CLI 2.159.7, local compiler `@sf-agentscript/agentforce` 2.9.27.

## 1. Retrieve

Manifest at **68.0** (works even when `sourceApiVersion` is 66.0; `--metadata` with v68 types
does not):

```xml
<types><members>LegacyAgent</members><name>AiAgentDefinition</name></types>
<types><members>LegacyAgent#*</members><name>AiAgentDefinitionVersion</name></types>
<types><members>LegacyAgent</members><name>AiAuthoringBundle</name></types>
<version>68.0</version>
```

`sf project generate manifest` drops `AiAgentDefinitionVersion:<Agent>#*` silently. Add that
`<types>` block by hand (Edit, after the skill generated the file).

```bash
sf project retrieve start --manifest manifest/agent-<Agent>.xml \
  --root-type-with-dependencies AiAgentDefinitionVersion --target-org <alias> --json
```

Expected: `AiAuthoringBundle ... cannot be found` (legacy agents have none). Everything else is
`Created`: the definition, version folder with `localActions/<Topic>/<Action>/{input,output}/schema.json`,
dependent flows, custom `GenAiFunction`s.

The CLI can drop `.sf/telemetry-buffer-*.jsonl` folders inside `force-app`. Delete them.

## 2. Map legacy → Agent Script

| Legacy (`AiAgentDefinitionVersion`) | Agent Script |
|---|---|
| `role`, `company`, `toneType` | `system.instructions` |
| `welcomeMessage`, `errorMessage` | `system.messages.welcome` / `.error` |
| `botUser` (in `AiAgentDefinition`) | `access.default_agent_user` (not under `config`; deprecated there) |
| `agentType EinsteinServiceAgent` | `config.agent_type: "AgentforceServiceAgent"` |
| `contextVariables` (MessagingSession/EndUser) | the scaffold's linked variables `EndUserId`, `RoutableId`, `ContactId`, `EndUserLanguage`; keep them even if unused |
| each `localTopics` entry | one `subagent`: `description` ← topic description, instructions ← `scope` + each `genAiPluginInstructions` |
| `localActions.invocationTarget` + `invocationTargetType` | `target: "flow://<ns>__<Name>"`, `"standardInvocableAction://<name>"` |
| `localActions.source` | `source: "<value>"`, copied verbatim |
| `isConfirmationRequired` | `require_user_confirmation` |
| `isIncludeInProgressIndicator`, `progressIndicatorMessage` | `include_in_progress_indicator`, `progress_indicator_message` |
| `plannerSurfaces.outboundRouteConfigs` | `connection messaging:` with `outbound_route_name: "flow://<RoutingFlow>"` |
| knowledge action const `ragFeatureConfigId` | top-level `knowledge: rag_feature_config_id:`; bind with `@knowledge.*` |

Legacy `localActionLinks` repeat the same action in several topics. In Agent Script every subagent
that uses an action needs its own copy of the action definition.

## 3. Action declarations

- Declare **every** input and output from the schema, with `is_required` matching `required`.
- Types: `lightning__recordInfoType` → `object` + `complex_data_type_name: "lightning__recordInfoType"`;
  `lightning__listType` of records → `list[object]` + `complex_data_type_name: "lightning__recordInfoType"`;
  `lightning__dateTimeStringType` → `datetime`; `lightning__dateType` → `date`;
  `lightning__richTextType` and `@apexClassType/...` → `object` + that type name.
- Store the identified record from an output (`set @variables.contact_record = @outputs.contactRecord`)
  and gate the dependent actions with `available when @variables.contact_record is not None`.
  Bind the stored record into them with `with contactRecord = @variables.contact_record`.

## 4. Errors hit and fixes

| Error | Where | Fix |
|---|---|---|
| `'date' is a reserved keyword and cannot be used as a variable name` | local compiler | Quote the input name: `"date": date` |
| `'default_agent_user' is deprecated ... Move field to access block` | local compiler | Put it in `access:` |
| `Validation failed for action(s) 'X' due to invalid attribute value for 'source'. Please specify a source when using an OOTB target.` | Agent Builder Problems panel (validate/deploy pass) | Add `source:` from the legacy action, e.g. `SvcCopilotTmpl__IdentifyCustomerByEmail` for target `flow://SvcCopilotTmpl__IdentifyCustomer`. Target and source names differ. |
| `Missing required field 'inputs'` on a `response_formats` entry | local compiler only | Builder writes this in `connection telephony:`; the org accepts it. Leave it. |
| Source-format retrieve "Succeeded" but no files | `sf project retrieve start --metadata AiAuthoringBundle:...` | Use `--target-metadata-dir <tmp> --unzip` with the exact `<Agent>_N` from `sf org list metadata --api-version 68.0` |
| ~40-character limit on action `source` names | field canvas, at commit: `Failed to find source action` | `EmployeeCopilot__AnswerQuestionsWithKnowledge` (45) published fine; watch for custom ones |

## 5. Deploy and check

```bash
sf agent validate authoring-bundle --api-name <Api> --target-org <alias> --json
sf project deploy start --dry-run --metadata AiAuthoringBundle:<Api> --target-org <alias> --json
sf project deploy start          --metadata AiAuthoringBundle:<Api> --target-org <alias> --json
sf org list metadata --metadata-type AiAuthoringBundle --api-version 68.0 --target-org <alias> --json
```

The org stores the draft as `<Api>_N`. `BotDefinition` doesn't exist until the first publish.
