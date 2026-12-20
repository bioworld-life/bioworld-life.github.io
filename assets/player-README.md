# BioWorld Player + PDF Reader

Standalone, reusable inline audio player + PDF reader component.
Dependency-free vanilla JS/CSS — **no external CDN**, no framework, no build step.
Built outside the BioWorld repo so it can be dropped into any static page
(BioWorld, TaichiNOW, tennis, MyVietnam, …) by copying two files.

| File | Purpose |
|---|---|
| `player.js` | Component logic. Exposes `window.BioWorldPlayerReader`. |
| `player.css` | Scoped styles (every class prefixed `.bwpr`). Light/dark via `prefers-color-scheme`. |
| `index.html` | Demo with configurable public placeholder audio/PDF, private/public mode toggle, `noindex` meta. |
| `README.md` | This file. |

## Features

**Audio player**
- Chapter playlist with EN/VI language toggle (any language codes work; UI strings ship for `en` and `vi`). Switching language keeps the same chapter and playback position.
- Play/pause, previous/next chapter, restart chapter, seek bar with current/total time, mute + volume.
- Playback speed 0.5×–2× (0.5, 0.75, 1, 1.25, 1.5, 1.75, 2), persisted per book.
- **Resume**: position saved to `localStorage` per book + language + chapter (`bwpr:<bookId>:<lang>:<chapterId>`), plus last language/chapter (`bwpr:<bookId>:last`). Saved on pause, chapter/language switch, tab hide, and page unload; throttled during playback. A finished chapter restarts from 0 next visit. Set `resume: false` to disable.
- **Transcript sync**: if a chapter provides `transcriptCues: [{start, end, text}]` (seconds), cues render as a clickable list, the active cue highlights in sync (`aria-current`), and optionally auto-scrolls ("Follow transcript" toggle). No cues → a "no transcript" note.
- Optional `autoAdvance: true` to play the next chapter when one ends.

**PDF reader (browser-native)**
- Inline viewer via `<object type="application/pdf">` with `<embed>` fallback, then a text fallback.
- Page navigation (prev/next + page-number input) via the `#page=` fragment; the `<object>` is rebuilt on change because changing the fragment alone does not reliably move the native viewer.
- Zoom (fit page / fit width / 50–200%) via the `#zoom=` fragment.
- Search note: searching is done by the browser's native PDF viewer (click inside the PDF, then Ctrl/Cmd+F or the viewer's search button). There is no JS PDF engine, so there is no programmatic in-PDF search — this is deliberate (no CDN, no pdf.js weight).
- **Download button only when `rights_allow: true`** *and* not in private mode.
- **Private mode** (`privateMode: true`): hides the download button, hides the PDF filename/direct-URL label, shows a "Private" badge, and ensures a `<meta name="robots" content="noindex, nofollow">` exists (the demo page also ships one statically). Note: private mode is presentation, not access control — the PDF/audio URLs are still in the DOM and network traffic. Protect truly private files at the host (auth, signed URLs, unguessable paths).

**Accessibility & mobile**
- Native buttons/sliders/selects with `aria-label`s, `aria-pressed` toggles, polite live-region status ("Resumed at…", "Now playing…"), visible `:focus-visible` outlines, 44px touch targets.
- Keyboard shortcuts (when focus is inside the player and not in a form control): Space/K play–pause, J/L ∓10s, ←/→ ∓5s (Shift: 30s), ↑/↓ volume, M mute, P/N prev/next chapter, `[` `]` speed. Listed in a collapsible help block in the UI.
- Responsive: two-column (player + playlist) collapses to one column ≤820px; PDF height adapts; volume slider hidden on small screens (hardware volume).
- `prefers-reduced-motion` respected; print stylesheet hides controls.

## Integration

Copy `player.js` and `player.css` next to your page (or into a shared
assets folder), then:

```html
<link rel="stylesheet" href="player.css">

<div id="book-player"></div>

<script src="player.js"></script>
<script>
  var player = BioWorldPlayerReader.init(
    document.getElementById('book-player'),
    {
      bookId: 'biology-basics',       // stable id; namespaces localStorage resume
      title: 'Biology Basics',
      rights_allow: false,            // true ONLY if PDF download is permitted
      privateMode: true,              // hide download + URL label, add noindex
      defaultLanguage: 'en',
      autoAdvance: false,
      languages: {
        en: {
          label: 'English',
          chapters: [
            {
              id: 'ch1',                       // stable per chapter (resume key)
              title: 'Chapter 1 — Cells',
              audioUrl: 'audio/ch1-en.mp3',    // relative or absolute URL
              pdfUrl: 'pdf/book-en.pdf',       // optional per chapter…
              pdfPage: 12,                     // …starting page in the PDF
              transcriptCues: [                // optional; seconds
                { start: 0, end: 6.5, text: 'Welcome…' },
                { start: 6.5, end: 13, text: '…' }
              ]
            }
            // …more chapters
          ]
        },
        vi: {
          label: 'Tiếng Việt',
          chapters: [
            {
              id: 'ch1',
              title: 'Chương 1 — Tế bào',
              audioUrl: 'audio/ch1-vi.mp3',
              pdfUrl: 'pdf/book-vi.pdf',
              pdfPage: 12,
              transcriptCues: []
            }
          ]
        }
      }
    }
  );
</script>
```

Notes:
- A shared PDF can be set once as top-level `pdfUrl` (and `pdfPage`); a chapter's own `pdfUrl`/`pdfPage` overrides it. Chapters without any PDF show a "No PDF" note and disabled PDF controls.
- Single-language shorthand: pass top-level `chapters: [...]` instead of `languages`.
- Keep chapter `id`s stable across deploys — they are the resume keys. Renaming an id resets that chapter's saved position.
- EN and VI chapter lists should be parallel (same order/count) for the language toggle to land on the matching chapter; if counts differ, the index is clamped.

### Auto-init (no JS config call)

```html
<div data-bwpr data-bwpr-config="book-config"></div>
<script type="application/json" id="book-config">
  { "bookId": "…", "title": "…", "rights_allow": false, "privateMode": true,
    "languages": { "en": { "label": "English", "chapters": [ … ] } } }
</script>
```

### API

`init(container, config)` returns an instance:

```js
player.play(); player.pause(); player.togglePlay();
player.seekTo(90);              // seconds
player.setChapter(2);           // 0-based, does not autoplay
player.setLanguage('vi');
player.setSpeed(1.5);           // one of 0.5…2
player.setPdfPage(42);
player.getState();              // {lang, chapterIndex, currentTime, speed, pdfPage, …}
player.destroy();               // saves position, stops audio, empties container
```

### Theming

Override CSS variables on the component root, e.g.:

```css
.bwpr { --bwpr-accent: #7a3b00; --bwpr-radius: 4px; }
```

Variables: `--bwpr-bg`, `--bwpr-surface`, `--bwpr-surface-2`, `--bwpr-text`,
`--bwpr-muted`, `--bwpr-border`, `--bwpr-accent`, `--bwpr-accent-text`,
`--bwpr-active-bg`, `--bwpr-error`, `--bwpr-radius`.

## Hosting notes

- **Audio seeking** needs the host to support HTTP range requests (GitHub Pages, archive.org, and most static hosts do). Without ranges, the seek bar may restart from 0 in some browsers.
- **PDF inline display**: serve as `application/pdf` and don't send `Content-Disposition: attachment` or `X-Frame-Options: DENY` for the PDF, or the native viewer won't embed. Cross-origin PDFs generally still embed via `<object>` in desktop browsers, but some mobile browsers (notably iOS Safari) render only the first page or hand off to a download — the fallback message covers that case; test on target devices.
- `#page=` / `#zoom=` fragments are honoured by Chrome/Edge/Firefox native viewers; Safari support is partial.
- `localStorage` resume is per browser/device and per origin. It silently no-ops where storage is blocked.

## Demo

Open `index.html` (any static server, or directly as a file — placeholder
media is remote). It uses public placeholder media — SoundHelix sample MP3s
and the W3C dummy PDF — configured at the bottom of the file; swap in real
book URLs there. The mode toggle re-initialises the component to show
private mode (no download, no filename label, `noindex`) vs.
public + `rights_allow: true` (download button visible).
