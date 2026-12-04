# Agent Script Reference: Configure Action Output Format with Render Rules

Use a render rule to specify different action output formats for different channels. For example, you can tell Agentforce to render the action's output as a rich text link when customers are using a Messaging connection, and in the default format when customers are using a web browser. For wording and tone, use [connection instructions](https://help.salesforce.com/s/articleView?language=en_US\&id=ai.agent_connection_instructions.htm\&type=5) instead.

## Set Up a Render Rule

1. **Add a response format to the connection** in Agentforce Builder. Choose a pre-built format, which needs no setup, or create a custom one. A render rule can reference only formats that the connection owns. For custom connections, this maps to `AiResponseFormat` and `AiSurface.responseFormats`. See [Response Formats for Custom Connections](https://developer.salesforce.com/docs/ai/agentforce/guides/custom-connections/custom-connections-response-formats.md).
2. **Add a render rule to the action** in your Agent Script. See [Syntax](#syntax).

## Syntax

To add a render rule, add a `when` clause to your reasoning action definition. You can add one clause for each connection. Each `when` clause specifies the response format to render and, optionally, whether to end the turn.

```sfdocs-code {"lang":"agentscript", "title": "Example: Render Rules for Two Connections"}
reasoning:
    actions:
        get_menu: @actions.Get_Menu
            with location=...

            when @connection.messaging
                render: @response_formats.messaging_rich_link

            when @connection.customer_web_client
                render: @response_formats.es_type_message
                    show_and_return: True
```

### Usage Rules

- You must declare your connections before using them in a render rule. See [Connection Identifiers](../ascript-blocks.md#connection-identifiers).
- Set `render` to `@response_formats.<name>`, where `<name>` is one of the [formats you can render](#response-formats-you-can-render), or use the long form described in the next section.
- If the action has no displayable output, Agentforce has nothing to show the customer. Set `is_displayable: True` on at least one of the action's outputs.
- Don't use render rules on router subagents, or inside or together with `if`, `set`, or `else`.

### Long Form For Render

You can also write the full path to a format on the connection.

```sfdocs-code {"lang":"agentscript", "title": "Example: Long Form for render"}
when @connection.messaging
    render: @connection.messaging.response_formats.messaging_rich_link
```

In the long form, the connection name must match the connection in the `when` clause. You can't point to a format that belongs to another connection.

## End the Turn with show_and_return

By default, after an action runs the agent reasons again. It can decide not to show the result, or reply with a follow-up question in prose.

Add `show_and_return: True` to a render clause to end the turn after the action runs. The agent publishes the action's displayable output and the connection renders it. This makes it more likely that the output reaches the customer, but it doesn't guarantee it. On `customer_web_client`, where `es_type_message` is the only format, this is the main benefit of a render rule.

`show_and_return` is optional and defaults to `False`, which is the normal behavior for agent actions.

## Response Formats You Can Render

| Format                              | Supported connections                                       | What the client receives                                                                                                                           |
| ----------------------------------- | ----------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------- |
| `@response_formats.json`            | Messaging only                                              | A `StaticContentMessage` with `staticContent.formatType: "Text"`. The action output is a JSON string in `staticContent.text`, with no structuring. |
| `@response_formats.es_type_message` | Enhanced Chat v2, Agentforce Mobile (`customer_web_client`) | A generic Lightning types wrapper. You can't choose a specific Lightning type.                                                                     |
| Pre-built messaging formats         | Messaging                                                   | Output structured to the format's schema. See the next table.                                                                                      |
| Custom formats                      | Connections that own the format                             | Output structured to the format's schema. In Messaging, a custom format wraps a Messaging Component. Other connections use standard JSON formats.  |

Enhanced Chat v2 and Agentforce Mobile don't support JSON or Messaging Component formats. `json` is a reserved built-in format name. Don't declare a response format with that name.

### Pre-Built Messaging Formats

| API name                        | Messaging component      | Notes                                                                     |
| ------------------------------- | ------------------------ | ------------------------------------------------------------------------- |
| `messaging_choices`             | List selector or buttons |                                                                           |
| `messaging_choices_with_images` | Carousel                 | Falls back to a list or buttons on channels that don't support carousels. |
| `messaging_rich_link`           | Enhanced link            |                                                                           |
| `messaging_time_picker`         | Time selector            | Apple Messages for Business only. Other clients show a list.              |
| `messaging_audio`               | Audio note               | WhatsApp only.                                                            |

### Example Payload for json

For `json`, the Messaging client receives the action output as a JSON string in `staticContent.text`. The envelope `type` is `SURFACE_ACTION__JSON`. Here's a trimmed example for an action that returns store hours.

```json
[
  {
    "type": "SURFACE_ACTION__JSON",
    "value": "{\"id\":\"1d67886f-...\",\"messageType\":\"StaticContentMessage\",\"staticContent\":{\"formatType\":\"Text\",\"text\":\"{\\\"stores\\\":[{\\\"name\\\":\\\"Downtown\\\",\\\"hours\\\":\\\"9am-5pm\\\"}]}\"}}"
  }
]
```

The client parses `staticContent.text` out of the payload. The `json` format doesn't add any structure or styling, so a client that renders the text directly shows the raw action output.

## What Happens at Runtime

- **No matching rule for the current connection.** The agent chooses the response format as it does without render rules.
- **`json` on a connection other than Messaging.** The render rule is ignored and the agent chooses the format as usual. It isn't an error.
- **Format missing from the connection.** The agent falls back to choosing the format.
- **Output can't populate the format.** That output is dropped. Other outputs in the same turn still render. If nothing else was shown, the customer gets an empty response, so check that your action output fits the format.
- **Raw `json` output isn't filtered.** The client receives the action output unchanged, so redact personally identifiable information (PII) in the action itself.

## Limitations

- Slack and Help for Lightning are currently unsupported.
- There's no tooling to confirm that a rule matched, and runtime fallbacks don't appear in the customer's response. Test on the target channel.

## Related Topics

- Pattern: [Configure Response Formats by Connection](../patterns/ascript-patterns-render-rules.md)
- Reference: [Actions](ascript-ref-actions.md)
- Reference: [Tools (Reasoning Actions)](ascript-ref-tools.md)
- Guide: [Custom Connections](https://developer.salesforce.com/docs/ai/agentforce/guides/custom-connections/custom-connections.md)
- Help: [Manage Connection Instructions and Response Formats](https://help.salesforce.com/s/articleView?language=en_US\&id=ai.agent_connection_instructions.htm\&type=5)
