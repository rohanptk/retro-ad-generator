# Language review: 001 adventure

This is an AI review, not a native speaker's. It uses language knowledge plus the web sources at the end.
"Confidence" means how sure the reviewer is that the line is correct and sounds natural.
Nothing here has been heard aloud yet.

## Verdict

The wording is sound: there are no spelling mistakes or insults, and the regional scripts are right. Four changes are worth making:

| Line | Change | Why |
|---|---|---|
| l5 | End at frame **208** instead of 240 | Its voice slot runs 32 frames over the Korean shout (l5k). The checker fails the file until this is fixed. "Run!" fits easily in the remaining 28 frames. |
| l9 | Text `※非公式のパロディ動画です`, subtitle `Unofficial parody video` | The present notice is too long to read in its 2.3 s. The new one is half the length and contains the actual word for "unofficial" (非公式). ※ is the usual Japanese mark for a footnote. |
| l8 | Subtitle `Turn your life into one big adventure.` Show "Claude limit reached? Time to Indiana Jones your life." separately, as the English headline on the end card | The present subtitle is your slogan, not a translation. The Japanese mentions neither Claude nor Indiana Jones. |
| l7 | Subtitle `Let's get outside!` (small, optional) | The Japanese is an invitation, not an order. |

## Line by line

Speed is in beats per second (Japanese "morae", Chinese and Korean syllables), assuming the voice fills the
whole slot. One study heard Japanese as natural between about 5.3 and 10.2 a second [1], and another
measured native speakers at about 7-8 [2]. Slower than that is fine for a drawn-out shout.

| Line | Reading | Literal meaning | Subtitle honest? | Beats / time = speed | Confidence |
|---|---|---|---|---|---|
| l1 クロード、上限到達！ | Kurōdo, jōgen tōtatsu! | "Claude: upper limit reached!" | Yes | 12 / 1.6 s = 7.5 | High on grammar, medium on idiom |
| l2 もう働けない！ | Mō hatarakenai! | "(I/it) can't work any more!" | Yes | 8 / 1.2 s = 6.7 | High |
| l2k 어떡해! | Eotteokae! | "What do I do?!" | Yes | Not voiced; on screen 0.6 s | High |
| l3 さあ、冒険だ！ | Sā, bōken da! | "Come on, it's adventure!" | Yes | 7 / 1.6 s = 4.4 | High |
| l4 出發！ | Chūfā! | "Set off!" | Yes | 2 / 1.6 s = 1.3 | High |
| l5 逃げろ！ | Nigero! | "Run away!" (order) | Yes | 3 / 0.93 s after the fix = 3.2 | High |
| l5k 빨리빨리! | Ppalli-ppalli! | "Quick, quick!" | Yes | 4 / 1.07 s = 3.7 | High |
| l6 冒険度 100万％！ | Bōken-do hyaku-man pāsento! | "Adventure level: one million percent!" | Yes, 100万 is 1,000,000 | 14 / 1.6 s = **8.75, tight** | High on meaning, medium on delivery |
| l7 外に出よう！ | Soto ni deyō! | "Let's go outside!" | Nearly, see above | 6 / 1.6 s = 3.8 | High |
| l8 人生を、大冒険に。 | Jinsei o, dai-bōken ni. | "(Make) life into a great adventure." | **No**, see above | 12 / 2.8 s = 4.3 | High on grammar, medium-high as a slogan |
| l9 (present) 自主制作のパロディです。公式広告ではありません。 | Jishu seisaku no parodi desu. Kōshiki kōkoku de wa arimasen. | "This is an independently made parody. It is not an official ad." | Yes | Not voiced; 22 characters in 2.3 s = 9.4 a second | High on grammar, but too long |
| l9 (proposed) ※非公式のパロディ動画です | Hikōshiki no parodi dōga desu | "Note: this is an unofficial parody video" | Yes | 12 characters in 2.3 s = 5.1 a second | High |

### How each line sounds

- **l1:** clipped, like a warning light or news headline, which suits the red pop-up. Claude's Japanese help page
  words its message as 5時間制限に達しました, "5-hour limit reached" [3]. Articles use both 制限に達し and 上限に達し
  [4][5], and a developer post has 上限に到達します [6]. The exact four-character form 上限到達 was **not** found used
  about Claude in the pages checked. It is ordinary headline shortening of that last phrase, and punchier to shout. Keep it.
  Japanese writers mostly print "Claude" in Latin letters and give クロード as the pronunciation [7]. Katakana suits
  the retro look and makes the voice say it properly. It is also the usual spelling of the French name Claude, so the
  English subtitle and laptop matter.
- **l2:** a plain, slightly childish wail. Japanese leaves out who "can't work", so it fits both laptop and owner. Funny, not odd.
- **l2k:** the natural Korean cry of panic, and the correct spelling (어떻게 and 어떻해 would both be wrong here) [8]. Casual, often
  said to oneself [9]. At 18 frames, both it and its subtitle are hard to read. Treat it as decoration, or start it at frame 54.
- **l3:** exactly how a children's toy ad or cartoon announces the fun. The best line of the set.
- **l4:** natural in Taiwan as a team cry, and written in Traditional characters. Stretch the second syllable (chū-FĀAA).
- **l5:** a rough command, normal in action scenes. It would be rude in real life, but not here.
- **l5k:** natural urging, and a phrase Koreans joke about as a national habit. Friendly, not offensive. Written as one word.
- **l6:** 冒険度 is a made-up score built the normal way (word + 度, "degree"), and absurd percentages suit the genre.
- **l7:** friendly and clean, a little like a public-health poster, which helps the joke.
- **l8:** leaving off the verb is standard Japanese slogan style. The calm full stop gives a sincere ending after the shouting.
  Use a warm, lower announcer voice. No existing ad with this exact slogan turned up in one search; that is not a clearance check.
- **l9:** "自主制作" means "independently produced". It is a real term for home-made commercials [10], but it does not itself
  say "unofficial". 非公式 does, and Japanese press uses it for exactly this kind of video [11]. No fixed legal
  wording for parody notices was found. Netflix's guide allows about 4 Japanese characters a second [12], so the
  present text needs about 5.5 s and the new one about 3 s. Start it by frame 330 if the layout allows.
  A notice reduces confusion; it is not legal protection.

## Saying "100万％"

- Say **hyaku-man pāsento** (ひゃくまんパーセント). Not "ichi-man", not digit by digit, and not "ippyaku-man".
  A Japanese song written "1000000%" has exactly this reading as its title [13].
- Keep `100万％` on screen, but send the voice tool the spelled-out text: `冒険度、ひゃくまんパーセント！`
- For VOICEVOX, reading and pitch can be forced with its kana notation (`is_kana=true`) [14]. Starting point:
  `ボオケ'ンド/ヒャクマンパアセ'ント`. The `'` marks where the pitch drops. **Those pitch marks are from
  knowledge and untested.** Listen before using them.
- This is the tightest voiced line. If it sounds rushed, let shot s6 run about 8 frames longer, taken from s7, which has room to spare.
- Similar risk: make sure 上限 is read "jōgen" and 人生 "jinsei". Checking the voice with Whisper catches wrong words, not wrong pitch.

## Script and fonts

- Use a separate font for each language. 出發 needs a Traditional Chinese (Taiwan) font.
- Japanese 冒険 and Chinese 冒險 are different spellings. Do not copy one into the other.
- Yu Gothic Bold (Japanese), Malgun Gothic Bold (Korean) and Microsoft JhengHei Bold (Taiwan) contain every character
  needed, including the proposed l9. Yu Gothic has no Korean, so using it there would show empty boxes.
  Recheck whichever display fonts are finally chosen.

## Worth showing a native speaker

1. **Japanese, l1:** does 上限到達 sound natural for a chatbot limit, and is it clear that クロード is the AI?
2. **Japanese, l6 audio:** speed and pitch of the number.
3. **Japanese, l8:** does it land as a closing slogan?
4. **Mandarin l4 and Korean l5k audio:** quick listen for accent only; the text is low risk.

## Sources

1. [Hosei University paper on speech rate](https://hosei.ecats-library.jp/da/repository/00026059/grad_89_p35.pdf) (search summary only)
2. [Researchmap slides on learner and native speech rate](https://researchmap.jp/kinsyu/presentations/39934180/attachment_file.pdf) (search summary only)
3. [Claude help centre, Japanese error messages](https://support.claude.com/ja/articles/12466728)
4. [SHIFT AI article on Claude limits](https://shift-ai.co.jp/blog/61766/)
5. [AI Agent Navi, message limit reached](https://aiagent-navi.com/generation-ai/claude-message-limit-reached/)
6. [Zenn developer post on Claude Code limits](https://zenn.dev/long910/articles/2026-02-21-claude-code-usage-limit)
7. [Lifehacker Japan on Claude limits](https://www.lifehacker.jp/article/2603switched-to-claude-pro-hit-quota-immediately/)
8. [National Institute of Korean Language column](https://www.korean.go.kr/nkview/nknews/200505/82_3.html) (search summary only)
9. [All About Japan on 어떡해](https://news.allabout.co.jp/articles/o/79122/)
10. [ASCII.jp on a home-made iPod commercial](https://ascii.jp/elem/000/000/413/413628/) (search summary only)
11. [AUTOMATON on an unofficial parody video](https://automaton-media.com/articles/newsjp/20190801-98709/)
12. [Netflix Japanese subtitle guide](https://backlothelp.netflix.com/hc/en-us/articles/215767517) (search summary only)
13. [UtaTen song page](https://utaten.com/lyric/kt26121610/)
14. [VOICEVOX engine README](https://github.com/VOICEVOX/voicevox_engine)

No casual social-media posts about hitting Claude's limit could be found by search, so everyday slang for it is unchecked.
