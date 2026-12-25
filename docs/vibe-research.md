# Vibe research notes (2026-12-24)

Five web research agents, one per place. **No one watched real ads**, and all found little on visuals. [S] = had a source, [G] = guess.
Check 2-3 real ads per place by eye before locking a look (ask the user for favourite links).

| Vibe | Look | Lettering | Pace and end card | Voice and music | Best sound-off signals |
|---|---|---|---|---|---|
| japan-showa | Mood before facts [S]. Soft warm gradients, one centred subject, empty space. Cream F3E9CF, vermilion D9412B, mustard E5A823, blue 1F3A7A, teal 2E8C87 [G] | Heavy gothic (Gona era) [S], Mincho for mood lines, vertical at right, no bouncing [G] | 3-6 held shots; pack, big name, maker mark, 2-3 s [G] | Calm narrator; city-pop or light orchestra, 90-120 BPM [G]; sound logo at the end [S]. Deadpan nonsense humour [S] | Vertical copy over a held shot; still end card |
| korea-cm-song | Bright outdoor youth scenes, bikes, guitar, products flying into the sky [S]. Sky 6EB5E8, lemon FFD93D, tomato D93A2B, green 3E9B5F [G] | Fat rounded gothic, name 60-80% of width, one outline, hard shadow; pops on as it is sung [G] | 5-7 shots of 1.5-3 s; end card 2 s [G] | Sung CM song [S], folk-pop, 110-130 BPM [G]; echo on the brand name [S] | Huge outlined name on a pack shot; wholesome friends outdoors |
| taiwan-hype | The sample ad is a variety-show pastiche; real ads were probably plainer, with a person, a story and a box [G] | Signboard brush script, one outline [G] | Problem, product, relief, pack; joke licence strip such as 衛署笑字第0000號 [G] | Short sung jingle, repeated name [S]; warm seller. Skits and clumsy honest speaker [S] | Licence strip under a pack; person holding the box in a Taiwanese street |
| china-state-tv | Flat blue screen, typing sound, certificates flying in; factory gate, product, director demonstrating [S]. Blue 1F4FBF to 0A1F66, red C8102E, yellow FFD83D [G]. Starry sky and gold letters had no source | Heavy Song or brush for the name, plain Hei for claims, line by line [G] | Claim said three times; ends on factory address, phone and contact person [S] | Formal announcer [S]; typing clatter [S], or a disco-style sung jingle [S] | Certificates over flat blue; factory gate, product, director |
| india-doordarshan | Mostly filmed scenes, **not** painted-sign style [S]: singing people, a mascot hopping onto the pack [S]. Cream F2E6C9, marigold E8A317, red B8312F, teal 2E7D7A [G]. Painted 3D lettering as an accent only [G] | Heavy rounded Devanagari, plain drop shadow; Latin brand name is fine [G] | Problem, product, happy result; huge front-facing pack held 2 s [G] | Short repetitive sung tune [S]; harmonium, dholak, claps [G]; warm announcer, polite "aap" [G] | Mascot and huge pack; warm home scene |

A 4:3 picture inside the tall frame was suggested for all five [G].

**Avoid:** real brands, jingles, mascots, broadcaster logos and political images; neon vaporwave; heavy glitching; signs that belong to another place.

**Hindi voice, to test:** Chatterbox Multilingual (MIT, about 0.5B, has an intensity setting, adds a hidden watermark), then Indic Parler-TTS (Apache-2.0 on its page,
needs a free Hugging Face sign-up). Fit on 8 GB and Windows install are untested.

**India, checked against real footage (2026-12-24):** mostly filmed, front-facing packs, flat or sunburst backgrounds and thick red Hindi lettering are confirmed.
The guess of one "warm announcer" is wrong: many ads mix characters, song and announcer. Details in `vibes/india-doordarshan/guide.md`.

## Sources
- Japan: journals.univie.ac.at/index.php/aaj/article/download/076_032-037_ART_PRIELER2008/2818, news.mynavi.jp/article/font-history-31/, ginzamag.com/culture/ad-80s/
- Korea: news.bizwatch.co.kr/article/consumer/2026/01/15/0031, namu.wiki (search summary)
- Taiwan: cna.com.tw/culture/article/20200606w001
- Mainland: cctv.com/program/jiyi/20050116/100524.shtml, theworldofchinese.com/2018/01/commercial-breakdown/, blog.sina.com.cn/s/blog_4a9a79b10100072r.html
- India: youtu.be/v3vHMf21INU (watched as frames and transcript), indiantelevision.com/mam/throwback-thursday-how-nirma-became-sab-ki-pasand-210708/, theprint.in (Bajaj, Onida), huggingface.co/ResembleAI/chatterbox
