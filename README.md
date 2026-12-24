# ForeverRP v0.10.0

ForeverRP rewrites WoW chat and drafts replies in a satirical **Real DonaldTrump** voice. A small game window holds the original, **default-on Expressive and Reference Environment Data checkboxes** and an editable preview; **Ctrl+C in Original submits a rewrite without a button or popup**. The Windows companion handles model, language and context settings. The player copies, pastes, reviews and sends manually.

Prepared for **Forever 1.60.1 / Interface 16001**, with local build metadata checked against **1.60.1.71619**. Offline tests and synthetic API calls pass; actual game loading, IME/input and chat acceptance still require the player's manual test. No game UI automation is used. MIT license; copyright Mason-WOW-Classic. This project has no Blizzard approval or compliance certification.

The UI uses Chinese labels. English descriptions below include those labels where useful. Some historical evaluation reports are in Chinese.

## Game workflow and mode switch

1. Start one copy of **Start.cmd** in Windows. Under **Model Settings (模型设置)**, configure the model or choose **Sol Ultrafast**. A clean installation starts in offline simulation, which checks transport without generating persona text.
2. Update both halves for v0.10.0: restart the Windows companion before loading the new addon. This release adds the game environment checkbox and a mode/context-choice request format. Reload/restart the game yourself after replacing addon files. Create an ordinary action-bar macro containing only `/rp`.
3. Click the macro to open/focus the panel. The **Expressive Mode (发挥模式)** checkbox is beside Original, at the top right. It starts **checked each time the addon loads**. Uncheck it for Normal; check it again for Expressive. Beside it, **Reference Environment Data (引用环境数据)** also starts checked. Uncheck that control to omit all attached scene data, including Windows supplemental notes, without changing the voice mode. Closing/reopening preserves both choices for the session.
4. Enter a draft or reply request in **Original (原文)** and press **Ctrl+C** there. No selection, Rewrite click or new window is needed. The request is staged in the same box for native copying; the original is then restored and focus moves to Preview. Native timing still needs your first manual offline test.
5. Wait for the dedicated crystal-ding completion sound, then press **Ctrl+V** in **Preview (预览)**. The result is editable. If you paste a WOWRP request, processing has not completed or failed: inspect Windows status before trying again.
6. Review the text. Outside combat, click **Put in Chat Box — Do Not Send (放入聊天框（不发送）)**. Check the current native channel and text, then press **Enter yourself**, or **Escape to cancel** during testing.

Changing either game checkbox clears the prepared request and preview. Press Ctrl+C in Original to copy a fresh request; do not paste an old result after switching. The game cannot revoke a copied request already being processed or authenticate external clipboard text against a draft. The new copied request invalidates the old companion result.

**The game checkbox determines the game request's mode.** The Windows checkbox is labeled **Desktop Trial (桌面试用)** and does not override an explicitly supplied game mode. It also defaults to Expressive on startup. Other settings remain in Windows. Full current behavior and evidence: [environment-data choice](docs/ENVIRONMENT-DATA.md), [Ctrl+C workflow and sound](docs/SHORTCUT-WORKFLOW.md), [in-game mode switch](docs/IN-GAME-MODE.md), [manual smoke test](docs/MANUAL-SMOKE-TEST.md).

## Voice, jokes and reply drafting

| Selection | Behavior |
|---|---|
| Expressive, checked by default | Develop one relevant comic premise through denial, shameless spin, absurd justification, grandiosity and a punchy closer. Several short sentences can form one bit. Maximum 255 UTF-8 bytes. |
| Normal, unchecked | Concise translation, RP wording or drafted answer. Light confidence, selective caps, “folks” and “tremendous”; no added political punchlines. Maximum 140 UTF-8 bytes. |

Expressive is more than a literal translation decorated with catchphrases. A supplied ridiculous excuse, intentional concession or fictional friendship can be amplified in character. Generic deal-making bravado is welcome; self-deprecation and political name-dropping are optional. Urgent combat instructions stay short and useful. Recruitment keeps counts, roles, time, route and requirements; never invent dungeon experience, leadership, fees or carry promises.

Real-world political analogies are welcome beyond the meme menu: foreign-policy spin, diplomacy, tariffs, business branding, press conferences and declaring victory after an unmet objective. A reference can name public figures/governments or remain implicit. A figurative “beautiful deal” does not mean a new game trade, payment or tactical agreement. Keep the actual game outcome intact; do not invent factual news, quotes or evidence to support a joke. The project no longer applies a subject-word blacklist or blank-on-topic rule; the player reviews content before sending. See [content review and failure recovery](docs/CONTENT-REVIEW.md). See [comic voice development](docs/PARODY-VOICE.md) and [current political mapping examples](docs/IN-GAME-MODE.md).

The model independently distinguishes a message to **rewrite** from a request to **draft a reply**. “我们能赢！” remains a statement; “你们还缺1个治疗吗？” remains a question. “别人说谢谢，怎么回” produces an actual thank-you response; “有人问我是否是真正的DJT” produces a playful Azeroth-edition answer. Ambiguous intent defaults to rewriting. Missing schedules, roles and experience must not be invented. Task metadata appears only in the Windows status, never in the clipboard. See [reply-drafting rules](docs/REPLY-DRAFTING.md).

Both tasks return one physical line, with no commands, game escapes or automatic splitting. Display wrapping depends on the font and chat width. Local guards check mode/task, length, controls and commands. Literal rewrites also retain the exact Arabic-numeral check. Reply requests can quote numbers the intended answer rejects, so reply facts/numbers rely on the prompt and player review. Humor and full semantic fidelity cannot be automatically guaranteed.

## Windows settings and desktop trial

Requires Windows and Python 3.10+ with Tkinter. The launcher recognizes an existing Codex Python runtime. No pip dependencies are needed to run the companion. Run only one instance. Start.cmd opens the model-settings tab; for development use `python -m companion.app`.

Put a single-line OpenAI API key in `key.txt` beside Start.cmd, or set `OPENAI_API_KEY` / `WOW_RP_API_KEY`. Automatic key-file loading is restricted to `https://api.openai.com/v1`. Keys are excluded from settings and release bundles. The **Sol Ultrafast** preset uses `gpt-6.1-sol / ultrafast / low`, English output by default. The small-model preset uses `gpt-5.4-mini / default / none`. API usage is separately billed and does not use a Codex chat subscription allowance. Model references: [Sol](https://developers.openai.com/api/docs/models/gpt-6.1-sol), [Ultrafast](https://developers.openai.com/api/docs/guides/ultrafast-mode).

The GPT-6 path uses Responses, strict JSON Schema, `store=false`, low reasoning and a 1,024-token output limit. Mini uses Chat Completions, no reasoning and a 384-token output limit. There are no automatic retries, model switches or tier fallbacks. Other compatible endpoints must support non-streaming Chat Completions. Remote endpoints require HTTPS; local HTTP is allowed. Review session/environment keys when changing providers. Non-secret configuration is stored in ignored settings.json; the mode checkbox is not saved.

For a game-free trial, open **无游戏试用**, choose the desktop checkbox, enter a draft and click **Prepare Copy (准备复制)**. Press Ctrl+C in the selected request, wait for the bell and paste into the result box yourself. The recent-result display updates automatically and is session-only. The helper watches while minimized without stealing focus. **Pause (暂停)** stops processing; closing the window exits.

## Expressive context

The in-game **Reference Environment Data (引用环境数据)** checkbox controls whether any extra scene context is attached to a new request. It defaults on. When off, the addon skips snapshot capture and the companion skips both the game scene and Windows supplemental notes. Original message text is preserved, including any location the player typed explicitly.

Windows **Expressive Context (发挥背景)** holds optional notes and the saved game-context attachment preference. Notes remain in memory. In game Expressive mode with environment data enabled, Ctrl+C snapshots readable location/subzone, party names/classes and the ten most recently selected distinct non-player names. Normal game mode does not capture/attach that scene snapshot; the helper excludes all context from Normal provider calls.

When the game environment checkbox is checked, the helper combines Windows notes with the optional game snapshot for Expressive requests, regardless of the desktop trial checkbox. Disabling attachment excludes the game part from the model call, not from an already copied request. Combined context above 4,000 UTF-8 bytes is rejected before an API call rather than truncated. Changing notes or attachment policy invalidates pending helper results; copy a new request.

Recent names come only from manual target changes. Players, unknown identities and restricted/unreadable values are skipped. Retargeting moves a name to the front. Main-zone/world transitions clear the list; room changes preserve it. No GUIDs, combat logs, kills, automatic targeting or saved target history are used. Names do not prove hostility, a kill, current targets, player expertise or party roles. See [recent-target context](docs/RECENT-TARGETS.md).

## Installation and transport

Copy `addon/ForeverRP` into the Forever client's `Interface/AddOns/` directory. Both TOCs declare Interface 16001 and the same source list. Alternatively, use the file-only installer:

```powershell
python tools/install_addon.py --client "C:\Program Files (x86)\World of Warcraft\_forever_"
python tools/install_addon.py --client "C:\Program Files (x86)\World of Warcraft\_forever_" --install
```

The first command inspects only. The second checks source hashes, backs up managed files under dist/install-backups, preserves unrelated files and supports rollback. It never launches or controls the game. Manually reload/restart after replacement. v0.10 needs both the updated addon and companion to carry and honor the new environment choice. The dedicated completion effect still uses companion/assets/complete.wav.

New game requests use a WOWRP/5 envelope carrying both voice mode and the environment choice:

```text
WOWRP/5
Real DonaldTrump
{"mode":"expressive","include_context":false,"source":"This potion is far too expensive","context":""}
```

An unchecked environment choice carries `"include_context":false` and empty context; the companion also omits Windows notes. Normal requests carry `"mode":"normal"` and empty context. Desktop trials and older v0.7 addons can still use mode-free WOWRP/4, whose fallback mode comes from the Windows desktop checkbox. v2/v3 remain supported with explicit mode; v1 is rejected. There is no automatic incoming clipboard read in the addon.

## Failure handling and verification

The helper polls clipboard sequence changes every 100 ms and processes only new marked requests. It uses no keyboard hook. Copying anything else invalidates an older result. Before replacing the clipboard, it checks the sequence and exact request while holding the clipboard lock. Pausing or changing settings invalidates pending results; resuming does not replay old contents. For a validated worker request that fails, the helper restores readable original text only if the same marked request/sequence still occupies the clipboard; a newer copy is preserved. Windows explicitly labels it unrewritten. Parse failures without a validated source, or a clipboard-access failure, leave the clipboard unchanged. There is no truncation or automatic paid retry. Successful current results play the bundled one-second WAV asynchronously, without a generic system-bell fallback or volume/mute changes. Errors can retain the existing error bell. A sound failure keeps the successful text result and shows a status note. The effect was generated with Sound; its exact bytes are included in the source manifest.

Native handoff refuses combat/unknown state, unavailable channels, existing drafts, focus overrides, mismatched channels/edit boxes and truncation. Whispers/custom channels require manual native paste. Enter in addon edit boxes does not send. Long fields scroll with the wheel, thumb and cursor. The game preview needs the player's paste; there is no automatic paste, simulated input or chat send.

Run `python -m unittest discover -s tests` for the **133-test suite, including 49 Lua simulations**. Lua checks require the optional developer-only Lupa 2.8 package. The hidden Windows construction check and synthetic live calls do not operate the game. The v0.10 update includes a Lua/request/resolver/fake-HTTP check proving no context field is sent when disabled; no paid calls were needed for that change. The unchanged v0.9.1 prompt removes custom topic restrictions; three current synthetic Sol/fast calls verified greetings and a formerly excluded subject. See the [current report](docs/CONTENT-REVIEW.md). Earlier prompt hashes/results remain historical. The new key-event mocks do not prove native Ctrl+C ordering: begin with the [manual offline test](docs/MANUAL-SMOKE-TEST.md). There is no automatic in-game paste.

For reviewers: [architecture/data flow](docs/ARCHITECTURE.md), [source/package verification](docs/RELEASE-VERIFICATION.md), [manual smoke test](docs/MANUAL-SMOKE-TEST.md), [acceptance history](docs/ACCEPTANCE.md). The source manifest and Git tags relate source/package bytes; they do not prove what software someone ran or guarantee account safety.

## Policy boundaries

The tool does not read/modify game memory, inject code, intercept traffic, simulate gameplay inputs or send chat automatically. Clipboard use and open source do not constitute Blizzard permission. No written approval or compliance certification is claimed.

- [Blizzard UI Add-On Development Policy](https://us.forums.blizzard.com/en/wow/t/ui-add-on-development-policy/24534)
- [Blizzard EULA](https://www.blizzard.com/en-us/legal/simple/bfbbb648-bcc6-4b78-a5c7-e2fe20c135df/blizzard-end-user-license-agreement)
- [Forever edit-box API source mirror](https://raw.githubusercontent.com/Gethe/wow-ui-source/forever/Interface/AddOns/Blizzard_APIDocumentationGenerated/SimpleEditBoxAPIDocumentation.lua)
- [Forever chat-box API source mirror](https://raw.githubusercontent.com/Gethe/wow-ui-source/forever/Interface/AddOns/Blizzard_ChatFrameBase/Shared/ChatFrameUtil.lua)
