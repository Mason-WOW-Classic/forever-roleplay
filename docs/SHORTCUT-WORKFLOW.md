# v0.9.0: Ctrl+C submission, no Rewrite button or popup

> Current v0.9.1 removes the project topic blacklist and blank-on-topic prompt rules; the player reviews drafts before sending. Earlier boundary checks/results below are historical. Failed current worker requests now restore the unrewritten source only when the clipboard still matches. See [current content review and recovery](CONTENT-REVIEW.md).

In the game panel, type in Original and press **Ctrl+C**. The addon prepares the full marked request in that same edit box for the player's native copy, then restores the original and focuses Preview after C is released. There is no Rewrite button, temporary popup or separate request field. Wait for the custom completion ding and press **Ctrl+V** in Preview. The player reviews and sends manually. The game Expressive checkbox remains default-on and controls the explicit mode.

This does not add automatic game preview population: the player accepted retaining Ctrl+V. The Windows recent-result field updates automatically; an addon-side clipboard read or external simulated paste was not introduced. Ctrl+C in Preview remains an ordinary copy, rather than submitting another request.

## Native-copy timing and limits

The Original key-down handler recognizes Ctrl+C, captures optional scene context, serializes the existing WOWRP/3 packet and selects it in place. Programmatic staging/restoration is guarded so it does not become the next draft or erase pending state. On C key-up, a 0.1-second UI timer lets native copy finish before restoring the exact original and moving focus. Releasing Ctrl before C still completes an existing stage. Other shortcuts are not intercepted. The serialized packet may briefly appear in the same Original field while the keys are held; no new window opens.

Escape, Enter, hiding the panel, edits, mode changes and main-zone changes cancel staged restoration/focus callbacks and invalidate handoff as appropriate. A typed replacement is retained. A modified transport envelope is not reused as a draft. Handoff still requires copy acknowledgment, unchanged source/mode, valid single-line text, the 140/255-byte budget and the existing channel/combat safeguards. Copy acknowledgment is not proof of the OS clipboard contents.

**The actual ordering of native Ctrl+C relative to Lua OnKeyDown has not been verified in Forever.** The mock tests inspect the staged value; they do not reproduce the C++ edit-box implementation or prove that the player's first Ctrl+C copies it. Try the offline-simulation smoke test first. If there is no response, stop and report that rather than treating the shortcut as accepted. No game was launched or operated to test it. This release does not claim completed in-game acceptance.

The existing [SimulationCraft copy UI](https://github.com/simulationcraft/simc-addon/blob/master/core.lua) uses key events and a short delay before closing after native copy; that supports the delayed-cleanup pattern, not proof of this staging order. The [public edit-box definitions](https://raw.githubusercontent.com/Gethe/wow-ui-source/forever/Interface/AddOns/Blizzard_APIDocumentationGenerated/SimpleEditBoxAPIDocumentation.lua) expose text selection and focus methods. The [OS API definitions](https://raw.githubusercontent.com/Gethe/wow-ui-source/forever/Interface/AddOns/Blizzard_APIDocumentationGenerated/OsDocumentation.lua) mark CopyToClipboard as restricted; this addon does not call it or bypass its restrictions. No clipboard-read endpoint was found in those reviewed definitions.

## Completion sound

The helper now plays `companion/assets/complete.wav` for a successful current clipboard replacement. This is an original, nonmusical crystal-ding effect generated with Sound, not a copied Windows alert. It is 1.0 second, stereo PCM16 at 48 kHz. PCM decoding and levels were checked (peak about 0.363, RMS about 0.058); subjective timbre/loudness still needs the user's confirmation. No system volume/mute settings were changed and no actual game/system audio playback was driven for testing.

Playback uses asynchronous Windows WAV playback with no system-alias fallback, so it does not block the UI or substitute the generic bell. Errors may retain the existing error bell. Missing/unplayable completion audio leaves a successful text result intact and shows a sound-unavailable note. The public WAV is included in the source manifest and full-source bundle. The private generation continuation is retained locally outside publication.

## Verification

- **123 offline tests passed, including 46 Lua simulations.** The expanded UI tests cover no Rewrite/popup, default mode, staged source restoration, release-order variation, canceled delayed callbacks, source/mode/zone/hide guards, other shortcuts, normal context omission, editable preview and manual handoff. These are mocks, not native-copy acceptance.
- Sound tests use a fake winsound API, checking asynchronous file playback, no alias fallback, and successful text delivery despite sound failure. The source/package verifier checks the exact WAV bytes along with source files.
- The model prompt is unchanged from v0.8.0. No paid model calls were needed for this UI/audio update; the prior [prompt/mode smoke record](openai-live-v080-game-mode-smoke.json) remains separate evidence for the unchanged prompt, not the new native-copy behavior.

Update both halves, close the old Windows helper, start one new copy and manually reload/restart the addon. Follow the [manual smoke test](MANUAL-SMOKE-TEST.md), beginning with offline simulation and canceling native chat with Escape. No public chat is needed.
