# v0.10.0: optional environment data

The game panel adds **引用环境数据 (Reference Environment Data)** beside Expressive. Both checkboxes start checked when the addon loads. They are independent: disabling environment data does not change the selected voice mode. Closing/reopening the panel preserves both session choices; reloading resets both to checked.

For a new Ctrl+C request with environment data off:

- The addon does not call the location/party/recent-target snapshot function.
- The copied envelope contains empty context and an explicit `include_context: false` choice.
- The companion does not read or attach Windows supplemental notes for that request. It also drops any scene string present in a malformed producer's otherwise valid disabled-context envelope.
- The provider receives the original message and ordinary persona/mode/language instructions, without an added context field. Place names explicitly written in the original are still part of that message; they are not stripped.

With environment data on, the existing behavior applies: Expressive may combine the game scene and Windows notes, subject to the Windows game-attachment preference and combined 4,000-byte budget. Normal continues to omit all context. The Windows preference can further exclude the game snapshot, but cannot override an unchecked in-game environment choice. Passive recent-target history stays local; this switch controls capture/attachment for requests rather than disabling the local history collector.

Changing the checkbox restores any staged original, clears the old preview and invalidates local handoff. Press Ctrl+C again. It affects newly copied requests, not background already submitted to a provider; the helper cannot observe an in-game click until a fresh request is copied. No automatic game input, paste or send is introduced.

## Request format and compatibility

New game requests use WOWRP/5 so an old helper cannot silently ignore the environment choice and add its own notes:

```text
WOWRP/5
Real DonaldTrump
{"mode":"expressive","include_context":false,"source":"This potion is too expensive","context":""}
```

The parser requires exactly mode/include_context/source/context with a real boolean choice. A string such as `"false"`, numeric 0/1 or a missing choice is rejected. Context is discarded when disabled before resolution, and resolution cannot backfill Windows notes. Legacy v2/v3 explicit-mode and mode-free v4 requests remain supported with their previous context behavior. New v5 requests require the updated companion; older helpers ignore them rather than submitting them without honoring the choice.

## Verification and update

**133 offline tests pass, including 49 Lua 5.1 simulations.** New coverage includes all four checkbox combinations, default-on and session preservation, no capture when disabled, canceled copy/preview state, strict boolean parsing, Windows-note exclusion and the existing clipboard-size budget. A synthetic Lua-v5-to-parser-to-resolver-to-fake-HTTP test checks the actual provider JSON has no context field when disabled. No game was operated and no paid model calls were needed. The model prompt, custom completion sound and content-review behavior are unchanged from v0.9.1.

Update/restart the Windows companion before reloading the new addon. The installer performs only verified file copies with backups. The player manually reloads/restarts the game, opens `/rp`, and checks both default-on controls. Uncheck environment data while leaving Expressive on, then use Ctrl+C, wait for the custom ding and Ctrl+V. Check that the style is still Expressive and no added place/party-specific material is required. Repeat with both controls on. This remains a player-run live-client acceptance test; model output alone cannot prove which context was transmitted, so the provider-request tests establish that part separately.
