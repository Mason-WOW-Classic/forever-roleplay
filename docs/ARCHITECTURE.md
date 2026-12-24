# Architecture and review notes

This document describes the shipped source, not a Blizzard endorsement or a claim about any account's historical behavior. The current implementation is v0.10.0, prepared for Forever 1.60.1 (Interface 16001). The game window is a small draft/preview panel opened by `/rp`; the default-on Expressive and Reference Environment Data checkboxes are in game while other settings remain in Windows. In-game acceptance remains a manual player check. See [current workflow and validation](SHORTCUT-WORKFLOW.md).

## Player-controlled flow

```mermaid
flowchart LR
    A[Player opens macro and writes draft] --> B[Player presses Ctrl+C in Original]
    B --> C[Request staged in same box then original restored]
    C --> D[Game mode and Windows context settings then model call]
    D --> E[Validated text replaces unchanged clipboard and bell sounds]
    E --> F[Player pastes into editable preview]
    F --> G[Player sends in native chat]
```

The addon has no HTTP client and does not read the system clipboard. It creates an editable marked request. The Windows companion watches clipboard sequence changes every 100 ms, reads bounded Unicode text, and checks the request marker. Unmarked copied text may be briefly read to inspect the marker, but is not sent to a model or saved by this project.

Game requests use WOWRP/5 with explicit source/mode/context and a boolean include_context choice. The environment checkbox defaults on. When off, the addon skips snapshot capture, the parser drops context and the helper skips Windows notes; an explicit false choice cannot be backfilled by another setting. See [environment data](ENVIRONMENT-DATA.md). The game Expressive checkbox defaults on at addon load and retains its session choice when the panel closes. Windows preserves that mode regardless of the desktop trial checkbox. Normal avoids capturing scene context and the helper discards all background; Expressive with environment data enabled merges Windows notes and the optionally attached game snapshot, rejecting a combined context above 4,000 UTF-8 bytes. Mode-free WOWRP/4 remains supported for desktop trials/older addons, with the Windows checkbox as fallback. v2/v3 retain explicit mode and previous attachment behavior; v1 is rejected.

The addon cannot learn when a remote rewrite finishes, so the dedicated Windows completion sound and clipboard update still require the player to paste an in-game preview. Ctrl+C key-down stages/selects the marked packet in Original. A short key-up UI timer restores the original and changes focus without an extra window, clipboard API call or simulated key. Native copy ordering remains unverified in the actual client; the offline key-event mocks do not reproduce C++ input behavior. Mode/source/zone changes clear local handoff state, but the helper cannot observe a game checkbox change until a fresh packet is copied. Old clipboard contents still require review. Normal/Expressive preview edits use 140/255-byte limits.

The companion replaces the clipboard only after checking the sequence and exact original request while holding the clipboard lock. Copying something else, pausing, or changing configuration invalidates an older result. A failed worker request is not retried or sent. Its readable original replaces the marked request only if the clipboard sequence and exact request still match; otherwise newer clipboard data is preserved. Windows clearly labels the restored source unrewritten.

The addon can place reviewed text in the native chat edit box after the player clicks the explicit button and acknowledges copying the prepared request, with source and mode unchanged. It reads the current supported native channel instead of offering game-side channel settings, then checks combat state, membership, an existing native draft, focus override, the returned edit box, byte capacity and final text/channel. It opens only the channel prefix first, then fills the message without the prefix. Whispers/custom/unreadable channels require manual native paste. It never calls send methods or presses Enter. The addon cannot cancel an external HTTP request after a zone change/local edit, or clear a game preview when Windows settings change; prepare/copy again and review the result.

## Message intent

The model distinguishes a direct draft (`rewrite`) from a request to compose an answer (`reply`), independently of the manual style mode. Ordinary chat questions remain questions; ambiguous input defaults to rewriting. Strict output schema carries task metadata to the helper status only; clipboard/game transport remains plain text. Reply drafts can omit numbers merely quoted in an incoming question, so exact numeral equality applies only to rewrites. Required facts, intent recognition and reply numbers still need player review. See [reply-drafting rules and evaluation](REPLY-DRAFTING.md). The current prompt permits several sentences developing one comic premise in Expressive mode, including rhetorical expansion of a supplied excuse or fictional connection. It still forbids invented operational facts and skill promises; urgent coordination stays short. See [comic voice history](PARODY-VOICE.md) and [current political mapping/mode behavior](IN-GAME-MODE.md).

## Scene context

The addon passively records up to ten distinct, readable non-player target names from explicit target changes. Retargeting a name moves it to the front. Main-zone/world transitions clear the list. No GUID, combat log, damage, kill attribution, automatic targeting, or player identity inference is used by this collector.

Location and party name/class snapshots are collected on Ctrl+C preparation only in game Expressive mode with environment data enabled. Restricted or unreadable values are skipped. Normal mode sends empty context and the helper excludes all background. Windows can exclude the game snapshot with its attachment checkbox while retaining supplemental notes. This setting changes provider submission, not already copied data. Target history and supplemental notes remain session-only.

NPC names are scene hints, not evidence of hostility, kills, skill, party membership, or the player's current target. The model is instructed to preserve the source message's requirements, uncertainty and intent. There is no project-specific subject-word filter; format/fidelity checks do not replace the player's content review.

## Data and credentials

- The configured provider receives the draft, persona instructions, selected language/mode, and optional expressive context. This can include party character names and classes if the player includes a snapshot.
- Drafts, context and recent results stay in memory. The companion does not write chat logs or persist target history.
- Non-secret model settings are saved in ignored settings.json. A session key can be entered in the settings UI or supplied through the configured environment variable.
- Automatic key.txt loading is restricted to the exact official OpenAI endpoint. A manually supplied or configured environment key is used with the endpoint selected by the user; users should review that configuration.
- OpenAI requests specify store=false. That request setting is not a claim about the provider's entire data-retention policy.
- Live evaluation tools require an explicit --live argument and use fixed synthetic drafts. Committed evaluation records contain synthetic inputs, not a user's chat history or credentials.

## Source map

| Component | Review focus |
|---|---|
| addon/ForeverRP/RecentTargets.lua | Passive target reads, player/restricted-value filtering, ten-name recency list and zone reset |
| addon/ForeverRP/Context.lua | Explicit location and party snapshots |
| addon/ForeverRP/Core.lua | Request encoding and pasted-result validation |
| addon/ForeverRP/Chat.lua | Explicit out-of-combat chat handoff, channel and text verification; no send calls |
| addon/ForeverRP/UI.lua | Macro-opened panel, Expressive checkbox, in-place Ctrl+C staging, delayed restoration, editable preview and stale guards |
| companion/core.py | v3/v4/v5 parsing, explicit mode/environment choice and Windows context resolution, prompt, HTTP calls and output checks |
| companion/clipboard.py | Windows clipboard allocation, locking and final compare/replace |
| companion/notification.py | Asynchronous bundled completion WAV; no alias fallback or mixer changes |
| companion/app.py | Clipboard polling, worker completion, explicit settings and mode controls |
| tests/ | Local HTTP fakes, coordinator checks, optional Lua 5.1 simulations |
| tools/install_addon.py | File-only product/build inspection, backups, verified copies and rollback; no game launch/input |

The ctypes allocations, locks and memmove in clipboard.py operate on the companion's Windows clipboard buffers. They do not open a game process or access game memory. There are no keyboard hooks, simulated gameplay inputs, network interception or injection mechanisms in the shipped implementation.

## Evidence and limits

The v0.10.0 suite has 133 checks, including 49 Lua simulations with the optional developer-only Lupa runtime. A hidden Windows construction check uses offline settings and a fake clipboard and verifies Expressive default-on and the initial model-settings tab. Two final synthetic live samples passed Lua v3 encoding, Python parsing/resolution and provider generation with opposite desktop/game selections; the game mode prevailed and Normal excluded context. Historical model reports retain their separate dates/prompt hashes. These are not live game acceptance tests. CI runs local tests and packaging without API keys or paid calls. The new UI tests do not establish native Ctrl+C ordering; the v0.9.1 prompt separately passed three synthetic Sol/fast calls for greetings and a formerly excluded subject. Sound tests mock playback and preserve successful text on sound failure. The new context-choice checks include a fake HTTP request with no context field and no paid model call. See [current environment verification](ENVIRONMENT-DATA.md) and [shortcut verification](SHORTCUT-WORKFLOW.md).

The source manifest and package checks allow a reviewer to relate source files to the published source bundles. A Git tag identifies a revision; hashes identify particular file bytes. Neither proves which software someone actually ran, guarantees account safety, or resolves naming/chat-content policy questions. Blizzard retains its own policy and enforcement decisions.
