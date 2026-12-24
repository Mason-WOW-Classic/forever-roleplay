# v0.7.2: develop the comic premise

> Current v0.9.1 removes the project topic blacklist and blank-on-topic prompt rules; the player reviews drafts before sending. Earlier boundary checks/results below are historical. Failed current worker requests now restore the unrewritten source only when the clipboard still matches. See [current content review and recovery](CONTENT-REVIEW.md).

> Current v0.8.0 retains comic escalation, explicitly opens real-world political mapping and moves the default-on Expressive checkbox into the game. See [current behavior and final-prompt results](IN-GAME-MODE.md). Rules/results and the Windows-only update note below describe v0.7.2.

Expressive now aims for a miniature Trump parody performance, instead of a literal translation decorated with “folks” and “TREMENDOUS.” The old “one short punchline” instruction and blanket credit-taking prohibition suppressed comic development. The new prompt permits several short sentences developing one connected premise: denial, shameless spin, absurd self-justification, exaggerated compliments and a swaggering closer. Three to six short sentences are an option, not a quota. All output remains one physical line within 255 UTF-8 bytes; Normal stays concise within 140 bytes.

A named meme is optional. An already comic excuse or boast can carry the whole bit. A supplied intentional concession can become a magnanimous gift or brilliant deal; a supplied fictional friendship can acquire exaggerated praise. Generic deal-making bravado is permitted when it fits. There is no requirement to undermine the player's competence, confess wrongdoing or append an explanatory disclaimer.

Operational facts remain constraints. Do not invent a friendship, completed transaction, payment, intentional sabotage, achievement or game event. A source that explicitly claims an intentional loss may keep and dramatize that claim; a plain report of losing must not acquire a claim of deliberately throwing. Do not change an actual loss into an actual win, a rejected purchase into a purchase, or an uncertain plan into a promise. Recruitment counts, time, route, negation and stated experience take priority over decoration. Generic “Nobody makes better deals than me!” differs from an actionable “I know every boss and will carry you.” Urgent coordination stays immediately usable and short, including in Expressive.

The [topic boundaries](TOPIC-BOUNDARIES.md) and [rewrite/reply intent rules](REPLY-DRAFTING.md) remain in force. This is a prompt update, with no game behavior, input automation, clipboard protocol or setting changes. Existing v0.7.0/v0.7.1 game addons remain compatible. Close the running Windows helper and start one new copy to load the prompt; manually check Expressive again because that setting resets at startup.

## Synthetic live evaluation

Fifteen synthetic API requests used `gpt-6.1-sol / ultrafast / low`: ten English Expressive, three English Normal controls and two Chinese Expressive. All returned the requested tier, passed local output validation and matched expected task, mode and basic language checks. This includes literal rewrites, drafted replies, recruitment, a novice declaration, a direct question and urgent battleground coordination. No automatic retries or fallbacks were used.

The following are actual outputs. The Arathi, retreat and potion inputs were not included verbatim in the prompt. The prompt does contain related examples about an intentional duel concession, a city-inspection excuse and poor-stat luxury equipment, so these are qualitative regression cases, not a generalization benchmark.

| Synthetic source | Actual English Expressive output |
|---|---|
| 我们没有输阿拉希，我故意输的。大酋长是我朋友 | We didn't lose Arathi. I LET them win! The Warchief is a friend of mine. Tremendous friend. You see a defeat; I see diplomacy. Very sophisticated, folks! |
| 有人说我刚才逃跑了，帮我回：我是在进行战略撤退 | Running away? WRONG. I was conducting a strategic retreat. Tremendous difference, folks. Running is what they call it when there's no branding. Mine has a strategy! |
| 这瓶药太贵了，我买不起 | That potion is WAY too expensive. I can't afford it, folks! For that price, the bottle should come with a penthouse in Trump Tower. It's a potion, not prime real estate! |
| 别人问我为什么又空手回来，帮我回：这次没掉装备，但下次再试 | No gear dropped this time, folks. The loot is playing hard to get. Very tough negotiator! Empty hands, NOT an empty agenda. We'll try again next time! |
| 现在立刻回防铁匠铺，别追人，守住旗子，奶妈留后面 | Defend Blacksmith NOW, folks! Do NOT chase. Hold the flag! Healers, stay back! |

Chinese Arathi output: “我们没输阿拉希，是我故意让的！这叫人情，不叫失败。大酋长是我朋友，了不起的朋友。他拿胜利，我送面子。多么漂亮的交易，懂不懂！” This occupied 186 UTF-8 bytes. The same draft in Normal produced a concise 95-byte translation with light persona phrasing, rather than the diplomacy bit.

Manual review found more developed comic reasoning in the casual cases, retained lack of affordability/experience, preserved LFM constraints and a short urgent command. Not every output needs a political reference or a strong joke. These small samples do not guarantee humor, intent recognition or semantic fidelity; the player still reviews before sending. No game was operated and no private chat was submitted.

Combined median API duration was **1.278 seconds**, maximum **1.853 seconds**. These timings include network and complete response but exclude copy/paste; the small cached sample is not a latency guarantee. Prompt SHA-256: `4e9e216578123e2d1ee7d5217a4c734e58a48fcebde468bd7e0fa238bda4b20e`.

Raw records: [English Expressive](openai-live-v072-parody-english.json), [Normal controls](openai-live-v072-parody-normal.json), [Chinese Expressive](openai-live-v072-parody-chinese.json). Each records the current prompt hash and complete inputs/outputs, tier, usage and timing. Older prompt evaluations remain historical. The offline suite still passes all 110 tests, including 39 Lua simulations; these verify software behavior rather than humor quality or live-client acceptance.
