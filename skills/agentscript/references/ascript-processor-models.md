# Configure Background Process Models in Agent Script

Agentforce runs background processes before and after a subagent's reasoning loop. For example, one process checks that the response is grounded in its sources, and another writes the progress messages that appear while the agent works.

By default, background processes use the same model as your agent: the agent’s reasoning model if you specify one, otherwise the [org-level model selected in Setup](https://help.salesforce.com/s/articleView?id=ai.agent_setup_select_model_provider.htm\&type=5). These processes typically don't need your most capable reasoning model, so you can use the `processors` block to give them smaller models and more efficient parameters, which can reduce latency and cost. Your subagents keep their own reasoning model.

:::note
Use the `processors` block to configure (typically smaller) models for background processes. Use the [`model_config`](ascript-model.md) block to configure (typically more capable) models for subagent reasoning.
:::

## Configurable Background Processes

Add the `processors` block at the top level of your agent script, alongside `model_config`. You can configure the model and behavior for these background processes. A process that sets its own `model_config` uses that model. Every other process uses `processors.model_config` if you set it, or the org-level model if you don't.

| Background Process           | What It Does                                                                        |
| ---------------------------- | ----------------------------------------------------------------------------------- |
| `processors.model_config`    | Configures the default model for every background process that doesn't set its own. |
| `input.short_circuit`        | Answers simple messages directly, before reasoning runs.                            |
| `input.concurrency_judge`    | Decides how to handle a message that arrives while the agent is still responding.   |
| `output.groundedness`        | Checks that the agent's response is grounded in its sources.                        |
| `output.progress_indicators` | Writes the progress messages shown while the agent works.                           |

## Background Process Model Parameters

To change how a model behaves for a background process, set `params` in that process's `model_config`.

| Parameter     | What It Does                                                                                                                | Valid Values                           |
| ------------- | --------------------------------------------------------------------------------------------------------------------------- | -------------------------------------- |
| `temperature` | Controls how random responses are. Lower values give more focused, repeatable answers; higher values give more varied ones. | `0` to `1`                             |
| `max_tokens`  | Caps the length of the model's response, in tokens.                                                                         | A positive whole number, such as `100` |

- Set parameters on `input.short_circuit`, `input.concurrency_judge`, `output.groundedness`, or `output.progress_indicators`. You can't set parameters in the default `processors.model_config`.
- If you set parameters without a model, the process keeps its current model and changes only these settings.
- If a value is out of range or the wrong type, Agentforce ignores it and uses the process's own setting.

## Example: Use One Model for All Background Processes

This example sets the agent's reasoning model, then sets a smaller, faster model as the default for every background process that doesn't set its own.

```sfdocs-code {"lang":"agentscript", "title": "Default background process model"}
model_config:
    model: "model://sfdc_ai__DefaultGPT41"

processors:
    model_config:
        model: "model://sfdc_ai__DefaultBedrockAnthropicClaude45Haiku"
```

## Example: Use a Different Model for Each Background Process

This example sets models for individual processes and leaves the rest on the org-level default. The groundedness check uses a different model than the other processes and sets the temperature to `0`. The progress messages are limited to 100 tokens.

```sfdocs-code {"lang":"agentscript", "title": "Model for each background process"}
processors:
    input:
        short_circuit:
            model_config:
                model: "model://sfdc_ai__DefaultGPT4OmniMini"
        concurrency_judge:
            model_config:
                model: "model://sfdc_ai__DefaultGPT4OmniMini"
    output:
        groundedness:
            model_config:
                model: "model://sfdc_ai__DefaultGPT4"
                params:
                    temperature: 0
        progress_indicators:
            model_config:
                model: "model://sfdc_ai__DefaultGPT4OmniMini"
                params:
                    max_tokens: 100
```

## Supported Models

Specify any [supported model](https://developer.salesforce.com/docs/ai/agentforce/guide/supported-models.md). Thoroughly test your agent with your chosen models before deploying.

## Related Topics

- [Configure Reasoning Models in Agent Script](ascript-model.md)
- [Agent Script Blocks](ascript-blocks.md)
- [Agent Script Reference](reference/ascript-reference.md)
