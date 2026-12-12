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
**Goal:** the clip and its instrumental are served with the page (`audio/we-found-love.mp3`, `audio/we-found-love.bed.mp3`), so it plays with no upload. The page already looks for them there first.
**Status:** not hosted yet. Committing them makes them downloadable by anyone, because the repo is public, so that step is waiting for the owner's approval. Until then the page asks for the MP3 once and keeps it in the browser (IndexedDB).

Extras for each song, made once offline:
- **Instrumental** (`*.bed.mp3`): keeps the beat going while you sing. Without one, the app low-passes the original.
- **Vocal pitch reference:** from Demucs (`demucs --two-stems=vocals`) → pYIN, stored as numbers in the page.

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

### 5.2 Pitch $P$ (25%): only the ups and downs
You don't have to sound like the original singer. Any voice, key, octave or vocal range scores 10 if the melody rises and falls in the same places.

1. **Tracking.** YIN pitch tracking at about 60 fps from the mic. The reference is the isolated vocal (Demucs → pYIN with a 180 Hz floor, octave errors folded toward the melody's median).
2. **Cleanup.** 40 ms bins. Octave slips are folded toward the singer's own typical pitch ($\pm 8.5$ semitones), spikes are removed and the result is median-smoothed.
3. **Notes.** Each track is cut into notes: stable stretches whose pitch changes by more than 0.9 semitones become new notes.
4. **Where you sang it.** One time offset $\delta \in [-0.8, 2.4]$ s is found for the whole attempt, and each line can adjust it by $\pm 0.17$ s. Lateness is Timing's job, so it isn't charged twice.
5. **Two checks per line:**
   - **Moves $M$:** at every note change in the original, did your voice go the same way (up, down or level) within $\pm 60$ ms? Your threshold scales with your own range, so a narrow voice still counts. Guessing is corrected for, because a random voice gets about half right: $M = \operatorname{clamp}\big((\text{hit rate} - 0.4)/0.55\big)$.
   - **Shape $H$:** both curves are z-scored, which removes key and range: $z = (m-\mu)/\sigma$. Then the mean distance is taken with $\pm 80$ ms of slack: $H = \operatorname{clamp}\big((1.0 - \bar d)/0.65\big)$. A monotone ($\sigma < 0.45$) gets almost no shape credit.
6. **Line score.** Both checks must agree: $\ell = \sqrt{M \cdot H}\cdot\sqrt{\text{sung fraction}}$.
7. **Generous curve:** $P = 10\cdot\operatorname{clamp}\!\big((\bar\ell - 0.28)/0.5\big)^{0.8}$, so a right-shaped melody maxes out.

The results sheet shows a **Melody check** for each line: your curve (green, mapped into the original's key) over the original (grey), with a dot at every up or down, filled if you hit it and hollow if you missed it. It adds a tip on which line drifted most.

**Calibration** (synthetic singers, then the real mic pipeline):

| Singer | $P$ |
|---|---|
| Original vocal, any octave or key; 40% or 180% range; wobbly with vibrato; 0.35 s late with octave slips | 10.0 |
| Right ups and downs with wrong step sizes; a messy amateur (wobbly timing, noise, gaps) | 10.0 |
| Half right, then drifting flat | 4.3 |
| Random sliding voice / random notes | 0–6.7 |
| Upside-down melody, monotone speaking, silence | 0 |
| **Real mic pipeline:** Rihanna's vocal / the same an octave lower and 2 s late | 10.0 / 9.95 |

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
| The original vocal, on time, plus one misheard word ("face") | 9.5 | 10 | 9.5 | A |
| The same vocal an **octave lower** and **2 s late**, same words | 9.5 | 9.95 | 4.1 | B+ |
| Silence | 0 | 0 | 0 | F |

So the octave and key are ignored, lateness costs only Timing, and silence scores zero.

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
