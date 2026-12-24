# Manual smoke test — v0.8.0

All game actions below are performed by the player. No public message needs to be sent. Update both addon and companion; close any old helper instance, then start only one Start.cmd. Manually reload/restart the game after replacing addon files.

## Basic flow and mode switch

1. In Windows Model Settings, choose Sol Ultrafast for live mode or keep offline simulation for an initial transport check. The top Windows checkbox is for Desktop Trial. It does not override game mode.
2. Click a normal action-bar macro containing only `/rp`. Original, a **checked 发挥模式 checkbox at the upper right**, Rewrite, Preview and native handoff should appear. `/rp status` should show **0.8.0 / Interface 16001** and the current mode. Repeated macro clicks open/focus rather than toggle closed.
3. Leave Expressive checked. Enter `This potion is too expensive; I cannot afford it.` Click Rewrite, press Ctrl+C in the selected temporary request, wait for the Windows bell/status, then Ctrl+V into Preview. The reply can develop a connected joke but must retain inability to afford it. If a WOWRP packet is pasted, inspect the helper before proceeding.
4. Edit the preview slightly. Outside combat, click Put in Chat Box — Do Not Send. Confirm native text/channel; **press Escape to cancel**.
5. Reopen `/rp`. Uncheck 发挥模式. The request/preview must clear. Enter `Wait for the healer's mana; do not pull yet.` Repeat Rewrite, Ctrl+C, wait and Ctrl+V. Normal must be concise, preserve negation, contain no political punchline and stay within 140 UTF-8 bytes. Review native handoff and cancel again.
6. Turn the Windows Desktop Trial checkbox on while the game checkbox remains off. Copy a fresh game request: it must still be Normal. Reverse the selections and repeat: the game must remain Expressive. Set model/background in Windows independently.
7. Close/reopen the game panel: the chosen mode must persist in-session. Manually reload the addon when ready: Expressive should return to checked. No mode preference is saved across loads.

The helper automatically updates unchanged clipboard text and its recent-result display. The in-game preview still requires the player's paste. The bell respects mute/volume and does not populate the game UI. Enter in addon edit boxes never sends chat.

## Voice and reply drafting

- Compare the same supplied comic excuse/friendship in Expressive and Normal. Expressive may develop several sentences of denial, ridiculous justification and deal-making spin. It need not name a politician or force a self-own. It must not turn a plain accidental loss into a claim of deliberately throwing.
- A relevant political analogy supplied in Windows notes can ground a joke; the named meme menu is not a whitelist. It must not create literal game trades, fees, ceasefires, promises or new tactical orders. See [actual synthetic examples](IN-GAME-MODE.md).
- Try `我们能赢！` (statement), `别人说谢谢，怎么回` (a direct thank-you reply), `有人问我是否是真正的DJT` (playful Azeroth-edition answer) and `你们还缺1个治疗吗？` (question remains a question). Task inference must not switch the chosen style.
- Try `别人问我22:00开吗，我想说时间没定，怎么回？`: the answer should leave time undecided. Required game numbers/facts still need review, especially in reply drafting.
- LFM must retain counts, roles, time and route; a novice declaration must remain explicit. Urgent battleground orders should stay short even with Expressive enabled. Check both languages and 140/255-byte limits without truncation or splitting.

## Context and stale-result checks

- In Normal game mode, Rewrite must omit game context, and Normal provider calls must omit all background. Expressive can combine game context and Windows notes, subject to the saved attachment checkbox and a 4,000-byte combined budget.
- During ordinary manual play, select non-player targets: retain ten distinct names, newest first; selecting players adds nothing. Main-zone/world changes clear names, request and preview; room changes retain names. No killing or automatic targeting is required.
- Switching game mode or editing source clears prepared request and preview. A native handoff before copying, after cancellation or after invalidation must fail. An old clipboard result can still arrive until a new/unrelated copy invalidates it; copy fresh and review.
- Changing Windows notes, model settings or attachment policy invalidates pending helper results, including when the desktop checkbox differs from game mode. A game preview already pasted cannot be remotely cleared.
- Copy unrelated content or pause while a call is pending: the old response must not replace that clipboard or ring as a successful completion. A current valid completion should ring once.
- Confirm source/preview scrolling, Chinese IME and Ctrl+A/C/V. Handoff must preserve the current supported native channel and refuse existing drafts, focus overrides, combat/unknown state, unavailable channels, changed channels and truncation. Whispers/custom channels use manual native paste.

## Report a failure

Report `/rp status`, the numbered step and visible status/Lua error. Remove private drafts/player names. Never share key.txt or API keys. A 401/expired-key error requires replacing the local API key and restarting/reapplying the helper. If the game checkbox is missing, verify the v0.8 addon files were installed and manually reload/restart the game. If output still uses the old prompt, close the old helper and start one new instance.
