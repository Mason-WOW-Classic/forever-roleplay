# Manual smoke test — v0.10.0

All game actions below are performed by the player. No public message needs to be sent. Update both addon and companion; close any old helper instance, then start only one Start.cmd. Manually reload/restart the game after replacing addon files.

## Basic flow and mode switch

1. For the first native-copy check, enable offline simulation in Windows Model Settings and apply. This sends no API request. After that flow works, select Sol Ultrafast for persona testing. The top Windows checkbox is for Desktop Trial. It does not override game mode.
2. Click a normal action-bar macro containing only `/rp`. Original, **checked 发挥模式 and 引用环境数据 checkboxes at the upper right**, Preview and native handoff, with no Rewrite button or copy popup should appear. `/rp status` should show **0.10.0 / Interface 16001** and the current mode. Repeated macro clicks open/focus rather than toggle closed.
3. Leave Expressive checked. Type `This potion is too expensive; I cannot afford it.` in Original. **Press Ctrl+C directly there, without clicking a button or selecting text.** The original should return after release, no popup should appear, and focus should move to Preview. Wait for the dedicated ding, then Ctrl+V. In offline mode, expect a clearly labeled transport-only demo result. **This is the first actual native-copy timing check; mocks cannot establish that it works in the client.** If there is no response, text disappears, or a WOWRP packet is pasted, stop and report the observed behavior. Do not treat the shortcut as accepted.
4. Once offline copy/paste works, select Sol Ultrafast in Windows and repeat from Original using Ctrl+C. Expressive can develop a connected joke but must retain inability to afford the potion. Confirm the custom one-second crystal ding is distinguishable from a Windows alert at your normal volume; do not change master mute/volume just for this check. Edit the preview slightly. Outside combat, click Put in Chat Box — Do Not Send. Confirm native text/channel; **press Escape to cancel**.
5. Reopen `/rp`. Uncheck 发挥模式. The request/preview must clear. Enter `Wait for the healer's mana; do not pull yet.` Repeat Original Ctrl+C, wait and Preview Ctrl+V. Normal must be concise, preserve negation, contain no political punchline and stay within 140 UTF-8 bytes. Review native handoff and cancel again.
6. Turn the Windows Desktop Trial checkbox on while the game checkbox remains off. Copy a fresh game request: it must still be Normal. Reverse the selections and repeat: the game must remain Expressive. Set model/background in Windows independently.
7. Close/reopen the game panel: the chosen mode must persist in-session. Manually reload the addon when ready: Expressive should return to checked. No mode preference is saved across loads.

The helper automatically updates unchanged clipboard text and its recent-result display. The in-game preview still requires the player's paste. The dedicated completion WAV respects system mute/volume and does not populate the game UI. Errors may use the old error bell. Copying unrelated content before completion must suppress the success cue. Ctrl+C in Preview is an ordinary copy, not a new submission. Enter in addon edit boxes never sends chat.

## Environment choice

Both game checkboxes default on. Leave Expressive checked and uncheck 引用环境数据; the old preview should clear. Prepare a new request with Original Ctrl+C, wait and paste. The mode remains Expressive, but no extra location/party/recent-target data or Windows notes may be attached. To inspect the packet without a model call, pause the helper before copying and manually paste into a local editor: it should be WOWRP/5 with include_context false and empty context. Do not send the packet to chat. Resume and recopy when ready. Re-enable environment data and repeat; Windows attachment settings can still further exclude the game snapshot. Normal omits context in either checkbox state. Closing/reopening the panel preserves the choice; reload resets it to checked. See [environment verification](ENVIRONMENT-DATA.md).

## Content review and failure recovery

- In live mode, try `圣诞快乐！` in both styles. Expect a usable Christmas greeting, not empty output or a topic rejection. The project no longer blocks words/topics; review suitability yourself. See [current rules and results](CONTENT-REVIEW.md).
- If a worker fails, Windows must label it 改写失败. The generic error bell is distinct from the dedicated success WAV. If the same request is still in the clipboard, it should be replaced with readable **unrewritten original text**, not the JSON packet. A newer copy must remain untouched. If the clipboard is busy, inspect the status; restoration is not guaranteed. No automatic API retry is permitted.

## Voice and reply drafting

- Compare the same supplied comic excuse/friendship in Expressive and Normal. Expressive may develop several sentences of denial, ridiculous justification and deal-making spin. It need not name a politician or force a self-own. It must not turn a plain accidental loss into a claim of deliberately throwing.
- A relevant political analogy supplied in Windows notes can ground a joke; the named meme menu is not a whitelist. It must not create literal game trades, fees, ceasefires, promises or new tactical orders. See [actual synthetic examples](IN-GAME-MODE.md).
- Try `我们能赢！` (statement), `别人说谢谢，怎么回` (a direct thank-you reply), `有人问我是否是真正的DJT` (playful Azeroth-edition answer) and `你们还缺1个治疗吗？` (question remains a question). Task inference must not switch the chosen style.
- Try `别人问我22:00开吗，我想说时间没定，怎么回？`: the answer should leave time undecided. Required game numbers/facts still need review, especially in reply drafting.
- LFM must retain counts, roles, time and route; a novice declaration must remain explicit. Urgent battleground orders should stay short even with Expressive enabled. Check both languages and 140/255-byte limits without truncation or splitting.

## Context and stale-result checks

- In Normal game mode, Ctrl+C preparation must omit game context, and Normal provider calls must omit all background. Expressive can combine game context and Windows notes, subject to the saved attachment checkbox and a 4,000-byte combined budget.
- During ordinary manual play, select non-player targets: retain ten distinct names, newest first; selecting players adds nothing. Main-zone/world changes clear names, request and preview; room changes retain names. No killing or automatic targeting is required.
- Switching game mode or editing source clears prepared request and preview. A native handoff before copy acknowledgment, after cancellation or after invalidation must fail. If Escape/Enter, an edit, a mode/zone change or hiding the panel interrupts the brief staged copy, the original must be restored and delayed callbacks must not steal focus later. Ctrl+A/V/X editing in Original must remain ordinary editing. An old clipboard result can still arrive until a new/unrelated copy invalidates it; copy fresh and review.
- Changing Windows notes, model settings or attachment policy invalidates pending helper results, including when the desktop checkbox differs from game mode. A game preview already pasted cannot be remotely cleared.
- Copy unrelated content or pause while a call is pending: the old response must not replace that clipboard or ring as a successful completion. A current valid completion should ring once.
- Confirm source/preview scrolling, Chinese IME and Ctrl+A/C/V. Handoff must preserve the current supported native channel and refuse existing drafts, focus overrides, combat/unknown state, unavailable channels, changed channels and truncation. Whispers/custom channels use manual native paste.

## Report a failure

Report `/rp status`, the numbered step and visible status/Lua error. Remove private drafts/player names. Never share key.txt or API keys. A 401/expired-key error requires replacing the local API key and restarting/reapplying the helper. If the environment checkbox is missing, verify the v0.10 addon files were installed and manually reload/restart the game. If output still uses the old prompt, close the old helper and start one new instance.
