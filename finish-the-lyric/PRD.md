# Finish the Lyric: Product Requirements

**Status:** MVP built (one song). Daily three-song mode and the song editor come next.
**Audience:** you and a few friends. Private use, not a public product.
**Platform:** a standalone web page, best in desktop or Android Chrome. It needs HTTPS or localhost for the mic. It can't run in the Claude artifact viewer, because that viewer blocks microphones.

---

## 1. The idea

A song plays with karaoke lyrics. The music stops mid-song and you sing the next lines. You're scored on whether you got the words right, sang the right melody and kept time with the song. There's one fresh set of songs each day, the same for everyone, and a spoiler-free result to share in the group chat.

## 2. Goals and non-goals

| Goals | Non-goals |
|---|---|
| A 60-second round that's fun with friends | Public hosting of copyrighted audio |
| Fair scoring that forgives "gonna" for "going to" and any key or octave | Studio-accurate pitch grading |
| Feels like Spotify: dark UI, bold type, smooth motion | Accounts, servers, leaderboards (v1) |
| Works with audio files you already own | Streaming from Spotify, Apple Music or iTunes previews (you can't choose which 30 s you get) |

## 3. Audio source decision

Use audio files you already own, loaded from your device. They are stored only in that browser's IndexedDB. Don't commit or post the MP3s publicly; `audio/*.mp3` is git-ignored.

Optional extras per song, each made once offline:
- **Instrumental** (`*.bed.mp3`): keeps the beat going while you sing. Without one, the app low-passes the original, keeping the kick and bass but making the words unintelligible.
- **Vocal pitch reference:** pitch scoring is much more accurate against an isolated vocal. Make one with Demucs (`demucs --two-stems=vocals`).

## 4. User flow

### 4.1 Song setup (planned, editor not built yet)
1. Add an audio file.
2. Paste the lyrics, one line per row.
3. Play the song and tap once at the start of each line to set the timings. Whisper can also auto-transcribe word timings, which is how the MVP song was made.
4. Mark the **cutoff line** and pick a **tier** (Easy, Medium or Hard) and a **genre**.
5. Optionally add an instrumental and a vocal stem.

### 4.2 Daily picker (planned)
A seeded random choice from the date (`seed = YYYY-MM-DD`) picks one Easy, one Medium and one Hard song from the library. Everyone gets the same three that day.

### 4.3 A round (built)
| Step | What happens | MVP |
|---|---|---|
| Listen | The song plays and lines light up word by word, karaoke-style. A Spotify-style progress bar runs. | ✅ |
| Cut | A tape-stop effect at the cutoff ("deny"), a screen shake and a "Your turn" splash | ✅ |
| Think timer | 10 s with a Skip button | ⏭ Left out of the MVP: you asked for a straight cut into singing |
| Count-in | 3 · 2 · 1 lands on the song's beat (128 BPM), so GO falls where the next line would start | ✅ |
| Sing (25 s) | The hidden lines show as blank bars, each sized to its word. A highlight sweeps through each bar when the original singer would sing it. A live pitch meter shows your melody against the original's shape. A 25 s progress bar has ticks where each line starts. | ✅ |
| Live lyrics | As you sing, what the app hears appears above each line. Every word you get right flips its bar to show the real lyric (green for exact, yellow for close). | ✅ |
| Reveal | After 25 s, or "I'm done", a **0.5 s crossfade** from the beat into the real song from the cutoff. The real lines highlight karaoke-style. Words you missed are shown with a red outline. | ✅ |
| Scores | The Lyrics, Pitch and Timing bars count up to X/10 one after another, then the song score and letter grade pop in. Confetti at 7/10 or above. | ✅ |

### 4.4 Typing mode (built)
For when you can't sing out loud: type the lines during the 25 s. Only lyrics are scored, so $S = L$.

## 5. Scoring

### 5.1 Lyrics $L$ (50%)
- Speech-to-text uses the browser's Web Speech API (continuous, with interim results and three alternatives per phrase).
- Both texts are normalized: lowercase, contractions and slang expanded (`gotta → got to`, `I've → I have`, `'cause → because`, `-in' → -ing`).
- A monotonic weighted alignment (LCS-style) matches the heard words to the target words. Ties go to the earliest line, so a repeated line fills the first copy first.
- Each word is **exact** (1.0), **close** (0.85, a soundalike or about 75% spelling similarity, e.g. *plays* for *place*) or **missed** (0).
- Matches are sticky: once a word lights up, it stays lit.

$$L = 10\cdot\frac{\sum_i c_i}{N_{\text{words}}}$$

### 5.2 Pitch $P$ (25%): the shape of the melody, not the key
1. Track your pitch with YIN at about 60 fps from the mic. The reference comes from the isolated vocal (pYIN, 20 ms frames).
2. Take a 50 ms median of each, then subtract each one's median. This makes the key irrelevant.
3. Distance is octave-folded: $d(u,r)=\big|\,((u-r) \bmod 12) - 6\,\big|$ mapped into $[0,6]$, so singing an octave lower is not penalized.
4. Dynamic time warping (DTW) over the two contours absorbs small timing differences. The best transposition offset in $[-2, 2]$ semitones is used.
5. The mean error $\bar e$ (in semitones) maps to a score, scaled by how much you actually sang:

$$P = 10\cdot\operatorname{clamp}\!\left(\frac{3.0-\bar e}{2.5}\right)\cdot\sqrt{\operatorname{clamp}\!\left(\frac{\text{your voiced time}}{0.5\cdot\text{original voiced time}}\right)}$$

### 5.3 Timing $T$ (25%)
For each hidden line $k$ (window = original start − 0.35 s to end + 0.35 s):
- **Coverage** $c_k$ = the fraction of the window you were voicing, divided by 0.55 and capped at 1.
- **Entry** $a_k$ uses the nearest voice onset (voice after at least 120 ms of quiet) to the line's start: $a_k = \operatorname{clamp}\big(1-(|\Delta t|-0.25)/1.0\big)$.
- **Spill:** singing through the gaps between lines costs up to 35%.

$$T = 10\cdot\frac{1}{K}\sum_k\left(0.6\,c_k + 0.4\,a_k\right)\cdot\left(1-0.5\,\operatorname{clamp}(\text{spill}-0.3,\,0,\,0.7)\right)$$

### 5.4 Song score and daily total
$$S = 0.5L + 0.25P + 0.25T \quad (\text{out of } 10)$$

Daily total over the three songs, out of 100, with harder songs weighted more:

$$\text{Total} = 3.0\,S_1 + 3.3\,S_2 + 3.7\,S_3$$

The MVP has one song, so it shows $10S$ out of 100.

**Letter grades** for $S$: A+ ≥ 9.5, A ≥ 9, A− ≥ 8.5, B+ ≥ 8, B ≥ 7.5, B− ≥ 7, C+ ≥ 6.5, C ≥ 6, C− ≥ 5.5, D ≥ 5, otherwise F.

### 5.5 Test results (automated, headless Chromium with a fake mic)
| Input | L | P | T | Grade |
|---|---|---|---|---|
| The original vocal, on time, plus one misheard word ("face") | 9.5 | 8.7 | 9.5 | A |
| The same vocal an **octave lower** and **2 s late**, no words | 0 | 8.0 | 4.0 | F |
| Silence | 0 | 0 | 0 | F |

So the octave and key are ignored, lateness is penalized, and silence scores zero.

## 6. Daily, streak, share
- The first finished round each day is official. Replays are "practice" and don't change the score or streak.
- The streak goes up by one if you also played yesterday, otherwise it resets to 1. It's stored in `localStorage`.
- The spoiler-free share card (Web Share on phones, clipboard on desktop) looks like this:
```
Finish the Lyric · Dec 12
🎤 Song 1 (Easy): A · 93/100
🟩🟩🟩🟩🟩🟩
🟩🟩🟩🟩🟩🟩🟩
🟩🟩🟩🟩🟩🟩⬛
Lyrics 9.5 · Pitch 8.7 · Timing 9.5
🔥 3-day streak
```

## 7. Look and feel
- **Font:** Figtree, a free geometric sans close to Spotify's Circular, in weights 800–900 for lyrics.
- **Colours:** #121212 background, #1ED760 green. The lyrics card is coloured like Spotify's lyrics view: the song's colour while listening, dark green during your turn.
- **Motion:** spring easing (`cubic-bezier(.34,1.56,.64,1)`), blur-in for heard words, a 3D flip for revealed bars, beat-synced count-in pulses, staggered score bars counting up, a bouncing grade badge and confetti. Honors `prefers-reduced-motion`.

## 8. Known limits
- Speech-to-text on *singing* is decent, not perfect. Chrome sends the audio to Google's speech service, so it needs a network connection. Safari and iOS work less reliably, and Firefox has no Web Speech API, so typing mode is the fallback there.
- Use headphones. Echo cancellation helps, but the beat leaking into the mic can confuse the pitch tracker.
- Recognition latency (about 0.3–0.8 s) is why timing uses mic voice activity, not the time each word was recognized.

## 9. MVP song data (We Found Love, 20–45 s clip)
| Item | Value | How it was made |
|---|---|---|
| Shown lines | "What it takes to come alive" / "It's the way I'm feeling I just can't deny" | Whisper (small.en), word timestamps |
| Cut | 11.55 s (tape-stop from 11.36; "deny" ends at 11.34) | |
| Count-in | beats at 12.31, 12.78, 13.25, GO at 13.72 | librosa beat track, 128 BPM |
| Hidden lines | "But I've gotta let it go" (13.82) / "We found love in a hopeless place" ×2 (18.22, 22.10) | Whisper |
| Pitch reference | 581 frames, 13.4–25 s | Demucs vocal stem → pYIN |
| Instrumental | Demucs no-vocals stem from the cut onward, then a 16-beat loop to fill 25 s | |

## 10. Roadmap
1. **Song editor** (§4.1): tap-to-time, set the cutoff, tier and genre, export JSON.
2. **Library and daily picker**: three songs a day, the weighted daily total and a final grade screen.
3. 10 s think timer with Skip.
4. Optional server-side Whisper for more accurate lyric recognition (for example on your VPS with Coolify).
5. A friends leaderboard (shared JSON or a small backend).
