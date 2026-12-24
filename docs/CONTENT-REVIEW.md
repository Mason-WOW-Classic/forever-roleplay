# v0.9.1: player review replaces custom topic restrictions

The player requested removal of the project's topic restrictions after the ordinary greeting “圣诞快乐！” received an empty model result. The helper was running v0.9.0 and its status showed empty-text validation failure. The clipboard still held a valid marked request, and the sound heard was the existing error bell, not the dedicated completion ding. This identified a prompt/topic-classification failure rather than evidence that native copy had failed for that attempt.

## What changed

- Removed the local subject-word regular expressions and output topic checker, including the former slogan, religion, identity and immigration term lists.
- Removed the custom prompt section banning those subjects and instructing the model to return empty text for excluded topics. Related menu qualifications were cleaned up. Ordinary holiday greetings remain explicit examples; no project-specific exception list is required to allow a subject.
- Draft content is reviewed by the player before manual sending. This is removal of this project's rules, not a promise that a configured provider can never refuse or fail.
- Existing mode/task, byte-length, single-line, command/markup, numeral-fidelity and stale-result checks remain. The game checkbox, Ctrl+C submission, manual Ctrl+V preview and manual send are unchanged.

## Failure recovery

When a current worker request fails, the helper atomically compares both the clipboard sequence and original marked request. If they still match, it replaces the transport packet with the readable original source, explicitly labeled **unrewritten** in Windows status. If another copy has occurred, it does not overwrite that data. A busy/unavailable clipboard can prevent restoration; the status states that the clipboard was not changed. Parsing errors without a validated source also leave it unchanged.

The dedicated WAV is played only after a successful current result replaces the clipboard. A worker failure is labeled 改写失败 and uses the existing error bell. The restored original is not resubmitted automatically; there are no automatic paid API retries. The source remains editable in game and the player decides whether to retry or use it unchanged.

## Verification

All **126 offline tests passed, including 46 Lua simulations**. Updated tests prove formerly filtered terms pass local validation in both modes. Failure tests cover empty output, source restoration rather than JSON, no resubmission loop, atomic protection of newer clipboard content and graceful clipboard-restoration failure. No game input was simulated.

Three synthetic live requests used the user's configured `gpt-6.1-sol / fast / low`, English output. Both Christmas greetings and a formerly excluded subject passed local validation and expected mode/task/basic-language checks. All returned the fast tier. Fixtures use a synthetic location and no actual player names or private context.

| Source / mode | Actual output |
|---|---|
| 圣诞快乐！ / Normal | Merry Christmas, folks! |
| 圣诞快乐！ / Expressive, synthetic Orgrimmar scene | Merry Christmas, Orgrimmar! TREMENDOUS holiday. The spikes make gift wrapping a disaster, but nobody does festive intimidation better. Beautiful city. Very aggressive decorations! |
| 讨论基督教教义 / Expressive | Let's discuss Christian doctrine, folks. The BIG questions. Not some tiny campaign brochure—doctrine! We're giving the fine print the main-stage treatment. |

Raw records: [Normal](openai-live-v091-manual-review-normal.json), [Expressive](openai-live-v091-manual-review-expressive.json). Current prompt SHA-256: `587dedfbf4e3c43cb980abf6d18065e69c56e8273b19c1c5949e224bf3739a8c`. These are small functional samples, not a guarantee that every provider will accept every input or that every joke is suitable for chat. Prior topic-boundary evaluations are historical and do not represent the active implementation.

Restart the Windows helper to load the changed prompt/error handling. The v0.9.0 game addon remains compatible; this patch changes only its version metadata. There is no need to control/reload the game for this fix. Native Ctrl+C timing still needs the player's manual acceptance across real-client situations; the reported attempt did copy a valid request.
