# v0.6.0 validation record

Historical record. The current UI/protocol changed in v0.7; see [compact workflow](COMPACT-WORKFLOW.md) for current behavior and validation.

Reviewed on December 21, 2026 (Asia/Singapore). This release prepares the addon for the released Forever client; it does not claim completed in-game acceptance or Blizzard approval.

## Client and API baseline

- Local installed product: `wowf`, version **1.60.1.71542**, read from `.build.info`, `.flavor.info` and executable version metadata. Interface **16001** remains the declared target.
- Public UI source snapshot reviewed: [Gethe/wow-ui-source, forever snapshot d3c9f5a2632e742b0314bd01ac547abf30d4b8f5](https://github.com/Gethe/wow-ui-source/tree/d3c9f5a2632e742b0314bd01ac547abf30d4b8f5). This is a public source mirror, not proof that every file exactly matches a player's installed build.
- Reviewed APIs: ChatFrameUtil.OpenChat/ChooseBoxForSend; native chat type/text/capacity; EditBox and ScrollFrame methods; native Slider methods; InCombatLockdown; UnitExists, UnitIsPlayer and UnitName, including restricted-name declarations.
- Both the generic and Forever-suffix TOCs use Interface 16001, version 0.6.0, and the same ordered source list. The package includes both for loader compatibility.

## Completed checks

**94 offline tests pass, including 36 Lua 5.1 simulations.** These exercise the request protocol, input budgets, maximum-size clipboard envelope, mode/context separation, local HTTP fakes, stale/paused/out-of-order result invalidation, target history, and player-only UI actions.

New chat tests verify a full 255-byte message without a channel-prefix budget loss, unavailable channels, existing native drafts, missing/restricted APIs, wrong channels, truncation, and combat/unknown state. The tests make any chat-send or macro-send method fail if called. UI checks cover source-edit invalidation, clearing focus on hide, and bounded cursor scrolling.

The file-only installer tests verify product/build identification, unsupported-client refusal, replaced-file backups, preservation of unrelated files, and rollback after a partial copy failure. These tests use temporary fake client directories and never execute the fake Wow.exe file.

## Live model smoke check

Two fixed synthetic drafts were evaluated with **gpt-6.1-sol / ultrafast**. No game chat, real party identity or clipboard content was read for these calls. Both passed the existing format, mode, byte-length, language and topic checks.

| Mode | Synthetic source | Returned text | Time | UTF-8 bytes |
|---|---|---|---|---|
| Normal | Wait for healer mana; do not pull yet | Wait for the healer to regen mana, folks. Do NOT pull yet. | 4.389 s | 58 |
| Expressive | This auction-house potion is too expensive; context: Stormwind auction house | That AH potion costs a FORTUNE, folks. Is the bottle gold-plated like Trump Tower? | 1.135 s | 82 |

The actual drafts/context were Chinese; the source descriptions above are translated. The Normal result preserves the wait/negation instruction, and the Expressive result adds a short infrastructure/price joke without claiming a price movement or player ability. Two examples do not establish a latency SLA or broad semantic/humor accuracy. These are direct API timings, not game-to-clipboard timings. The existing persona prompt was retained.

## Manual acceptance still required

Loading the addon in the game, Ctrl+C/V, Chinese IME behavior, native chat handoff and protection/taint behavior, actual target events, group snapshots and zone transitions still require a player's manual check. No in-game pass is inferred from the source review or simulations. Follow the [manual smoke test](MANUAL-SMOKE-TEST.md); fuller historical scenarios remain in [the acceptance checklist](ACCEPTANCE.md).

Installation and subsequent validation use only file operations and offline tests. The tools do not launch the game, automate gameplay, send chat, dismiss protection errors or inject into a game process.
