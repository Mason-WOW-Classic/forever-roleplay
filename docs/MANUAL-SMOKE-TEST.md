# Manual Forever smoke test

These steps are performed by the player. The project supplies no game-input automation. No message needs to be sent to another player to complete the basic test.

## Basic flow (about two minutes)

1. Install/update the addon and companion together. Fully exit and restart the game yourself so the new TOC/source files are discovered. In the AddOns list, enable ForeverRP. Run `/rp status` and confirm version **0.6.0**, the actual client build, Interface **16001**, and a readable target-tracker status. If a Lua error appears, stop and record its text; do not dismiss a protection error as a pass.
2. Start the companion with Start.cmd. Use offline simulation first to test copying without an API call, or choose Sol Ultrafast after configuring your own working key. Every new session defaults to Normal mode.
3. Run `/rp`. Enter `Wait for the healer's mana; do not pull yet.` Leave Expressive unchecked, click Prepare Copy (准备复制), and press Ctrl+C in the selected request box. Do not paste the WOWRP/3 request into native chat.
4. After the companion reports completion, click the addon's result box and press Ctrl+V. Review the result. Offline results are explicitly marked as demonstrations and do not evaluate the persona. In live mode the instruction and negation must remain intact.
5. Outside combat, select Say and click Put in Chat Box (放入聊天框（不发送）). Confirm the complete reviewed text and the Say channel in native chat. **Press Escape to cancel the unsent draft.** If the client restricts handoff, manually choose the native channel and paste instead; record that handoff needs investigation.
6. Enable Expressive mode and enter `This auction-house potion is far too expensive.` Optionally click Read Background (读取背景), then prepare and copy again. Live output may include one fitting price/infrastructure joke, but must not invent an actual price rise, a fee, player expertise or a leadership promise. Inspect and cancel the native draft again.

## Additional checks during normal play

- Editing the source, switching mode or editing Expressive context clears the prepared request and old pasted result. Prepare and copy again. An external result already in the clipboard cannot be authenticated against a draft; inspect it yourself.
- Long source/context/request fields scroll with the mouse wheel, scroll thumb and cursor movement. Test your actual Chinese IME, Ctrl+A/C/V, and the intended window/font scale. Esc clears edit-box focus; hiding the panel clears focus. Enter in these boxes never sends chat.
- Manually select friendly NPCs or creatures as you normally play. The list should hold at most ten distinct non-player names, newest first. Retargeting a name moves it to the front. Selecting a player adds nothing. A main-zone/world transition clears the list; moving between rooms in one zone preserves it. Normal requests contain no context. No killing or automated targeting is needed.
- With no party, raid or guild, handoff to the corresponding unavailable channel must fail instead of silently selecting Say. With an existing native chat draft, handoff must preserve it.
- When naturally in combat, handoff must decline. You may manually use native chat and paste. Do not add combat workarounds or automatic retries to test this.
- Copy unrelated text while a rewrite is pending: the pending result must not overwrite it. Pause while pending: it must not be written back. HTTP errors and invalid output must preserve the copied request.
- Check normal (140 UTF-8 bytes) and Expressive (255 bytes) budgets, multi-byte text and channel selection. No truncation or automatic message splitting is allowed.

## Report a failure

Useful details are the addon version, `/rp status` client build/interface, which numbered step failed, and the Lua error text or visible status message. Remove player names or private drafts before sharing them. Never share key.txt or API keys. A 401/expired-key error comes from the model service: replace the local key and restart the companion or reapply its settings.
