import html, re, pathlib
here = pathlib.Path(__file__).parent
exec((here / 'snippets.py').read_text(encoding='utf-8'))

S['case'] = '''# Abuja Dev Meetup: accessible Squarespace build (case study)

**Role:** Designer and builder (solo) · **Platform:** Squarespace 7.1, Fluid Engine
**Target:** WCAG 2.2 AA · **Live site:** ________ · **Dates:** ________
**Note:** Concept project. The organisation, events and speakers are fictional.

## Summary (3 sentences)
- Goal: ________
- Approach: ________
- Result: ________

## Scores (fill with your real numbers; record the median of 3 Lighthouse runs)
| Page | Lighthouse a11y before | after | axe issues before | after |
|------|------|------|------|------|
| Home | __ | __ | __ | __ |
| Events | __ | __ | __ | __ |
| Schedule | __ | __ | __ | __ |
| Talks | __ | __ | __ | __ |
| Speakers | __ | __ | __ | __ |
| Register | __ | __ | __ | __ |
| Code of Conduct | __ | __ | __ | __ |

"Before" = template defaults with content added, before any custom code.
Tool versions: Lighthouse __ · axe DevTools __ · NVDA __ / Firefox __ · iOS __

## Issues found and fixed
| # | Issue (what a user experienced) | WCAG criterion | How found | Fix | Verified with |
|---|------|------|------|------|------|
| 1 | ________ | ________ | ________ | ________ | ________ |
| 2 | ________ | ________ | ________ | ________ | ________ |
| 3 | ________ | ________ | ________ | ________ | ________ |
| 4 | ________ | ________ | ________ | ________ | ________ |
| 5 | ________ | ________ | ________ | ________ | ________ |

## What Squarespace wouldn't let me fix
| Issue | WCAG criterion | Why it can't be fixed (platform limit) | Workaround or mitigation | Impact on users |
|------|------|------|------|------|
| ________ | ________ | ________ | ________ | ________ |
| ________ | ________ | ________ | ________ | ________ |

## Screen reader findings
- NVDA + Firefox: ________
- VoiceOver + iOS Safari: ________

## Before / after evidence
- Screenshot or recording 1: ________ (before) → ________ (after)
- Screenshot or recording 2: ________ (before) → ________ (after)

## What I'd do next
- ________
- ________
'''

t = (here / 'template.html').read_text(encoding='utf-8')
t = t.replace('%%live_schedule%%', S['schedule'])
for k, v in S.items():
    t = t.replace('%%' + k + '%%', html.escape(v, quote=False))
assert '%%' not in t, re.findall(r'%%\w+%%', t)
(here / 'index.html').write_text(t, encoding='utf-8')
print(len(t))
