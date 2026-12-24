# Manual smoke test — v0.7.2

The v0.7.2 prompt update works with the existing v0.7.0/v0.7.1 addon: restart only the Windows helper to use the stronger Expressive voice. Expressive resets to unchecked at startup; enable it yourself for parody testing. The full installation procedure below applies when replacing addon files.

All game actions below are performed by the player. No public chat message needs to be sent to complete the test. Update the addon and companion together, close any old companion instance, then start only one copy of Start.cmd. Restart the game yourself to load the updated files.

## Basic flow

1. In Windows, click Sol Ultrafast for live mode, or keep offline simulation for the first clipboard check. Leave the shared Expressive checkbox at the top **unchecked**. The game has no mode/settings controls.
2. Create an ordinary WoW macro containing only `/rp`, place it on an action bar, and click it. The small panel should contain Original, Rewrite, Preview and a chat-handoff button. Repeated clicks should focus/open it rather than toggle it closed. `/rp status` should show **0.7.2 / Interface 16001** (or 0.7.0/0.7.1 for a compatible existing addon).
3. Enter `Wait for the healer's mana; do not pull yet.` Click Rewrite (改写). In the temporary selected request box, press **Ctrl+C**. It should close and focus Preview; if it does not, click Preview manually.
4. Wait for the Windows completion bell/status. Press **Ctrl+V** in Preview (预览). If sound is muted, check the Windows status yourself. If the pasted text is still a WOWRP request, do not hand it off; check the helper and replace the preview after processing completes.
5. Confirm the Normal result preserves waiting and negation without a political joke. Edit the preview slightly yourself to verify it is editable. Outside combat, click Put in Chat Box — Do Not Send. Confirm the selected native channel and edited text, then **press Escape to cancel**.
6. In Windows, enable Expressive mode. Optionally supply a short note in Expressive Context and choose whether to attach game context. Return to the game, click the macro and enter `This auction-house potion is far too expensive.` Click Rewrite, Ctrl+C, wait for the bell, then Ctrl+V into Preview. Check that a joke, if present, fits the draft and does not invent actual price movements or player abilities. Inspect native handoff and cancel with Escape again.

The clipboard completion and Windows recent-result display are automatic; the in-game preview requires the player's paste. The macro never sends chat. Normally the helper can remain minimized while you play; changing its settings requires opening it yourself.

## Reply drafting checks

Using the same copy/wait/paste flow, try `我们能赢！` (a direct statement), `别人说谢谢，怎么回` (an actual thank-you response), and `有人问我是否是真正的DJT` (a playful Azeroth-edition answer). `你们还缺1个治疗吗？` must remain a question. Check both manual style selections; selecting Reply must not enable Expressive by itself. For `别人问我22:00开吗，我想说时间没定，怎么回？`, confirm the answer leaves the time undecided. Review facts and cancel native chat with Escape; no public message is needed.

## Stronger Expressive voice

With Expressive manually enabled, compare a supplied comic excuse (e.g. claiming a loss was intentional and a lore character is a friend) against Normal. Look for several connected sentences developing the premise rather than only catchphrases. Check that a plain accidental loss does not acquire a claim of deliberately throwing, LFM retains counts/time/route, stated inexperience remains explicit and urgent battleground orders stay short. Review before native handoff and cancel with Escape. See [actual synthetic examples](PARODY-VOICE.md).

## Additional checks

- Close the temporary copy box before copying: the cancelled preparation must not hand off an old result. Editing the source or changing main zones must clear request/preview. Long fields should scroll with the wheel, thumb and cursor. Verify your Chinese IME and Ctrl+A/C/V.
- Changing Windows mode or Expressive notes while a call is pending must invalidate that pending result. Copy a new request. A preview already pasted into the game cannot be cleared remotely; inspect it yourself.
- Windows Normal mode must exclude both Windows notes and the game snapshot from the model call. The copied packet can still contain scene data because the game cannot see the Windows checkbox. Expressive mode sends only the game context selected for attachment, plus the Windows notes. Over 4,000 combined UTF-8 bytes must fail before an API call.
- Manually select NPCs/creatures during normal play. At most ten distinct non-player names should be retained, newest first. Selecting a player adds nothing. Main-zone/world changes clear the list; room changes preserve it. No killing or automatic targeting is needed.
- Handoff must preserve the current supported native channel. Existing native drafts, focus overrides, unavailable group/guild channels and combat/unknown state must be refused. Whispers/custom channels require manual native paste; no automatic fallback to Say.
- Copy unrelated content or pause during a rewrite: the result must not overwrite the new clipboard. A successful current completion should ring once. The bell respects system volume/mute.
- Normal model output is limited to 140 UTF-8 bytes, Expressive to 255. Manual game-preview edits use the final 255-byte chat budget. No automatic truncation/splitting or sending is allowed.

## Report a failure

Report the version/build from `/rp status`, the numbered step and the Lua error or visible status text. Remove private drafts/player names. Never share key.txt or API keys. For a 401/expired-key error, replace the local key and restart the companion or reapply settings. If the new macro window never reaches the helper, confirm the old companion was closed and the updated version is running.
