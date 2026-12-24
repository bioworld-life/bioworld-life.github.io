/*
 * BioWorld Player + PDF Reader — standalone, dependency-free component.
 *
 * Usage:
 *   <link rel="stylesheet" href="player.css">
 *   <div id="book-player"></div>
 *   <script src="player.js"></script>
 *   <script>
 *     BioWorldPlayerReader.init(document.getElementById('book-player'), {
 *       bookId: 'my-book',
 *       title: 'My Book',
 *       rights_allow: false,   // true only when download is permitted
 *       privateMode: true,     // hides download + direct-URL label, adds noindex
 *       defaultLanguage: 'en',
 *       languages: {
 *         en: { label: 'English', chapters: [
 *           { id: 'ch1', title: 'Chapter 1', audioUrl: 'ch1-en.mp3',
 *             pdfUrl: 'book-en.pdf', pdfPage: 1,
 *             transcriptCues: [{ start: 0, end: 5, text: '...' }] }
 *         ]},
 *         vi: { label: 'Tiếng Việt', chapters: [
 *           { id: 'ch1', title: 'Chương 1', audioUrl: 'ch1-vi.mp3',
 *             pdfUrl: 'book-vi.pdf', pdfPage: 1, transcriptCues: [] }
 *         ]}
 *       }
 *     });
 *   </script>
 *
 * No external CDN, no framework. PDF rendering uses the browser's native
 * viewer via <object> with an <embed> fallback.
 */
(function (global) {
  'use strict';

  var VERSION = '1.0.0';
  var SPEEDS = [0.5, 0.75, 1, 1.25, 1.5, 1.75, 2];
  var ZOOMS = [
    { value: 'page-fit', en: 'Fit page', vi: 'Vừa trang' },
    { value: 'page-width', en: 'Fit width', vi: 'Vừa chiều ngang' },
    { value: '50', en: '50%', vi: '50%' },
    { value: '75', en: '75%', vi: '75%' },
    { value: '100', en: '100%', vi: '100%' },
    { value: '125', en: '125%', vi: '125%' },
    { value: '150', en: '150%', vi: '150%' },
    { value: '200', en: '200%', vi: '200%' }
  ];

  var STRINGS = {
    en: {
      chapters: 'Chapters', transcript: 'Transcript', follow: 'Follow transcript',
      noTranscript: 'No transcript cues for this chapter.',
      play: 'Play', pause: 'Pause', previous: 'Previous chapter',
      next: 'Next chapter', restart: 'Restart chapter', mute: 'Mute',
      unmute: 'Unmute', speed: 'Playback speed', seek: 'Seek',
      volume: 'Volume', language: 'Language', privateBadge: 'Private',
      resumedAt: 'Resumed at', nowPlaying: 'Now playing',
      pdf: 'PDF reader', page: 'Page', go: 'Go', zoom: 'Zoom',
      prevPage: 'Previous page', nextPage: 'Next page',
      downloadPdf: 'Download PDF', noPdf: 'No PDF for this chapter.',
      pdfFallback: 'Your browser could not display this PDF inline.',
      openPdf: 'Open the PDF',
      searchNote: 'To search the PDF, click inside it first, then use your ' +
        'browser\u2019s find shortcut (Ctrl+F / Cmd+F) or the PDF toolbar\u2019s ' +
        'search button. Search is provided by the browser\u2019s native PDF viewer.',
      audioError: 'This audio could not be loaded. Check the file URL and format.',
      keyboard: 'Keyboard shortcuts',
      keyboardHelp: 'Space/K play\u2013pause \u00b7 J/L back/forward 10s \u00b7 ' +
        '\u2190/\u2192 back/forward 5s (Shift: 30s) \u00b7 \u2191/\u2193 volume \u00b7 ' +
        'M mute \u00b7 P/N previous/next chapter \u00b7 [ ] speed'
    },
    vi: {
      chapters: 'Danh sách chương', transcript: 'Bản ghi lời',
      follow: 'Theo dõi bản ghi lời',
      noTranscript: 'Chương này chưa có bản ghi lời theo thời gian.',
      play: 'Phát', pause: 'Tạm dừng', previous: 'Chương trước',
      next: 'Chương tiếp theo', restart: 'Nghe lại từ đầu', mute: 'Tắt tiếng',
      unmute: 'Bật tiếng', speed: 'Tốc độ phát', seek: 'Tua',
      volume: 'Âm lượng', language: 'Ngôn ngữ', privateBadge: 'Riêng tư',
      resumedAt: 'Tiếp tục từ', nowPlaying: 'Đang phát',
      pdf: 'Đọc PDF', page: 'Trang', go: 'Đi', zoom: 'Thu phóng',
      prevPage: 'Trang trước', nextPage: 'Trang tiếp theo',
      downloadPdf: 'Tải PDF', noPdf: 'Chương này không có PDF.',
      pdfFallback: 'Trình duyệt không hiển thị được PDF này tại chỗ.',
      openPdf: 'Mở PDF',
      searchNote: 'Để tìm trong PDF, hãy nhấp vào trong PDF trước, rồi dùng ' +
        'phím tìm kiếm của trình duyệt (Ctrl+F / Cmd+F) hoặc nút tìm kiếm ' +
        'trên thanh công cụ PDF. Tìm kiếm do trình đọc PDF gốc của trình duyệt cung cấp.',
      audioError: 'Không tải được âm thanh này. Hãy kiểm tra đường dẫn và định dạng tệp.',
      keyboard: 'Phím tắt',
      keyboardHelp: 'Space/K phát\u2013tạm dừng \u00b7 J/L lùi/tiến 10 giây \u00b7 ' +
        '\u2190/\u2192 lùi/tiến 5 giây (Shift: 30 giây) \u00b7 \u2191/\u2193 âm lượng \u00b7 ' +
        'M tắt tiếng \u00b7 P/N chương trước/tiếp theo \u00b7 [ ] tốc độ'
    }
  };

  /* ---------- small helpers ---------- */

  function el(tag, className, text) {
    var node = document.createElement(tag);
    if (className) node.className = className;
    if (text != null) node.textContent = text;
    return node;
  }

  function clamp(value, min, max) {
    return Math.min(max, Math.max(min, value));
  }

  function formatTime(seconds) {
    if (!isFinite(seconds) || seconds < 0) return '0:00';
    var total = Math.floor(seconds);
    var h = Math.floor(total / 3600);
    var m = Math.floor((total % 3600) / 60);
    var s = total % 60;
    var mm = h > 0 && m < 10 ? '0' + m : String(m);
    var ss = s < 10 ? '0' + s : String(s);
    return (h > 0 ? h + ':' : '') + mm + ':' + ss;
  }

  function storageGet(key) {
    try {
      var raw = global.localStorage.getItem(key);
      return raw ? JSON.parse(raw) : null;
    } catch (err) { return null; }
  }

  function storageSet(key, value) {
    try { global.localStorage.setItem(key, JSON.stringify(value)); }
    catch (err) { /* private browsing / quota: resume simply won't persist */ }
  }

  function storageRemove(key) {
    try { global.localStorage.removeItem(key); } catch (err) { /* ignore */ }
  }

  function pdfUrlWithView(url, page, zoom) {
    var base = String(url).split('#')[0];
    return base + '#page=' + encodeURIComponent(page) +
      '&zoom=' + encodeURIComponent(zoom);
  }

  function fileLabel(url) {
    try {
      var path = String(url).split('#')[0].split('?')[0];
      return decodeURIComponent(path.substring(path.lastIndexOf('/') + 1)) || path;
    } catch (err) { return ''; }
  }

  function normalizeCues(cues) {
    if (!Array.isArray(cues)) return [];
    return cues.map(function (cue) {
      return {
        start: Number(cue.start != null ? cue.start : cue.startTime) || 0,
        end: Number(cue.end != null ? cue.end : cue.endTime) || 0,
        text: String(cue.text || '')
      };
    }).filter(function (cue) { return cue.text; })
      .sort(function (a, b) { return a.start - b.start; });
  }

  /* ---------- component ---------- */

  function init(container, config) {
    if (!container) throw new Error('BioWorldPlayerReader.init: container is required');
    config = config || {};

    var bookId = String(config.bookId || config.id || 'book');
    var rightsAllow = config.rights_allow === true || config.rightsAllow === true;
    var privateMode = config.privateMode === true || config.private_mode === true;
    var resumeEnabled = config.resume !== false;
    var autoAdvance = config.autoAdvance === true;
    var prefix = String(config.storagePrefix || 'bwpr') + ':' + bookId;

    var languages = config.languages || {};
    // Convenience shape: a flat chapters[] becomes the default language.
    if (!Object.keys(languages).length && Array.isArray(config.chapters)) {
      var onlyLang = config.defaultLanguage || 'en';
      languages = {};
      languages[onlyLang] = { label: onlyLang.toUpperCase(), chapters: config.chapters };
    }
    var langCodes = Object.keys(languages).filter(function (code) {
      return languages[code] && Array.isArray(languages[code].chapters) &&
        languages[code].chapters.length;
    });
    if (!langCodes.length) {
      throw new Error('BioWorldPlayerReader.init: config.languages with chapters is required');
    }

    if (privateMode) ensureNoindex();

    var state = {
      lang: langCodes.indexOf(config.defaultLanguage) >= 0
        ? config.defaultLanguage : langCodes[0],
      chapterIndex: clamp(config.defaultChapterIndex || 0, 0, 9999),
      speed: 1,
      pdfPage: 1,
      pdfZoom: String(config.pdfZoom || 'page-fit'),
      followTranscript: true,
      seeking: false,
      pendingSeek: null,
      activeCueIndex: -1,
      lastSavedAt: 0,
      destroyed: false
    };

    // Restore last language/chapter/speed for this book.
    if (resumeEnabled) {
      var last = storageGet(prefix + ':last');
      if (last && langCodes.indexOf(last.lang) >= 0) {
        state.lang = last.lang;
        if (typeof last.chapterIndex === 'number') state.chapterIndex = last.chapterIndex;
      }
      var savedSpeed = storageGet(prefix + ':speed');
      if (savedSpeed && SPEEDS.indexOf(savedSpeed.speed) >= 0) state.speed = savedSpeed.speed;
    }
    state.chapterIndex = clamp(state.chapterIndex, 0, chapters().length - 1);

    function chapters() { return languages[state.lang].chapters; }
    function chapter() { return chapters()[state.chapterIndex] || {}; }
    function t() { return STRINGS[state.lang] || STRINGS.en; }
    function chapterKey(ch) {
      return prefix + ':' + state.lang + ':' + (ch.id || state.chapterIndex);
    }
    function currentPdfUrl() {
      return chapter().pdfUrl || config.pdfUrl || '';
    }
    function currentPdfEmbedUrl() {
      return chapter().pdfEmbedUrl || config.pdfEmbedUrl || '';
    }
    function canDownload() { return rightsAllow && !privateMode; }

    /* ----- DOM skeleton ----- */

    container.innerHTML = '';
    var root = el('section', 'bwpr');
    root.setAttribute('aria-label', config.title || 'Audio player and PDF reader');
    container.appendChild(root);

    var header = el('div', 'bwpr-header');
    var titleEl = el('h2', 'bwpr-title', config.title || '');
    if (!config.title) titleEl.hidden = true;
    header.appendChild(titleEl);

    var langGroup = el('div', 'bwpr-lang-toggle');
    langGroup.setAttribute('role', 'group');
    var langButtons = {};
    langCodes.forEach(function (code) {
      var btn = el('button', 'bwpr-lang-btn',
        languages[code].label || code.toUpperCase());
      btn.type = 'button';
      btn.dataset.lang = code;
      btn.addEventListener('click', function () { setLanguage(code); });
      langButtons[code] = btn;
      langGroup.appendChild(btn);
    });
    if (langCodes.length > 1) header.appendChild(langGroup);

    var privateBadge = el('span', 'bwpr-private-badge');
    if (privateMode) header.appendChild(privateBadge);
    root.appendChild(header);

    var layout = el('div', 'bwpr-layout');
    var main = el('div', 'bwpr-main');
    var aside = el('aside', 'bwpr-playlist-wrap');
    layout.appendChild(main);
    layout.appendChild(aside);
    root.appendChild(layout);

    var chapterTitle = el('h3', 'bwpr-chapter-title');
    main.appendChild(chapterTitle);

    var audio = document.createElement('audio');
    audio.preload = 'metadata';
    audio.className = 'bwpr-audio';
    main.appendChild(audio);

    // Seek row: current time / slider / duration.
    var seekRow = el('div', 'bwpr-seek-row');
    var currentTimeEl = el('span', 'bwpr-time', '0:00');
    var seek = document.createElement('input');
    seek.type = 'range';
    seek.className = 'bwpr-seek';
    seek.min = '0'; seek.max = '1000'; seek.step = '1'; seek.value = '0';
    var durationEl = el('span', 'bwpr-time', '0:00');
    seekRow.appendChild(currentTimeEl);
    seekRow.appendChild(seek);
    seekRow.appendChild(durationEl);
    main.appendChild(seekRow);

    // Transport row.
    var controls = el('div', 'bwpr-controls');
    var prevBtn = transportButton('\u23EE', function () { setChapter(state.chapterIndex - 1, { autoplay: !audio.paused }); });
    var playBtn = transportButton('\u25B6', togglePlay);
    playBtn.classList.add('bwpr-play');
    var nextBtn = transportButton('\u23ED', function () { setChapter(state.chapterIndex + 1, { autoplay: !audio.paused }); });
    var restartBtn = transportButton('\u21BA', function () {
      storageRemove(chapterKey(chapter()));
      seekTo(0);
      savePosition(true);
    });
    controls.appendChild(prevBtn);
    controls.appendChild(playBtn);
    controls.appendChild(nextBtn);
    controls.appendChild(restartBtn);

    var speedLabel = el('label', 'bwpr-speed-label');
    var speedText = el('span', 'bwpr-speed-text');
    var speedSelect = document.createElement('select');
    speedSelect.className = 'bwpr-speed';
    SPEEDS.forEach(function (speed) {
      var opt = document.createElement('option');
      opt.value = String(speed);
      opt.textContent = speed + '\u00d7';
      speedSelect.appendChild(opt);
    });
    speedSelect.value = String(state.speed);
    speedSelect.addEventListener('change', function () {
      setSpeed(parseFloat(speedSelect.value));
    });
    speedLabel.appendChild(speedText);
    speedLabel.appendChild(speedSelect);
    controls.appendChild(speedLabel);

    var muteBtn = transportButton('\uD83D\uDD0A', function () {
      audio.muted = !audio.muted;
      updateMuteButton();
    });
    var volume = document.createElement('input');
    volume.type = 'range';
    volume.className = 'bwpr-volume';
    volume.min = '0'; volume.max = '1'; volume.step = '0.05'; volume.value = '1';
    volume.addEventListener('input', function () {
      audio.volume = parseFloat(volume.value);
      audio.muted = audio.volume === 0;
      updateMuteButton();
    });
    controls.appendChild(muteBtn);
    controls.appendChild(volume);
    main.appendChild(controls);

    var status = el('p', 'bwpr-status');
    status.setAttribute('role', 'status');
    status.setAttribute('aria-live', 'polite');
    main.appendChild(status);

    var errorEl = el('p', 'bwpr-error');
    errorEl.setAttribute('role', 'alert');
    errorEl.hidden = true;
    main.appendChild(errorEl);

    var help = el('details', 'bwpr-help');
    var helpSummary = el('summary', 'bwpr-help-summary');
    var helpBody = el('p', 'bwpr-help-body');
    help.appendChild(helpSummary);
    help.appendChild(helpBody);
    main.appendChild(help);

    // Transcript.
    var transcriptWrap = el('div', 'bwpr-transcript-wrap');
    var transcriptHeader = el('div', 'bwpr-transcript-header');
    var transcriptTitle = el('h4', 'bwpr-transcript-title');
    var followLabel = el('label', 'bwpr-follow-label');
    var followCheckbox = document.createElement('input');
    followCheckbox.type = 'checkbox';
    followCheckbox.checked = true;
    followCheckbox.addEventListener('change', function () {
      state.followTranscript = followCheckbox.checked;
    });
    var followText = el('span');
    followLabel.appendChild(followCheckbox);
    followLabel.appendChild(followText);
    transcriptHeader.appendChild(transcriptTitle);
    transcriptHeader.appendChild(followLabel);
    var transcriptList = el('ol', 'bwpr-transcript');
    var transcriptEmpty = el('p', 'bwpr-transcript-empty');
    transcriptWrap.appendChild(transcriptHeader);
    transcriptWrap.appendChild(transcriptList);
    transcriptWrap.appendChild(transcriptEmpty);
    if (config.hideTranscript) transcriptWrap.hidden = true;
    main.appendChild(transcriptWrap);

    // Playlist.
    var playlistTitle = el('h3', 'bwpr-playlist-title');
    var playlist = el('ol', 'bwpr-playlist');
    aside.appendChild(playlistTitle);
    aside.appendChild(playlist);

    // PDF section.
    var pdfSection = el('div', 'bwpr-pdf');
    var pdfHeader = el('div', 'bwpr-pdf-header');
    var pdfTitle = el('h3', 'bwpr-pdf-title');
    var pdfFileLabel = el('span', 'bwpr-pdf-file');
    pdfHeader.appendChild(pdfTitle);
    pdfHeader.appendChild(pdfFileLabel);

    var pdfControls = el('div', 'bwpr-pdf-controls');
    var prevPageBtn = transportButton('\u2039', function () { setPdfPage(state.pdfPage - 1); });
    var pageLabel = el('label', 'bwpr-page-label');
    var pageText = el('span');
    var pageInput = document.createElement('input');
    pageInput.type = 'number';
    pageInput.className = 'bwpr-page-input';
    pageInput.min = '1'; pageInput.step = '1'; pageInput.value = '1';
    pageInput.inputMode = 'numeric';
    var goBtn = el('button', 'bwpr-btn');
    goBtn.type = 'button';
    goBtn.addEventListener('click', function () {
      setPdfPage(parseInt(pageInput.value, 10) || 1);
    });
    pageInput.addEventListener('keydown', function (event) {
      if (event.key === 'Enter') { event.preventDefault(); goBtn.click(); }
    });
    pageLabel.appendChild(pageText);
    pageLabel.appendChild(pageInput);
    var nextPageBtn = transportButton('\u203A', function () { setPdfPage(state.pdfPage + 1); });

    var zoomLabel = el('label', 'bwpr-zoom-label');
    var zoomText = el('span');
    var zoomSelect = document.createElement('select');
    zoomSelect.className = 'bwpr-zoom';
    zoomSelect.addEventListener('change', function () {
      state.pdfZoom = zoomSelect.value;
      renderPdf();
    });
    zoomLabel.appendChild(zoomText);
    zoomLabel.appendChild(zoomSelect);

    var downloadLink = el('a', 'bwpr-btn bwpr-download');
    downloadLink.setAttribute('download', '');
    downloadLink.rel = 'noopener';

    pdfControls.appendChild(prevPageBtn);
    pdfControls.appendChild(pageLabel);
    pdfControls.appendChild(goBtn);
    pdfControls.appendChild(nextPageBtn);
    pdfControls.appendChild(zoomLabel);
    pdfControls.appendChild(downloadLink);
    pdfHeader.appendChild(pdfControls);
    pdfSection.appendChild(pdfHeader);

    var searchNote = el('p', 'bwpr-search-note');
    pdfSection.appendChild(searchNote);

    var pdfViewer = el('div', 'bwpr-pdf-viewer');
    pdfSection.appendChild(pdfViewer);
    root.appendChild(pdfSection);

    function transportButton(glyph, onClick) {
      var btn = el('button', 'bwpr-btn bwpr-transport', glyph);
      btn.type = 'button';
      btn.addEventListener('click', onClick);
      return btn;
    }

    /* ----- labels / i18n ----- */

    function applyLabels() {
      var s = t();
      langGroup.setAttribute('aria-label', s.language);
      langCodes.forEach(function (code) {
        var active = code === state.lang;
        langButtons[code].classList.toggle('is-active', active);
        langButtons[code].setAttribute('aria-pressed', String(active));
      });
      privateBadge.textContent = s.privateBadge;
      playlistTitle.textContent = s.chapters;
      transcriptTitle.textContent = s.transcript;
      followText.textContent = s.follow;
      transcriptEmpty.textContent = s.noTranscript;
      prevBtn.setAttribute('aria-label', s.previous);
      prevBtn.title = s.previous;
      nextBtn.setAttribute('aria-label', s.next);
      nextBtn.title = s.next;
      restartBtn.setAttribute('aria-label', s.restart);
      restartBtn.title = s.restart;
      speedText.textContent = s.speed;
      speedSelect.setAttribute('aria-label', s.speed);
      seek.setAttribute('aria-label', s.seek);
      volume.setAttribute('aria-label', s.volume);
      helpSummary.textContent = s.keyboard;
      helpBody.textContent = s.keyboardHelp;
      pdfTitle.textContent = s.pdf;
      pageText.textContent = s.page;
      goBtn.textContent = s.go;
      prevPageBtn.setAttribute('aria-label', s.prevPage);
      prevPageBtn.title = s.prevPage;
      nextPageBtn.setAttribute('aria-label', s.nextPage);
      nextPageBtn.title = s.nextPage;
      zoomText.textContent = s.zoom;
      downloadLink.textContent = s.downloadPdf;
      searchNote.textContent = s.searchNote;
      // Zoom options are language-dependent; rebuild preserving selection.
      zoomSelect.innerHTML = '';
      ZOOMS.forEach(function (zoom) {
        var opt = document.createElement('option');
        opt.value = zoom.value;
        opt.textContent = zoom[state.lang] || zoom.en;
        zoomSelect.appendChild(opt);
      });
      zoomSelect.value = state.pdfZoom;
      if (zoomSelect.value !== state.pdfZoom) {
        state.pdfZoom = 'page-fit';
        zoomSelect.value = state.pdfZoom;
      }
      updatePlayButton();
      updateMuteButton();
    }

    function updatePlayButton() {
      var playing = !audio.paused && !audio.ended;
      playBtn.textContent = playing ? '\u275A\u275A' : '\u25B6';
      playBtn.setAttribute('aria-label', playing ? t().pause : t().play);
      playBtn.title = playing ? t().pause : t().play;
      playBtn.setAttribute('aria-pressed', String(playing));
    }

    function updateMuteButton() {
      var muted = audio.muted || audio.volume === 0;
      muteBtn.textContent = muted ? '\uD83D\uDD07' : '\uD83D\uDD0A';
      muteBtn.setAttribute('aria-label', muted ? t().unmute : t().mute);
      muteBtn.title = muted ? t().unmute : t().mute;
      muteBtn.setAttribute('aria-pressed', String(muted));
    }

    /* ----- playlist / transcript ----- */

    function renderPlaylist() {
      playlist.innerHTML = '';
      chapters().forEach(function (ch, index) {
        var item = el('li', 'bwpr-playlist-item');
        var btn = el('button', 'bwpr-chapter-btn');
        btn.type = 'button';
        var num = el('span', 'bwpr-chapter-num', String(index + 1));
        var name = el('span', 'bwpr-chapter-name', ch.title || ('Chapter ' + (index + 1)));
        btn.appendChild(num);
        btn.appendChild(name);
        if (index === state.chapterIndex) {
          btn.classList.add('is-active');
          btn.setAttribute('aria-current', 'true');
        }
        btn.addEventListener('click', function () {
          setChapter(index, { autoplay: true });
        });
        item.appendChild(btn);
        playlist.appendChild(item);
      });
      prevBtn.disabled = state.chapterIndex <= 0;
      nextBtn.disabled = state.chapterIndex >= chapters().length - 1;
    }

    var cueButtons = [];
    function renderTranscript() {
      var cues = normalizeCues(chapter().transcriptCues || chapter().cues);
      state.cues = cues;
      state.activeCueIndex = -1;
      cueButtons = [];
      transcriptList.innerHTML = '';
      transcriptEmpty.hidden = cues.length > 0;
      followLabel.hidden = cues.length === 0;
      cues.forEach(function (cue, index) {
        var item = el('li', 'bwpr-cue-item');
        var btn = el('button', 'bwpr-cue');
        btn.type = 'button';
        var time = el('span', 'bwpr-cue-time', formatTime(cue.start));
        var text = el('span', 'bwpr-cue-text', cue.text);
        btn.appendChild(time);
        btn.appendChild(text);
        btn.addEventListener('click', function () {
          seekTo(cue.start);
          play();
        });
        cueButtons[index] = btn;
        item.appendChild(btn);
        transcriptList.appendChild(item);
      });
      updateTranscriptActive(audio.currentTime || 0);
    }

    function updateTranscriptActive(time) {
      var cues = state.cues || [];
      var active = -1;
      for (var i = 0; i < cues.length; i++) {
        var end = cues[i].end > cues[i].start
          ? cues[i].end
          : (i + 1 < cues.length ? cues[i + 1].start : Infinity);
        if (time >= cues[i].start && time < end) { active = i; break; }
      }
      if (active === state.activeCueIndex) return;
      if (cueButtons[state.activeCueIndex]) {
        cueButtons[state.activeCueIndex].classList.remove('is-active');
        cueButtons[state.activeCueIndex].removeAttribute('aria-current');
      }
      state.activeCueIndex = active;
      if (active >= 0 && cueButtons[active]) {
        cueButtons[active].classList.add('is-active');
        cueButtons[active].setAttribute('aria-current', 'true');
        if (state.followTranscript && !audio.paused) {
          cueButtons[active].scrollIntoView({ block: 'nearest', behavior: 'smooth' });
        }
      }
    }

    /* ----- PDF ----- */

    function renderPdf() {
      var embedUrl = currentPdfEmbedUrl();
      if (embedUrl) {
        pdfControls.hidden = true;
        searchNote.hidden = true;
        downloadLink.hidden = true;
        pdfFileLabel.hidden = true;
        pdfViewer.innerHTML = '';
        var frame = document.createElement('iframe');
        frame.className = 'bwpr-pdf-embed-frame';
        frame.src = embedUrl;
        frame.title = t().pdf + ': ' + (chapter().title || '');
        frame.setAttribute('allow', 'autoplay');
        pdfViewer.appendChild(frame);
        return;
      }
      pdfControls.hidden = false;
      searchNote.hidden = false;
      var url = currentPdfUrl();
      pageInput.value = String(state.pdfPage);
      prevPageBtn.disabled = state.pdfPage <= 1 || !url;
      nextPageBtn.disabled = !url;
      pageInput.disabled = !url;
      goBtn.disabled = !url;
      zoomSelect.disabled = !url;

      // Download only when rights allow it AND not in private mode.
      if (url && canDownload()) {
        downloadLink.href = url.split('#')[0];
        downloadLink.hidden = false;
      } else {
        downloadLink.removeAttribute('href');
        downloadLink.hidden = true;
      }
      // Direct-URL / filename label is hidden in private mode.
      pdfFileLabel.textContent = (!privateMode && url) ? fileLabel(url) : '';
      pdfFileLabel.hidden = !pdfFileLabel.textContent;

      pdfViewer.innerHTML = '';
      if (!url) {
        pdfViewer.appendChild(el('p', 'bwpr-pdf-empty', t().noPdf));
        return;
      }
      var viewUrl = pdfUrlWithView(url, state.pdfPage, state.pdfZoom);

      // Native viewer: <object> first, <embed> fallback inside it,
      // then a plain fallback message (link only when download is allowed).
      var object = document.createElement('object');
      object.className = 'bwpr-pdf-object';
      object.type = 'application/pdf';
      object.data = viewUrl;
      object.setAttribute('aria-label', t().pdf + ': ' + (chapter().title || ''));

      var embed = document.createElement('embed');
      embed.className = 'bwpr-pdf-embed';
      embed.type = 'application/pdf';
      embed.src = viewUrl;
      object.appendChild(embed);

      var fallback = el('p', 'bwpr-pdf-fallback', t().pdfFallback + ' ');
      if (canDownload()) {
        var link = el('a', '', t().openPdf);
        link.href = url.split('#')[0];
        link.target = '_blank';
        link.rel = 'noopener';
        fallback.appendChild(link);
      }
      object.appendChild(fallback);
      pdfViewer.appendChild(object);
    }

    function setPdfPage(page) {
      state.pdfPage = Math.max(1, Math.floor(page) || 1);
      // Rebuilding the <object> is required: changing only the #page=
      // fragment does not reliably move the native viewer.
      renderPdf();
    }

    /* ----- playback ----- */

    function savePosition(force) {
      if (!resumeEnabled || state.destroyed) return;
      var now = Date.now();
      if (!force && now - state.lastSavedAt < 2000) return;
      state.lastSavedAt = now;
      var ch = chapter();
      if (audio.currentTime > 0 && !audio.ended) {
        storageSet(chapterKey(ch), {
          time: audio.currentTime,
          duration: isFinite(audio.duration) ? audio.duration : null,
          updatedAt: now
        });
      }
      storageSet(prefix + ':last', {
        lang: state.lang,
        chapterIndex: state.chapterIndex,
        chapterId: ch.id || null,
        updatedAt: now
      });
    }

    function savedTimeFor(ch) {
      if (!resumeEnabled) return 0;
      var saved = storageGet(chapterKey(ch));
      return saved && typeof saved.time === 'number' ? saved.time : 0;
    }

    function setChapter(index, options) {
      options = options || {};
      index = clamp(index, 0, chapters().length - 1);
      savePosition(true);
      state.chapterIndex = index;
      var ch = chapter();

      chapterTitle.textContent = ch.title || '';
      errorEl.hidden = true;
      state.pendingSeek = typeof options.seekTo === 'number'
        ? options.seekTo
        : savedTimeFor(ch);
      if (state.pendingSeek > 5) {
        status.textContent = t().resumedAt + ' ' + formatTime(state.pendingSeek) +
          ' \u00b7 ' + (ch.title || '');
      } else {
        status.textContent = t().nowPlaying + ': ' + (ch.title || '');
      }

      audio.src = ch.audioUrl || '';
      audio.playbackRate = state.speed;
      audio.load();
      updateTimeUI();
      renderPlaylist();
      renderTranscript();

      state.pdfPage = Math.max(1, Math.floor(ch.pdfPage || config.pdfPage || 1));
      renderPdf();
      savePosition(true);

      if (options.autoplay) play();
      updatePlayButton();
    }

    function setLanguage(code) {
      if (code === state.lang || langCodes.indexOf(code) < 0) return;
      var wasPlaying = !audio.paused;
      var position = audio.currentTime || 0;
      savePosition(true);
      state.lang = code;
      state.chapterIndex = clamp(state.chapterIndex, 0, chapters().length - 1);
      applyLabels();
      // Keep the same chapter position across languages when possible.
      setChapter(state.chapterIndex, {
        autoplay: wasPlaying,
        seekTo: position > 0 ? position : undefined
      });
    }

    function play() {
      var promise = audio.play();
      if (promise && typeof promise.catch === 'function') {
        promise.catch(function () { updatePlayButton(); });
      }
    }

    function togglePlay() {
      if (audio.paused || audio.ended) play();
      else audio.pause();
    }

    function seekTo(seconds) {
      var duration = isFinite(audio.duration) ? audio.duration : Infinity;
      var target = clamp(seconds, 0, duration);
      try { audio.currentTime = target; } catch (err) { state.pendingSeek = target; }
      updateTimeUI();
      updateTranscriptActive(target);
    }

    function setSpeed(speed) {
      if (SPEEDS.indexOf(speed) < 0) speed = 1;
      state.speed = speed;
      audio.playbackRate = speed;
      speedSelect.value = String(speed);
      storageSet(prefix + ':speed', { speed: speed, updatedAt: Date.now() });
    }

    function stepSpeed(direction) {
      var index = SPEEDS.indexOf(state.speed);
      var next = clamp(index + direction, 0, SPEEDS.length - 1);
      setSpeed(SPEEDS[next]);
    }

    function updateTimeUI() {
      var duration = isFinite(audio.duration) ? audio.duration : 0;
      var current = state.seeking
        ? (parseFloat(seek.value) / 1000) * duration
        : (audio.currentTime || 0);
      currentTimeEl.textContent = formatTime(current);
      durationEl.textContent = formatTime(duration);
      if (!state.seeking && duration > 0) {
        seek.value = String(Math.round((audio.currentTime / duration) * 1000));
      }
      seek.setAttribute('aria-valuetext',
        formatTime(current) + ' / ' + formatTime(duration));
    }

    /* ----- events ----- */

    seek.addEventListener('input', function () {
      state.seeking = true;
      updateTimeUI();
    });
    seek.addEventListener('change', function () {
      var duration = isFinite(audio.duration) ? audio.duration : 0;
      state.seeking = false;
      if (duration > 0) seekTo((parseFloat(seek.value) / 1000) * duration);
      savePosition(true);
    });

    audio.addEventListener('loadedmetadata', function () {
      audio.playbackRate = state.speed;
      if (state.pendingSeek != null && state.pendingSeek > 0) {
        var duration = isFinite(audio.duration) ? audio.duration : Infinity;
        // Don't resume into the final seconds of a finished chapter.
        if (state.pendingSeek < duration - 3) seekTo(state.pendingSeek);
        else seekTo(0);
        state.pendingSeek = null;
      }
      updateTimeUI();
    });
    audio.addEventListener('timeupdate', function () {
      updateTimeUI();
      updateTranscriptActive(audio.currentTime || 0);
      savePosition(false);
    });
    audio.addEventListener('play', updatePlayButton);
    audio.addEventListener('pause', function () {
      updatePlayButton();
      savePosition(true);
    });
    audio.addEventListener('ended', function () {
      updatePlayButton();
      storageRemove(chapterKey(chapter())); // finished: next visit starts over
      if (autoAdvance && state.chapterIndex < chapters().length - 1) {
        setChapter(state.chapterIndex + 1, { autoplay: true, seekTo: 0 });
      }
    });
    audio.addEventListener('error', function () {
      if (!chapter().audioUrl) return;
      errorEl.textContent = t().audioError;
      errorEl.hidden = false;
      updatePlayButton();
    });

    root.addEventListener('keydown', function (event) {
      var target = event.target;
      var tag = target && target.tagName;
      // Let form controls keep their native keyboard behaviour.
      if (tag === 'INPUT' || tag === 'SELECT' || tag === 'TEXTAREA' ||
          (target && target.isContentEditable)) return;
      if (event.metaKey || event.ctrlKey || event.altKey) return;

      var key = event.key;
      var lower = key.length === 1 ? key.toLowerCase() : key;
      if (key === ' ' && tag === 'BUTTON') return; // native button activation
      switch (lower) {
        case ' ': case 'k':
          event.preventDefault(); togglePlay(); break;
        case 'j': seekTo(audio.currentTime - 10); break;
        case 'l': seekTo(audio.currentTime + 10); break;
        case 'arrowleft':
          event.preventDefault();
          seekTo(audio.currentTime - (event.shiftKey ? 30 : 5)); break;
        case 'arrowright':
          event.preventDefault();
          seekTo(audio.currentTime + (event.shiftKey ? 30 : 5)); break;
        case 'arrowup':
          event.preventDefault();
          audio.volume = clamp(audio.volume + 0.1, 0, 1);
          volume.value = String(audio.volume);
          audio.muted = false; updateMuteButton(); break;
        case 'arrowdown':
          event.preventDefault();
          audio.volume = clamp(audio.volume - 0.1, 0, 1);
          volume.value = String(audio.volume);
          updateMuteButton(); break;
        case 'm': audio.muted = !audio.muted; updateMuteButton(); break;
        case 'n': setChapter(state.chapterIndex + 1, { autoplay: !audio.paused }); break;
        case 'p': setChapter(state.chapterIndex - 1, { autoplay: !audio.paused }); break;
        case '[': stepSpeed(-1); break;
        case ']': stepSpeed(1); break;
        default: return;
      }
      savePosition(true);
    });

    function onVisibilityChange() {
      if (document.visibilityState === 'hidden') savePosition(true);
    }
    function onBeforeUnload() { savePosition(true); }
    document.addEventListener('visibilitychange', onVisibilityChange);
    global.addEventListener('beforeunload', onBeforeUnload);

    /* ----- boot ----- */

    applyLabels();
    setChapter(state.chapterIndex, { autoplay: false });
    setSpeed(state.speed);

    return {
      version: VERSION,
      play: play,
      pause: function () { audio.pause(); },
      togglePlay: togglePlay,
      seekTo: seekTo,
      setChapter: function (index) { setChapter(index, { autoplay: false }); },
      setLanguage: setLanguage,
      setSpeed: setSpeed,
      setPdfPage: setPdfPage,
      getState: function () {
        return {
          lang: state.lang,
          chapterIndex: state.chapterIndex,
          chapterId: chapter().id || null,
          currentTime: audio.currentTime,
          duration: isFinite(audio.duration) ? audio.duration : null,
          speed: state.speed,
          pdfPage: state.pdfPage,
          pdfZoom: state.pdfZoom,
          privateMode: privateMode,
          rights_allow: rightsAllow,
          downloadVisible: !downloadLink.hidden
        };
      },
      destroy: function () {
        savePosition(true);
        state.destroyed = true;
        audio.pause();
        audio.removeAttribute('src');
        audio.load();
        document.removeEventListener('visibilitychange', onVisibilityChange);
        global.removeEventListener('beforeunload', onBeforeUnload);
        container.innerHTML = '';
      }
    };
  }

  function ensureNoindex() {
    var meta = document.querySelector('meta[name="robots"]');
    if (!meta) {
      meta = document.createElement('meta');
      meta.name = 'robots';
      document.head.appendChild(meta);
    }
    if (!/noindex/i.test(meta.content || '')) {
      meta.content = (meta.content ? meta.content + ', ' : '') + 'noindex, nofollow';
    }
  }

  /* Auto-init: <div data-bwpr data-bwpr-config="json-script-id"></div>
   * with <script type="application/json" id="json-script-id">{...}</script> */
  function autoInit() {
    var nodes = document.querySelectorAll('[data-bwpr]');
    Array.prototype.forEach.call(nodes, function (node) {
      var configId = node.getAttribute('data-bwpr-config');
      var script = configId && document.getElementById(configId);
      if (!script) return;
      try { init(node, JSON.parse(script.textContent)); }
      catch (err) { if (global.console) console.error(err); }
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', autoInit);
  } else {
    autoInit();
  }

  global.BioWorldPlayerReader = { init: init, version: VERSION };
})(window);
