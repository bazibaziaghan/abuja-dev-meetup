S = {}

S['css'] = r'''/* =============================================================
   Abuja Dev Meetup (concept) - site-wide accessibility CSS
   WHERE: Custom CSS panel (see build step 3).
   Squarespace runs this panel through a LESS compiler, so this
   file sticks to plain CSS. The schedule table's CSS lives in its
   own Code Block for that reason (it uses newer syntax).
   ============================================================= */

/* 1) FOCUS INDICATOR - WCAG 2.4.7 Focus Visible, 1.4.11 Non-text Contrast
   Two-tone ring: a 2px yellow band (#FFC845) right against the element,
   then a 3px near-black outline (#14171C) outside it.
   - On light sections the black ring touches the background: 17.96:1 / 15.82:1
   - On dark sections the yellow band does: 8.12:1 on #163A2B, 11.63:1 on #14171C
   - On green Accent buttons the yellow band gives 4.28:1
   So at least one band clears 3:1 whatever the section theme, and we
   don't depend on Squarespace's section-theme class names.
   !important is needed because template button styles set their own outline/box-shadow. */
:focus-visible {
  outline: 3px solid #14171C !important;
  outline-offset: 2px !important;
  box-shadow: 0 0 0 2px #FFC845 !important;
}

/* 2) LINKS IN BODY TEXT ARE UNDERLINED - WCAG 1.4.1 Use of Color
   The Accent green vs body text is only 2.72:1, so colour alone can't
   identify a link. Selector covers 7.1 text blocks; check it in DevTools. */
.sqs-html-content a,
.sqs-block-html a {
  text-decoration: underline !important;
  text-underline-offset: 0.15em;
  text-decoration-thickness: 0.08em;
}

/* 3) REDUCED MOTION - WCAG 2.3.3 (AAA) and good practice for 2.2.2
   Users who ask the OS for less motion get no animation at all.
   7.1 "Site Styles > Animations" hides elements and reveals them with
   classes like .preFade/.fadeIn, .preSlide/.slideIn, .preScale, .preClip,
   .preFlex. If we only killed the animation, elements could stay hidden
   (opacity 0), so we also force their end state.
   These class names come from 7.1's markup; confirm them in DevTools
   (Elements panel, search "pre") on your template. */
@media (prefers-reduced-motion: reduce) {
  *,
  *::before,
  *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    transition-delay: 0s !important;
    scroll-behavior: auto !important;
  }
  .preFade, .preSlide, .preScale, .preClip, .preFlex,
  [data-animation-role] {
    opacity: 1 !important;
    transform: none !important;
    clip-path: none !important;
  }
  html { scroll-behavior: auto !important; }
}

/* 4) TEXT SPACING SAFETY - WCAG 1.4.12
   Fixed heights on text containers clip text when users apply custom
   spacing. Fluid Engine sizes blocks by rows; this lets text grow. */
.sqs-html-content { overflow: visible !important; }
'''

S['header'] = r'''<!-- =============================================================
     Abuja Dev Meetup (concept) - HEADER Code Injection (site-wide)
     WHERE: Code Injection > Header (see build step 3)
     WHAT:  a "Skip to main content" link, shown only on keyboard focus.
     WHY a script and not a plain <a> here: the Header box is injected
     into <head>. A raw <a> in <head> is a parse error that makes the
     browser close <head> early and pull everything after it into
     <body>. So we create the link and insert it as the first child of
     <body> once the DOM is ready.
     ============================================================= -->
<style>
  /* Hidden above the viewport until it receives keyboard focus.
     transform keeps it focusable (display:none would not). */
  .adm-skip {
    position: fixed;
    top: 12px;
    left: 12px;
    z-index: 2147483647;            /* above the sticky header */
    padding: 12px 16px;
    background: #14171C;            /* white on #14171C = 17.96:1 */
    color: #FFFFFF !important;
    font-weight: 700;
    text-decoration: underline;
    border-radius: 4px;
    transform: translateY(-300%);
  }
  .adm-skip:focus-visible,
  .adm-skip:focus { transform: none; }

  /* The skip target gets tabindex="-1" so it can take focus; it is not
     a control, so it shouldn't draw a ring around the whole page. */
  main[tabindex="-1"]:focus,
  main[tabindex="-1"]:focus-visible {
    outline: none !important;
    box-shadow: none !important;
  }
</style>
<script>
document.addEventListener('DOMContentLoaded', function () {
  // 7.1 wraps page content in <main id="page">. Fall back to any <main>.
  var main = document.getElementById('page') || document.querySelector('main');
  if (!main) return;
  if (!main.id) main.id = 'adm-main';

  // Recent 7.1 templates may already print their own "Skip to Content"
  // link. Reuse it instead of adding a second one (two identical
  // links is noise for screen reader users).
  var skip = null;
  document.querySelectorAll('a[href^="#"]').forEach(function (a) {
    if (!skip && /skip/i.test(a.textContent)) skip = a;
  });
  if (!skip) {
    skip = document.createElement('a');
    skip.textContent = 'Skip to main content';
    document.body.insertBefore(skip, document.body.firstChild);
  }
  skip.classList.add('adm-skip');
  skip.setAttribute('href', '#' + main.id);

  // Move focus, not just scroll. Without this, some browsers scroll to
  // the target but the next Tab goes back to the header.
  skip.addEventListener('click', function (e) {
    var target = document.getElementById(main.id) || document.querySelector('main');
    if (!target) return;
    e.preventDefault();
    if (!target.hasAttribute('tabindex')) target.setAttribute('tabindex', '-1');
    target.focus();
    target.scrollIntoView();
  });
});
</script>'''

S['footer'] = r'''<!-- =============================================================
     Abuja Dev Meetup (concept) - FOOTER Code Injection (site-wide)
     WHERE: Code Injection > Footer (see build step 3)
     WHAT:
       1. Icon-only social links get an aria-label from their href domain;
          their SVGs get aria-hidden="true" + focusable="false".
       2. YouTube/Vimeo iframes get a descriptive title attribute.
       3. Form fields get autocomplete tokens (WCAG 1.3.5).
     HOW IT SURVIVES PAGE CHANGES: a MutationObserver re-runs the fixes
     whenever nodes are added. See the explanation on the build page.
     All fixes are idempotent (marked with data-adm-* attributes), so
     re-running them is cheap and safe.
     ============================================================= -->
<script>
(function () {
  'use strict';

  /* ---------- CONFIG: edit these ---------- */
  var ORG = 'Abuja Dev Meetup';

  // Domain -> readable service name.
  var SOCIAL_NAMES = {
    'x.com': 'X', 'twitter.com': 'X', 'linkedin.com': 'LinkedIn',
    'github.com': 'GitHub', 'instagram.com': 'Instagram',
    'youtube.com': 'YouTube', 'facebook.com': 'Facebook',
    'meetup.com': 'Meetup', 'discord.gg': 'Discord', 'discord.com': 'Discord',
    'tiktok.com': 'TikTok', 'mastodon.social': 'Mastodon', 'threads.net': 'Threads'
  };

  // YouTube video ID -> iframe title. The ID is the 11 characters after
  // "watch?v=" or "youtu.be/" in your video URL.
  var VIDEO_TITLES = {
    'REPLACE_ID_1': 'Video: Accessible forms without a framework, talk by Chiamaka Obi',
    'REPLACE_ID_2': 'Video: Offline-first apps for low-bandwidth users, talk by Ifeoluwa Adeyemi'
  };

  // Label text -> autocomplete token. First match wins, so specific
  // patterns ("first name") come before general ones ("name").
  var AUTOCOMPLETE_RULES = [
    [/first\s*name|given\s*name/i, 'given-name'],
    [/last\s*name|surname|family\s*name/i, 'family-name'],
    [/^\s*(full\s*)?name\b/i, 'name'],
    [/e-?mail/i, 'email'],
    [/phone|mobile|telephone/i, 'tel'],
    [/company|organi[sz]ation|employer/i, 'organization'],
    [/job\s*title/i, 'organization-title']
  ];
  /* ---------- end config ---------- */

  function hostOf(href) {
    try { return new URL(href, location.href).hostname.replace(/^www\./, ''); }
    catch (e) { return ''; }
  }

  function serviceName(host) {
    for (var d in SOCIAL_NAMES) {
      if (host === d || host.slice(-(d.length + 1)) === '.' + d) return SOCIAL_NAMES[d];
    }
    return host; // unknown domain: the domain itself is still better than nothing
  }

  // Text a screen reader would get from the link's content, ignoring SVGs
  // and images with empty alt.
  function textContentOf(a) {
    var c = a.cloneNode(true);
    c.querySelectorAll('svg, img[alt=""], img:not([alt])').forEach(function (n) { n.remove(); });
    var imgAlt = '';
    c.querySelectorAll('img[alt]').forEach(function (i) { imgAlt += i.alt; });
    return (c.textContent + imgAlt).trim();
  }

  /* 1. Icon-only social links */
  function fixSocialLinks() {
    document.querySelectorAll('a[href]:not([data-adm-social])').forEach(function (a) {
      if (!a.querySelector('svg, img')) return;            // not an icon link
      if (textContentOf(a)) return;                         // already has text
      var host = hostOf(a.href);
      if (!host || host === location.hostname) return;      // only external links

      var existing = (a.getAttribute('aria-label') || '').trim();
      if (!existing) {
        var label = ORG + ' on ' + serviceName(host);
        if (a.target === '_blank') label += ' (opens in a new tab)';
        a.setAttribute('aria-label', label);
      }
      // Hide the icon itself so it isn't announced as "image" or read twice.
      a.querySelectorAll('svg').forEach(function (s) {
        s.setAttribute('aria-hidden', 'true');
        s.setAttribute('focusable', 'false');               // old IE/Edge tab stop
      });
      a.setAttribute('data-adm-social', '1');
    });
  }

  /* 2. Video iframe titles - WCAG 4.1.2 Name, Role, Value (frames need a name) */
  var GENERIC_TITLE = /^(youtube( video player)?|vimeo|video|embedded content)?$/i;
  function fixVideoFrames() {
    document.querySelectorAll('iframe:not([data-adm-title])').forEach(function (f) {
      var src = f.getAttribute('src') || f.getAttribute('data-src') || '';
      if (!/youtube(-nocookie)?\.com|youtu\.be|vimeo\.com/i.test(src)) return; // not loaded yet, or not a video
      var m = src.match(/(?:embed\/|v=|youtu\.be\/)([\w-]{11})/);
      var mapped = m && VIDEO_TITLES[m[1]];
      var current = (f.getAttribute('title') || '').trim();
      if (mapped) {
        f.setAttribute('title', mapped);
      } else if (GENERIC_TITLE.test(current)) {
        f.setAttribute('title', 'Embedded video' + (current ? ' (' + current + ')' : ''));
      } else if (!/^video:/i.test(current)) {
        f.setAttribute('title', 'Video: ' + current);       // oEmbed title, made explicit
      }
      f.setAttribute('data-adm-title', '1');
    });
  }

  /* 3. Autocomplete tokens - WCAG 1.3.5 Identify Input Purpose */
  function labelOf(el) {
    if (el.labels && el.labels.length) return el.labels[0].textContent;
    var ids = el.getAttribute('aria-labelledby');
    if (ids) {
      return ids.split(/\s+/).map(function (id) {
        var n = document.getElementById(id); return n ? n.textContent : '';
      }).join(' ');
    }
    return el.getAttribute('aria-label') || el.getAttribute('placeholder') || el.name || '';
  }
  function fixAutocomplete() {
    document.querySelectorAll('form input:not([data-adm-ac]), form textarea:not([data-adm-ac])').forEach(function (el) {
      el.setAttribute('data-adm-ac', '1');
      var ac = el.getAttribute('autocomplete');
      if (ac && ac !== 'off' && ac !== 'on') return;        // respect a real token already set
      if (/^(hidden|checkbox|radio|submit|button|file|range|color)$/i.test(el.type)) return;
      if (el.type === 'email') { el.setAttribute('autocomplete', 'email'); return; }
      if (el.type === 'tel')   { el.setAttribute('autocomplete', 'tel');   return; }
      var text = labelOf(el);
      for (var i = 0; i < AUTOCOMPLETE_RULES.length; i++) {
        if (AUTOCOMPLETE_RULES[i][0].test(text)) {
          el.setAttribute('autocomplete', AUTOCOMPLETE_RULES[i][1]);
          return;
        }
      }
    });
  }

  function runAll() {
    fixSocialLinks();
    fixVideoFrames();
    fixAutocomplete();
  }

  // Batch bursts of DOM changes into one pass per animation frame.
  var queued = false;
  function schedule() {
    if (queued) return;
    queued = true;
    requestAnimationFrame(function () { queued = false; runAll(); });
  }

  runAll();
  var admObserver = new MutationObserver(schedule);
  admObserver.observe(document.body, {
    childList: true,          // new blocks, lazy-loaded iframes, swapped page content
    subtree: true,
    attributes: true,
    attributeFilter: ['src']  // lazy iframes that get src set later
  });
  // Back/forward cache restores don't fire DOMContentLoaded.
  window.addEventListener('pageshow', runAll);
})();
</script>'''

S['schedule'] = r'''<!-- =============================================================
     Meetup #12 agenda - paste into a Code Block on /schedule
     Code Block settings: Display Source OFF (so it renders as HTML).
     WCAG: 1.3.1 Info and Relationships, 1.4.10 Reflow.
     Explicit ARIA roles on the table parts: when CSS changes a table's
     display value, some browsers (WebKit and Chromium historically)
     drop its table semantics. Restating the roles keeps the header
     associations for screen readers in the stacked-card layout.
     ============================================================= -->
<style>
  .adm-schedule { width: 100%; border-collapse: collapse; font-size: 1rem; line-height: 1.5; }
  .adm-schedule caption { text-align: left; font-weight: 700; font-size: 1.2rem; padding: 0 0 12px; }
  .adm-schedule th,
  .adm-schedule td { text-align: left; vertical-align: top; padding: 12px; border-bottom: 1px solid currentColor; }
  .adm-schedule thead th { border-bottom-width: 2px; }
  .adm-schedule time,
  .adm-schedule .adm-nowrap { white-space: nowrap; }

  /* Under 600px: each row becomes a card. No horizontal scrolling. */
  @media (max-width: 599.98px) {
    .adm-schedule,
    .adm-schedule caption,
    .adm-schedule tbody,
    .adm-schedule tr,
    .adm-schedule th,
    .adm-schedule td { display: block; }

    /* Visually hidden, NOT display:none: the column headers must stay
       in the accessibility tree so cells keep their header association. */
    .adm-schedule thead {
      position: absolute; width: 1px; height: 1px; overflow: hidden;
      clip: rect(0 0 0 0); clip-path: inset(50%); white-space: nowrap;
    }
    .adm-schedule tr { border: 1px solid currentColor; border-radius: 6px; padding: 8px 14px; margin: 0 0 14px; }
    .adm-schedule th[scope="row"] { padding: 6px 0 8px; font-size: 1.1rem; }
    .adm-schedule td { border: 0; padding: 3px 0; }

    /* Visible label for sighted users. The "/ ''" form gives the generated
       text an empty alternative so screen readers don't read the header
       twice; browsers that don't support it keep the line above. */
    .adm-schedule td::before { content: attr(data-label) ": "; font-weight: 700; }
    .adm-schedule td::before { content: attr(data-label) ": " / ""; }
  }
</style>

<table class="adm-schedule" role="table">
  <caption>Agenda for Meetup #12, Saturday 16 January 2027, 10:00 to 14:00 West Africa Time (concept event)</caption>
  <thead role="rowgroup">
    <tr role="row">
      <th role="columnheader" scope="col">Session</th>
      <th role="columnheader" scope="col">Time</th>
      <th role="columnheader" scope="col">Speaker</th>
      <th role="columnheader" scope="col">Room</th>
    </tr>
  </thead>
  <tbody role="rowgroup">
    <tr role="row">
      <th role="rowheader" scope="row">Arrival, check-in and coffee</th>
      <td role="cell" data-label="Time"><time datetime="2027-01-16T10:00+01:00">10:00</time> to <time datetime="2027-01-16T10:30+01:00">10:30</time></td>
      <td role="cell" data-label="Speaker">Organising team</td>
      <td role="cell" data-label="Room">Lobby</td>
    </tr>
    <tr role="row">
      <th role="rowheader" scope="row">Welcome and community notes</th>
      <td role="cell" data-label="Time"><time datetime="2027-01-16T10:30+01:00">10:30</time> to <time datetime="2027-01-16T10:40+01:00">10:40</time></td>
      <td role="cell" data-label="Speaker">Organising team</td>
      <td role="cell" data-label="Room">Main hall</td>
    </tr>
    <tr role="row">
      <th role="rowheader" scope="row">Talk: Accessible forms without a framework</th>
      <td role="cell" data-label="Time"><time datetime="2027-01-16T10:40+01:00">10:40</time> to <time datetime="2027-01-16T11:20+01:00">11:20</time></td>
      <td role="cell" data-label="Speaker">Chiamaka Obi</td>
      <td role="cell" data-label="Room">Main hall</td>
    </tr>
    <tr role="row">
      <th role="rowheader" scope="row">Break</th>
      <td role="cell" data-label="Time"><time datetime="2027-01-16T11:20+01:00">11:20</time> to <time datetime="2027-01-16T11:35+01:00">11:35</time></td>
      <td role="cell" data-label="Speaker">None</td>
      <td role="cell" data-label="Room">Lobby</td>
    </tr>
    <tr role="row">
      <th role="rowheader" scope="row">Talk: Offline-first apps for low-bandwidth users</th>
      <td role="cell" data-label="Time"><time datetime="2027-01-16T11:35+01:00">11:35</time> to <time datetime="2027-01-16T12:15+01:00">12:15</time></td>
      <td role="cell" data-label="Speaker">Ifeoluwa Adeyemi</td>
      <td role="cell" data-label="Room">Main hall</td>
    </tr>
    <tr role="row">
      <th role="rowheader" scope="row">Lightning talk: CI pipelines on a tight budget</th>
      <td role="cell" data-label="Time"><time datetime="2027-01-16T12:15+01:00">12:15</time> to <time datetime="2027-01-16T12:30+01:00">12:30</time></td>
      <td role="cell" data-label="Speaker">Musa Danjuma</td>
      <td role="cell" data-label="Room">Main hall</td>
    </tr>
    <tr role="row">
      <th role="rowheader" scope="row">Lightning talk: Testing screen reader support in Hausa and Yoruba</th>
      <td role="cell" data-label="Time"><time datetime="2027-01-16T12:30+01:00">12:30</time> to <time datetime="2027-01-16T12:45+01:00">12:45</time></td>
      <td role="cell" data-label="Speaker">Hauwa Bello</td>
      <td role="cell" data-label="Room">Main hall</td>
    </tr>
    <tr role="row">
      <th role="rowheader" scope="row">Lunch and networking</th>
      <td role="cell" data-label="Time"><time datetime="2027-01-16T12:45+01:00">12:45</time> to <time datetime="2027-01-16T13:30+01:00">13:30</time></td>
      <td role="cell" data-label="Speaker">None</td>
      <td role="cell" data-label="Room">Courtyard</td>
    </tr>
    <tr role="row">
      <th role="rowheader" scope="row">Open Q&amp;A with all speakers, then close</th>
      <td role="cell" data-label="Time"><time datetime="2027-01-16T13:30+01:00">13:30</time> to <time datetime="2027-01-16T14:00+01:00">14:00</time></td>
      <td role="cell" data-label="Speaker">All speakers</td>
      <td role="cell" data-label="Room">Main hall</td>
    </tr>
  </tbody>
</table>'''

S['jsonld'] = r'''<!-- Event structured data for the NEXT meetup (#12).
     WHERE: Home page > Page settings (gear) > Advanced > Page Header Code Injection.
     JSON allows no comments, so all notes live out here.
     Replace YOUR-SITE with your site's domain before saving.
     Remove "image" if you have no event image yet (it's recommended, not required). -->
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "Event",
  "name": "Abuja Dev Meetup #12: Building for every user (concept event)",
  "description": "Concept event created for a web accessibility portfolio project. Not a real event. A free monthly meetup for developers in Abuja with two talks, two lightning talks and an open Q&A.",
  "startDate": "2027-01-16T10:00:00+01:00",
  "endDate": "2027-01-16T14:00:00+01:00",
  "eventStatus": "https://schema.org/EventScheduled",
  "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
  "isAccessibleForFree": true,
  "inLanguage": "en-NG",
  "location": {
    "@type": "Place",
    "name": "The Lattice Hall (fictional venue)",
    "address": {
      "@type": "PostalAddress",
      "streetAddress": "Wuse II",
      "addressLocality": "Abuja",
      "addressRegion": "Federal Capital Territory",
      "addressCountry": "NG"
    }
  },
  "image": ["https://YOUR-SITE/s/meetup-12.jpg"],
  "organizer": {
    "@type": "Organization",
    "name": "Abuja Dev Meetup (concept)",
    "url": "https://YOUR-SITE/"
  },
  "performer": [
    { "@type": "Person", "name": "Chiamaka Obi" },
    { "@type": "Person", "name": "Ifeoluwa Adeyemi" },
    { "@type": "Person", "name": "Musa Danjuma" },
    { "@type": "Person", "name": "Hauwa Bello" }
  ],
  "offers": {
    "@type": "Offer",
    "price": "0",
    "priceCurrency": "NGN",
    "availability": "https://schema.org/InStock",
    "validFrom": "2026-12-01T00:00:00+01:00",
    "url": "https://YOUR-SITE/register"
  }
}
</script>'''
