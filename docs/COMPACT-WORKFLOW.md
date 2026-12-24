# v0.7.0 compact clipboard workflow

> Current v0.8.0 moves the Expressive checkbox back into the game and defaults it on. Game requests use explicit-mode v3; Windows retains model/language/context settings. The v0.7 workflow and results below are historical. See [current mode behavior](IN-GAME-MODE.md) and [manual smoke test](MANUAL-SMOKE-TEST.md).

Latest prompt update: v0.7.2 adds a [more developed comic voice](PARODY-VOICE.md), validated with 15 synthetic live samples and the same 110 offline tests. The clipboard workflow remains unchanged and v0.7 game addons remain compatible.

Current prompt update: v0.7.1 adds [direct drafts and reply requests](REPLY-DRAFTING.md), with 110 offline tests and 12 new synthetic live calls. The workflow below is unchanged. Its v0.7.0 validation counts and unchanged-persona note describe that historical release, not the current prompt. Restarting only the Windows helper enables v0.7.1 with the existing v0.7.0 addon.

The game window contains an original draft, Rewrite, an editable preview and a native-chat handoff button. A temporary copy box appears only when preparing a request. A normal action-bar macro containing `/rp` opens/focuses the panel; `/rp close` closes it. There are no game-side model, mode, language, channel or context settings.

All settings are in the Windows companion. Its shared Expressive checkbox controls game v4 requests and desktop trials and defaults to unchecked on each launch. Mode changes invalidate pending results. The context tab holds supplemental notes and the saved game-context attachment preference. Pausing stays in effect when changing that preference.

## Exactly what is automatic

After the player clicks Rewrite, the addon selects a marked request. **The player must press Ctrl+C.** A recognized Ctrl+C key-up closes that temporary box and focuses the preview; clicking the preview manually is also supported.

After the provider returns a valid result, Windows automatically replaces the unchanged clipboard and calls the system notification bell. **The player must press Ctrl+V to display the game preview.** The bell respects Windows mute/volume and does not itself update the game UI. There is no automatic in-game preview refresh or simulated input.

The preview can be edited. Handoff uses the current supported native channel and does not send. The player inspects the native channel and text, then presses Enter to send or Escape to cancel. Existing drafts, focus overrides, combat/unknown state, unavailable channels, mismatched edit boxes/channels and truncation are refused. Whispers and custom channels use manual native paste.

## Protocol and context

WOWRP/4 carries only source/context. The Windows mode is snapshotted when a copied request is observed and passed as a fixed value to the worker. v2/v3 legacy packets retain their own explicit mode; update both halves for the new workflow. Older companions ignore/reject v4 and must be restarted/updated.

On Rewrite, the addon snapshots readable zone/party information and its passive recent-NPC list. That snapshot can be present in the copied packet even in Normal mode. Windows discards all context before a Normal provider call. Expressive mode merges optional game context with Windows notes, rejecting a total above 4,000 UTF-8 bytes rather than silently truncating. Attachment settings affect provider submission, not copied data. No context, draft or target history is persisted.

Changing the source or zone invalidates the local prepared request/preview. Changing Windows mode/background invalidates pending companion results but cannot clear a result already pasted into the game. A copied request already in flight cannot be revoked by closing the addon; copy unrelated text or a fresh request to invalidate the pending clipboard replacement. Review the result because clipboard text cannot be authenticated against a game draft.

## Verification

- 106 offline tests pass, including 39 Lua 5.1 simulations. New coverage includes mode-free v4 envelopes, Windows mode/context resolution, context-budget failures before API calls, stale-result suppression, current-channel handoff, repeated macro opening, the temporary copy box, editable preview and source/zone invalidation.
- The Windows settings UI constructs in a hidden window with a fake clipboard and offline settings; Normal is the shared default. This checks construction, not visual layout in the game.
- Two fixed synthetic drafts passed Lua v4 generation, Python parsing, Windows resolution and real `gpt-6.1-sol / ultrafast` calls. Normal excluded all background; Expressive included the selected notes and scene. See [raw synthetic results](openai-live-v070-smoke.json). The persona prompt was unchanged.
- File-only installation identified Forever **1.60.1.71619 / Interface 16001**. Required APIs were checked against [the current public Forever UI snapshot](https://github.com/Gethe/wow-ui-source/tree/2b3f09328bec9bc7ccc08aa3a15090d0307d86ac); the reviewed chat, edit-box, scroll-frame, unit and combat definitions match the earlier snapshot. The public mirror does not prove an exact binary/source match. The [v0.6 validation record](LIVE-CLIENT-VALIDATION.md) remains historical.

No game was operated for these checks. Actual loading, Ctrl+C/V, key-up focus transfer, sound availability, IME behavior and native chat handoff still require the player's [manual smoke test](MANUAL-SMOKE-TEST.md). API timing is not an end-to-end game latency guarantee.
