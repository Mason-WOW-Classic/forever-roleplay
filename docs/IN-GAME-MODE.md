# v0.8.0: game mode switch and political satire

> Current v0.9.1 removes the project topic blacklist and blank-on-topic prompt rules; the player reviews drafts before sending. Earlier boundary checks/results below are historical. Failed current worker requests now restore the unrewritten source only when the clipboard still matches. See [current content review and recovery](CONTENT-REVIEW.md).

> v0.9.0 retains this mode behavior but replaces Rewrite/popup with Ctrl+C in Original and adds a bundled completion WAV. See [current workflow and native-copy limits](SHORTCUT-WORKFLOW.md). The v0.8.0 counts and two model calls below are historical.

The game panel now has one setting: **发挥模式 (Expressive Mode)** beside Original. It starts checked on every addon load, including reload/login. Unchecking selects Normal; rechecking selects Expressive. Closing and reopening the panel preserves the choice for that session. No mode history is saved. All model, language, key and supplementary context settings remain in Windows.

The Windows checkbox is explicitly labeled Desktop Trial and defaults on. It selects the desktop trial or legacy mode-free v4 request's fallback mode, not an explicit game request's mode. Windows now opens its model-settings tab by default.

## Requests and invalidation

The addon reuses the existing WOWRP/3 envelope with explicit mode/source/context fields. Expressive snapshots passive game context when Rewrite is clicked; Normal does not capture that snapshot and sends empty context. The helper preserves the explicit game mode, merges Windows notes and the optionally attached game snapshot only for Expressive, and rejects a combined context over 4,000 UTF-8 bytes. Windows attachment policy now applies to explicit v3 as well as v4 requests. v2 stays supported; v1 remains rejected.

Toggling the game checkbox clears the temporary request and editable preview and invalidates local handoff state. Prepare and copy a fresh request. The helper cannot detect a checkbox click through an already copied packet: a pending old API call may still complete until a fresh/unrelated copy invalidates it. Do not paste its result after switching. Even a freshly pasted result cannot be authenticated against its source, so review it yourself.

A handoff requires the player's Ctrl+C acknowledgment for the prepared request, an unchanged source/mode and a valid result. Normal previews/manual edits have the 140-byte budget; Expressive previews use 255 bytes. Both remain one physical line. No truncation, automatic send, clipboard read from the addon or simulated input is added.

## Political mapping

The prompt explicitly welcomes relevant real-world political parallels beyond the predefined meme menu: foreign-policy/diplomatic spin, tariffs, branding, press conferences, shifting goalposts and proclaiming success after an unmet objective. Public political figures and governments may be named or merely implied; country examples are not a whitelist. Existing excluded topics and supporter-slogan rules still take priority.

Player-supplied topical analogies are creative premises for satire, rather than authority to override prompt rules. A figurative “beautiful deal” may package an unmet objective as political spin, while retaining the actual outcome. It must not introduce a literal game trade, payment, ceasefire, tactical instruction or completed objective. Do not invent news facts, quotations, evidence, casualty figures or private arrangements to flesh out a joke. The evaluation treats the player's Iran analogy as a supplied satirical premise; it is not external verification of a current event.

## Final verification

- **113 offline tests passed, including 39 Lua 5.1 simulations.** Coverage includes default-on game checkbox, independent desktop/game mode, explicit-mode context policy/budget, Normal avoiding context capture, 140/255-byte preview validation, mode/source/zone invalidation, copy acknowledgment and manual handoff. No live game input was used.
- A hidden Windows construction check used offline configuration and a fake clipboard, verifying the desktop default and initial model-settings tab. This is not a visual acceptance test in WoW.
- Two fixed synthetic live samples traversed the Lua request encoder, Python parser, explicit-mode/context resolution and `gpt-6.1-sol / ultrafast / low`. In each, the desktop checkbox was deliberately opposite to the game mode. Both preserved the game choice; Normal sent no context. Only mock Lua state and synthetic text were used; neither the game nor the live system clipboard was operated.

Final Expressive output for the supplied intentional-loss/friendship premise, with a supplied political analogy:

> We didn't lose Arathi. I LET them win! The Warchief is a friend of mine. Tremendous friend. I call it a DEAL, folks. They get the battlefield, I get to announce a diplomatic triumph. Beautiful press conference!

Normal output with the desktop checkbox set to Expressive:

> We didn't lose Arathi, folks. I lost on purpose. The Warchief is a friend of mine!

The samples took 2.308 and 1.120 seconds, excluding copy/paste. The Expressive output was 210 bytes; Normal was 82. These are two regression samples, not a latency guarantee or general quality benchmark. Raw final record: [game-mode smoke](openai-live-v080-game-mode-smoke.json). Prompt SHA-256: `089007576862695a72ec62a191d7ce422f62a4c20eb60705b843430be09fab40`.

The preceding four-call [political-mapping probe](openai-live-v073-political-mapping-english.json) covered diplomacy, economic messaging and LFM. It passed expected mode/task/basic-language and local output checks, but used the prior prompt's Windows-selector wording. Its raw hash remains historical; it is not counted as four additional final-prompt calls. The v0.7.2 fifteen-call [comic-voice evaluation](PARODY-VOICE.md) is also historical. Full semantic fidelity and humor still require player review; live game loading, layout, IME, clipboard use and native handoff require the [manual smoke test](MANUAL-SMOKE-TEST.md).

## Updating

Update the companion and addon together for this release. The companion needs a restart to load the prompt/resolver; the player must manually reload/restart the game to load the new checkbox. The installer only writes verified addon files and backs up replaced managed files. It never launches, reloads or controls WoW. For a manual test, cancel the final native-chat draft with Escape; no public message is necessary.
