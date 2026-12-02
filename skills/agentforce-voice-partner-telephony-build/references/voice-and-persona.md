# Voice-ready agent and persona

## Where voice rules go

| Rule | Put it in | Why |
|---|---|---|
| Short turns, no emojis/lists/links, spoken numbers and dates, spell and read back emails, digit-by-digit case numbers, barge-in | `connection telephony:` → `reasoning.instructions` | Applies only on phone calls; chat stays rich |
| Per-reply differences (summary first, one field at a time, no source names) | `if @system_variables.current_modality == "voice": ... else: ...` in the subagent | `current_modality` is `"voice"` on Telephony and `"text"` on Messaging/ECv2 |
| Tone and persona name | `system.instructions` and `messages.welcome` | Both channels |
| Read-back before acting on email, date, time | `system.instructions` | Both channels |

Keep long scripted answers (lists with emojis) for the text branch and write a short spoken
summary plus "which part would you like to hear more about?" for voice.

Never use a nested `if`; use `if/else` blocks at one level, each with its own `|` prompt.

## Fixes from the field canvas (apply to every voice agent)

```agentscript
# router
| Select the tool that best matches ... You must always route by calling a tool;
  never answer the customer directly.

# escalation subagent
| When you escalate, call {!@actions.escalate_to_human} and don't say anything yourself
  on that turn. The platform plays the transfer message for you, and anything you say
  at the same time can cancel the transfer.

# any spoken number (case numbers were 8 digits, e.g. 00001469)
| A case number is eight digits. When the customer says it, it may reach you formatted
  as a date, a price or with spaces. Keep only the digits, add leading zeros to make
  eight digits, and read it back digit by digit to confirm.
```

Check the org's real number format first (`SELECT CaseNumber FROM Case LIMIT 5`).

## Persona and voice

1. Read the catalog for the model: `essential-skills:agentscript` →
   `references/ascript-voice-catalog-flash-2.md` (English) or `-v3-conversational.md`.
   Voice IDs differ per model; take the ID from the page for the model you set.
2. Use the **nested** format. Flash v2 is the recommended English model and the only way to
   pick a model is the nested format.

```agentscript
modality voice:
    inbound:
        filler_words_detection: True
        keywords:
            - "<Brand>"
            - "<Persona name>"
            - "<place or product names>"
    outbound:
        persona_id: "80d9e72b42ba" # Olivia, calm smooth female (Flash v2)
        model:
            id: "eleven_flash_v2"
            parameters:
                speed: 0.95
                stability: 0.6
                similarity: 0.75
        filler_sentences:
            - waiting: ["One moment while I check that.", "Let me look that up for you."]
```

Soothing female Flash v2 English options used as alternatives: Olivia `80d9e72b42ba`,
Isla (en_GB) `f0cb97499793`, Adalina `23ab4fd39384`, Lisa `2186aacff000`, Kate (en_AU) `89fe7ded7864`.

3. Add the persona name to `system.instructions` ("You are <Name>, ... If asked your name, say
   ...") and to `welcome`. Add the name to `inbound.keywords`.

## Voice block gotchas

- **Builder writes the legacy flat block** (`voice_id`, `outbound_speed`, ...) when the user adds
  Telephony in Builder. Converting to nested means rewriting the whole block: mixing formats fails
  (`Cannot mix V1 and V2 voice properties`). Key map in `ascript-voice.md`.
- **`additional_configs` (silence prompt) inside a nested block**: the docs say it's shared by both
  formats, the local compiler 2.9.27 rejects it as V1, the org's validate accepted it. We removed
  it to keep the local compile clean; re-add it if the user wants "Are you still there?".
- Don't change voice in Builder Canvas after editing the script: Canvas and script use different
  formats and can leave the block inconsistent.
- The CLI preview is text only. Voice is only heard in Builder Voice Preview or a real call.
- Builder Voice Preview never runs the escalation flow.
