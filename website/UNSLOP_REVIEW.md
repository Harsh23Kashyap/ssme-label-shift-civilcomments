# Unslop review

Method: the signs list in Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e). Screens looked at as images: qa/screenshots/desktop-home.png and qa/screenshots/phone-text-250.png (top section), from the first passing QA run.

## Direction

- Product: a study page that shows how well SSME estimates several toxicity classifiers' accuracy when the unlabeled pool is toxic more often, with a bench for any of the 60 evaluation splits.
- Character: exact, quiet, a little bookish.
- World: a moderation queue printed on plain office paper, marked with a red-violet pen.
- Moment: the error-thread chart in the bench.
- Signature: the error thread, a line from the truth notch to each estimate.

## Signs checked

- Surfaces and color: no gradients, glows, blobs or glass. One accent, used for SSME marks, the finding rule, the primary button and focus. No sign found.
- Type: headings at weight 500, no uppercase tracked labels, no italics for emphasis. Found: Big Caslon set old-style figures in headings, so "60" read like "6o" in "Result on 60 sealed evaluation splits". Fixed with lining figures on headings and summaries.
- Icons: none used apart from the four chart marks in the legend, which match the chart. No emoji.
- Spacing: 4px steps throughout; sibling sheets share one padding. No sign found.
- Copy: found a headline of 22 words. Shortened to a direct question naming the method, the classifiers and the shift. No exclamation marks or hype words.
- Components: one chart, two series styles plus a reference; no stat cards with sparklines; no badges.
- Landing and hero: one primary action on the first screen, text on calm space beside the saved split ledger. No sign found.
- Visuals: no stock imagery. The only visual is the measured chart.
- Motion: one user-started walk-through, finite, pausable, stopped on hidden tabs, replaced by a full list under reduced motion. No sign found.
- Template look: warm grey ramp and a book face for headings, not a grey page with Inter. No sign found.

## Result

Two signs fixed (old-style figures in headings, long headline), then QA was rerun on the fixed build.
