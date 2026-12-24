# ForeverRP v0.7.2

ForeverRP is a WoW RP draft rewriter with a Windows clipboard companion and a satirical **Real DonaldTrump** persona. **The game window is minimal: draft, Rewrite, and an editable preview. All mode, model, language and background settings live in Windows.** A macro opens the window. After a rewrite completes, the companion automatically replaces the unchanged clipboard and rings the system notification bell. The player pastes, reviews and sends manually.

Prepared for the released **Forever 1.60.1 client, Interface 16001**, with local build metadata checked against **1.60.1.71619**. Source/API review, offline tests and live model calls are complete. **In-game loading, input and chat acceptance still require manual verification by the player.** See the [current workflow and validation](docs/COMPACT-WORKFLOW.md) and [manual smoke test](docs/MANUAL-SMOKE-TEST.md). No game UI automation is part of the test or installation tools.

For reviewers: [architecture and data flow](docs/ARCHITECTURE.md), [source/package verification](docs/RELEASE-VERIFICATION.md), [acceptance checklist](docs/ACCEPTANCE.md). MIT license; copyright Mason-WOW-Classic. This project has no Blizzard approval or compliance certification.

The current UI uses Chinese labels. English descriptions below include the original labels where needed. Most supporting evaluation reports are also in Chinese.

## Try it without the game

1. Double-click **Start.cmd**. Requires Windows and Python 3.10+ with Tkinter. The launcher also recognizes an existing Codex Python runtime; no pip dependencies are needed to run the companion. Run only one instance.
2. A clean installation starts in offline simulation mode and makes no network calls. Under **Model Settings (模型设置)**, choose **Sol Ultrafast** to configure the tested `gpt-6.1-sol / ultrafast / low` preset, with English output by default. Live calls require your own API key.
3. Use the **Expressive Mode (发挥模式)** checkbox at the top of the Windows window. This shared setting controls new game requests and desktop trials. It is unchecked at every startup. It never switches automatically based on the draft.
4. On the trial tab, enter a draft and click **Prepare Copy (准备复制)**, then press **Ctrl+C** in the selected request box.
5. Wait for the completion bell/status, click the result box, press **Ctrl+V**, and review the text. The companion does not steal focus. The recent-result view also shows the returned text automatically; it is session-only.

The shortcut buttons provide examples for “kill the healer first,” Maraudon LFM, and auction-house prices. Changing mode or Expressive background invalidates pending results; copy a request again. The companion keeps watching the clipboard while minimized. **Pause (暂停)** stops processing; close the window to exit. For development: `python -m companion.app`.

**Clipboard transport still needs the player's Ctrl+C and Ctrl+V.** The addon cannot automatically read the returned clipboard contents. The completion sound comes from Windows, respects system mute/volume, and does not itself populate the in-game preview. If sound is unavailable, check the companion status.

## Models and credentials

Put a single-line OpenAI API key in `key.txt` in this directory, or set `OPENAI_API_KEY` / `WOW_RP_API_KEY`. Keys are excluded from settings, chat logs and release bundles. Automatic key-file loading is restricted to the exact official endpoint, `https://api.openai.com/v1`.

The **Sol Ultrafast** preset uses `gpt-6.1-sol / ultrafast / low`. The **OpenAI Small Model (OpenAI 小模型)** preset uses `gpt-5.4-mini / default / none`. Ultrafast is an API service tier with separate API usage and charges; it does not use your Codex chat subscription allowance.

In the final v0.3 context evaluation on October 28, 2026, **all 12 live Sol calls passed format, length, mode and basic language checks**, and every response reported the ultrafast tier. Median Expressive latency was **1.68 seconds in English** and **1.63 seconds in Chinese**. Across all 12 calls, the median was **1.68 seconds** and the maximum was **6.48 seconds**. These measurements include network time and the full response, not the entire clipboard workflow, and are not an SLA. See [context features and testing](docs/CONTEXT.md).

See the [style rules](docs/EXPRESSIVE-STYLE.md) for the joke menu and the [initial Sol evaluation](docs/SOL-MANUAL-EVALUATION.md) for earlier results. The historical [Astra comparison](docs/FLAGSHIP-COMPARISON.md) used older prompts and does not establish which model is faster or funnier.

The GPT-6 path uses the Responses API, strict JSON Schema, `store=false`, low reasoning effort and a 1,024-token output limit. The Mini path uses Chat Completions, no reasoning and a 384-token output limit. There are no automatic retries, model switches or tier fallbacks. References: [Sol model documentation](https://developers.openai.com/api/docs/models/gpt-6.1-sol), [Ultrafast documentation](https://developers.openai.com/api/docs/guides/ultrafast-mode).

Other compatible providers can be configured manually. Base URLs usually end in `/v1`; other providers must support non-streaming Chat Completions with `choices[0].message.content`. For example, a local Ollama endpoint can use `http://localhost:11434/v1`, an already installed model name, and the default tier. This tool does not install or start the model server. Remote endpoints must use HTTPS. Review manually entered session keys and environment variables when changing providers. Output language can be English or **Match Source (跟随原文)**. Non-secret configuration is saved to `settings.json`; the mode checkbox is not saved.

## Direct drafts and reply requests

The model now distinguishes a message you want to say from a request to compose an answer. You can use the same Original box for both; no extra checkbox is needed. This decision is independent of the manually selected Normal/Expressive style.

| Input | Task / actual live output |
|---|---|
| 我们能赢！ | Rewrite / We CAN win, folks! |
| 别人说谢谢，怎么回 | Reply, Normal / You're very welcome, folks. TREMENDOUS! |
| 有人问我是否是真正的DJT | Reply, Expressive / The Azeroth edition, folks. TREMENDOUS branding, fewer gold-plated elevators! |
| 你们还缺1个治疗吗？ | Rewrite / Do you still need 1 healer, folks? |

A normal question addressed to other players remains a question. A reply request produces one ready-to-send answer, without translating the setup or adding advice about how to respond. Ambiguous inputs default to rewriting. Missing schedules, roles and experience must not be invented; supplied facts and the intended answer take priority over scene context. The Windows completion status indicates which task was chosen, while the clipboard contains only the chat text.

The v0.7.1 evaluation used 12 synthetic live calls: all matched the expected task, manually selected mode and basic output checks. Median API duration was **1.29 seconds**, maximum **3.33 seconds**, excluding copy/paste. This small sample does not guarantee intent recognition or humor quality. See [reply-drafting rules, results and limits](docs/REPLY-DRAFTING.md).

## Expressive context

All context controls are in the Windows **Expressive Context (发挥背景)** tab. Add optional scene notes there and choose whether to attach the game context. Supplemental notes stay in memory. The checkbox controlling attachment is saved as a non-secret setting; the Expressive checkbox always resets to Normal at startup.

When the player clicks Rewrite in the game, the addon snapshots readable location/subzone and party character names/classes, plus the ten most recently selected distinct non-player names. The marked request carries that snapshot when the player presses Ctrl+C. **Because the addon cannot read the Windows mode, the snapshot may be present in the copied request even in Normal mode. The Windows companion discards all context before a Normal model call.** In Expressive mode it combines optional game context with the Windows notes. The total budget is 4,000 UTF-8 bytes; excessive combined context is rejected before a model call instead of silently truncated. Turning off game-context attachment excludes that part from the model request; it does not erase already copied clipboard data.

Names are read from the player's manual target changes. Players, unknown identities and restricted/unreadable values are skipped. Retargeting a name moves it to the front, and the list holds at most ten distinct names. Main-zone/world transitions clear it; moving between rooms in one zone preserves it. Selecting a target never calls a model. There is no GUID/combat-log/kill tracking, automatic targeting or saved target history. See [recent-target context](docs/RECENT-TARGETS.md).

Context supplies material for jokes; the original draft determines requirements and intent. A priest is not automatically a healer, a knowledgeable party member does not make the player experienced, and recently selected targets do not establish hostility, combat, kills or proficiency. A neutral recruitment message must not acquire an invented battle plan. Restricted fields are omitted without bypassing protections.

## Normal and Expressive modes

Both modes follow the [topic boundaries](docs/TOPIC-BOUNDARIES.md): avoid real-world illegal immigration, race/ethnicity, religion, sexual orientation, abortion, MAGA and other supporter-style slogans. “Deport” and “build a wall” are allowed only as game metaphors. China, Russia and Mexico may feature in country/government, trade and infrastructure jokes, without targeting people, ethnic groups or party members' identities. Game classes, fictional races and abilities can still be described normally. A local check rejects explicit prohibited markers before clipboard replacement. If the original meaning depends on an excluded topic, the request fails and the original text is preserved for revision; it is not silently changed to a different meaning.

| Player selection | Rules |
|---|---|
| Normal (default) | Concise translation and RP tone. Allows “folks,” “tremendous,” capitalization and mild confidence, without political jokes or self-deprecation. Maximum 140 UTF-8 bytes. |
| Expressive (checked) | Develops a relevant comic premise through exaggerated denial, shameless spin, grandiosity and a punchy closer. Several short sentences are allowed within 255 UTF-8 bytes. Urgent coordination stays short. |

The mode is selected manually in Windows, never automatically from LFM, combat or other content. Both modes preserve counts, class requirements, locations, times, routes, negation, experience and uncertainty. They must not invent entry requirements, fees, leadership duties, skill promises or claims that the player is incompetent. “TREMENDOUS group” is fine; “I know every boss and will carry you” requires that claim in the original draft. The joke menu includes Biden / Harris / Democratic Party blame-shifting, Epstein mystery and island references, Trump coin price movements, towers and city infrastructure, walls, Fake News, golf and bureaucracy. Develop at most one connected comic premise; it may span several sentences without forcing unrelated jokes or becoming a political speech.

In v0.7.2, Expressive aims for a miniature comic performance rather than a translation with catchphrases attached. An existing ridiculous excuse, intentional concession or fictional friendship can be expanded in character: denial, absurd justification, exaggerated compliments and deal-making bravado. A named political meme is optional, and self-deprecation is not required. This does not permit inventing a deliberate throw when the source only reports a loss, or promising dungeon expertise. Normal remains concise.

For example, the synthetic draft “我们没有输阿拉希，我故意输的。大酋长是我朋友” produced: **“We didn't lose Arathi. I LET them win! The Warchief is a friend of mine. Tremendous friend. You see a defeat; I see diplomacy. Very sophisticated, folks!”** This test draft was not included verbatim in the prompt. All 15 v0.7.2 synthetic live samples passed local format and expected mode/task/basic language checks; humor and facts still require review. See [comic voice rules and evaluation](docs/PARODY-VOICE.md).

Examples from the initial live manual-mode evaluation are below. The source descriptions are translated into English here; the original evaluation used Chinese drafts. For examples with the later joke menu, see the style document linked above.

| Original meaning / selection | Model response |
|---|---|
| Need two more for Maraudon: one tank, one healer / Normal | Maraudon! Need two more: one tank, one healer, folks. |
| Same draft / Expressive | Maraudon! Need 2 more: 1 TANK, 1 HEALER. Let's get this group together, folks! |
| This auction-house potion is far too expensive / Expressive | That AH potion is WAY too expensive, folks. What is this, Trump coin at launch? |
| I've never run Maraudon; looking for a group willing to take a newcomer / Expressive | Never run Maraudon before, folks. Looking for a group willing to take a newcomer! |

Both modes return one physical line of text and never split it into multiple messages. Visual wrapping depends on chat-box width and font, so a two-line display limit cannot be guaranteed. The byte budgets still need verification in the released client.

Local validation rejects a mismatched mode, invalid task, excessive length, line breaks, empty results, commands and game escape markup. For literal rewrites it also rejects changes to explicit Arabic numerals. Reply requests can quote a number the intended answer rejects, so that exact-number check does not apply to replies; required facts and numbers rely on the prompt and player review. Invalid output is rejected rather than truncated. Full meaning, Chinese number words and translation accuracy still require player review.

## Install and use the minimal game window

For an upgrade from v0.7.0/v0.7.1 to v0.7.2, restart only the Windows companion to load the new prompt; the existing v0.7 game addons remain compatible. For older versions, update the addon and companion together, then restart both yourself. **v0.7 uses WOWRP/4 requests, whose mode is chosen in Windows. Older companions cannot process them.** The new companion still accepts v2/v3 legacy requests with their explicitly carried mode; v1 is rejected. For the shared Windows mode, use the updated addon.

Copy the entire `addon/ForeverRP` folder into the Forever client's `Interface/AddOns/` directory. Both `ForeverRP.toc` and `ForeverRP_Forever.toc` declare Interface `16001` and the same sources. Alternatively, use the file-only installer from the extracted source directory:

```powershell
python tools/install_addon.py --client "C:\Program Files (x86)\World of Warcraft\_forever_"
python tools/install_addon.py --client "C:\Program Files (x86)\World of Warcraft\_forever_" --install
```

The first command only inspects the product/build. The second verifies source hashes, backs up replaced files under `dist/install-backups/`, preserves unrelated files and installs the addon. Writing into Program Files may need an elevated terminal. It never launches, reloads or controls the game. Fully exit and restart the game yourself after installation so new files are discovered.

Create a normal WoW macro containing just:

```text
/rp
```

Place it on an action bar yourself. Clicking it opens/focuses the panel, even if it was already open. `/rp close` hides the panel; `/rp status` shows version/build/interface information.

1. In Windows, choose Normal or Expressive and configure the model/background. The helper can then remain minimized.
2. Click your `/rp` macro, type a draft in the **Original (原文)** box, and click **Rewrite (改写)**.
3. A temporary copy box opens with the request selected. Press **Ctrl+C**. The normal Ctrl+C key-up moves focus to the preview; if it does not, click the preview yourself.
4. Wait for the Windows completion bell, then press **Ctrl+V** in **Preview (预览)**. The returned text is editable. If you still paste a WOWRP request, processing has not completed or failed: check Windows status and paste again after completion.
5. Review/edit the preview. Outside combat, click **Put in Chat Box — Do Not Send (放入聊天框（不发送）)**. It preserves the currently selected supported native channel instead of providing channel settings in the addon. Review the native channel/text and press **Enter yourself**, or **Escape to cancel** during testing. Whispers/custom/unreadable channels use manual native paste.

There is no automatic in-game preview refresh, automatic paste, keyboard simulation or chat send. Changing the source or zone clears the local prepared request and preview. Changing Windows mode/background invalidates pending companion results, but cannot clear a preview already pasted into the game. Copy a new request and review it; the addon cannot authenticate external clipboard text against a draft.

Handoff refuses combat/unknown state, unavailable group/guild channels, existing native drafts, focus overrides, changed channels and truncation. If handoff is unavailable, manually select a native channel and paste there. Enter in addon edit boxes never sends chat. Long text fields scroll with the wheel, thumb and cursor.

The v4 transport contains no game-side mode setting:

```text
WOWRP/4
Real DonaldTrump
{"source":"This potion is far too expensive","context":"Location: Stormwind auction house"}
```

The copied context is optional scene data. Windows chooses the mode at the time of the copy and excludes all context from Normal model calls. Each submitted worker receives a fixed settings snapshot.

## Failure handling and verification

The companion checks the Windows clipboard sequence number every 100 ms and processes only new copies with the request marker. It uses no keyboard hook. Copying anything else invalidates an old result. Before replacing the clipboard, it compares both the sequence number and exact original request while holding the clipboard lock. Pausing, changing configuration, and switching the shared Windows mode also invalidate pending results. Resuming does not replay old clipboard contents.

Timeouts, refusals, truncated responses and output-validation failures leave the clipboard unchanged, preserving the original request. Recent results stay in memory; if a Windows clipboard write fails, the recent-result box allows manual copying. After the window closes, an already issued HTTP request may still wait for its timeout, but cannot write back.

Run `python -m unittest discover -s tests -v` to check the protocol, fake HTTP transport, mode/task propagation, concurrent-result invalidation, pausing, final compare-and-replace behavior, chat handoff and installation rollback. Local HTTP tests require connections to `127.0.0.1`. The full 110-test suite includes 39 Lua simulations, which need the optional developer-only Lupa runtime; see [verification instructions](docs/RELEASE-VERIFICATION.md).

Copy, model-call and paste behavior has been tested on the Windows desktop. See the [evaluation report](docs/SOL-MANUAL-EVALUATION.md) for manual-mode testing. Companion tests do not establish game-client compatibility: Forever loading, IME behavior, combat-time behavior, channel insertion and byte limits still need manual testing in the player's client. See the [acceptance checklist](docs/ACCEPTANCE.md).

## Policy boundaries

The tool does not read or modify game memory, inject code, intercept network traffic, simulate gameplay inputs or send chat automatically. The addon provides a draft and can fill the native chat edit box after an explicit player click. Using the system clipboard does not constitute special permission from Blizzard; this tool has no written Blizzard approval.

- [Blizzard UI Add-On Development Policy](https://us.forums.blizzard.com/en/wow/t/ui-add-on-development-policy/24534)
- [Blizzard EULA](https://www.blizzard.com/en-us/legal/simple/bfbbb648-bcc6-4b78-a5c7-e2fe20c135df/blizzard-end-user-license-agreement)
- [Forever edit-box API source mirror](https://raw.githubusercontent.com/Gethe/wow-ui-source/forever/Interface/AddOns/Blizzard_APIDocumentationGenerated/SimpleEditBoxAPIDocumentation.lua)
- [Forever chat-box API source mirror](https://raw.githubusercontent.com/Gethe/wow-ui-source/forever/Interface/AddOns/Blizzard_ChatFrameBase/Shared/ChatFrameUtil.lua)
