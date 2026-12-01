# UI spec: SSME under label shift

## Audience and job

A reader from Emma Pierson's group, or anyone who knows model evaluation, who has two minutes. The page has one job: show what the paper measured (estimating several classifiers' accuracy from a few labels plus many unlabeled scores), what we added (the unlabeled pool has a different positive rate), and let the reader open any of the 60 evaluation splits, see each classifier's true accuracy beside the three estimates, compare two splits and export the split as a file a bundled checker accepts.

## Research object

The thing being measured is an accuracy estimate for each of 7 toxicity classifiers on one split. The page draws it literally: a row per classifier on an accuracy scale, the true reweighted accuracy as a short upright notch, and each estimator as a mark joined to the notch by a thin thread whose length is that estimator's error. Short threads mean a good estimator. This is the error thread, and it is the one measured chart.

## Type pairing

- Headings and the large figures: Big Caslon, falling back to Georgia and serif. A book face with high contrast suits a paper about measurement, and it is used only at heading sizes.
- Text and labels: Avenir, falling back to Avenir Next, then the system sans.
- Split ids, classifier names and numbers in tables: Menlo, falling back to ui-monospace, with tabular figures.

## Palette with contrast

Neutrals are a warm grey ramp, like a moderation queue printed on plain office paper. The accent is a red-violet moderation marker, #a01184 (claimed in the design registry), used only for SSME's marks and threads, the selected split and focus rings.

Light: page #f5f4f2, sheet #ffffff, ink #24211f (16.0:1 on sheet), muted #5d5852 (7.04:1), BBSE mark #7a6e62 (4.96:1), accent #a01184 (7.22:1 on sheet, 6.57:1 on page), hairline rules #cfcac3 (decorative only).

Dark: page #1b1a19, sheet #252321, ink #edebe7, muted #b5afa7, BBSE mark #a89c8f, accent #ee7bc7, hairline #4a4540.

Every text and line pair is declared in palette.json and checked by `prt contrast`.

## Spacing

4px grid. Steps 4, 8, 12, 16, 24, 32, 48, 64. Sheet padding 24 (16 on phones), gap between sections 48, heading margin 48 above and 8 below. Reading measure 68ch.

## Layout archetype

Moderation sheet. First screen: question, what the paper showed, our finding with its denominator and the control result on the left; on the right, one saved split (split 100) as a short ledger, plus one action that opens it in the bench. Below that, the paper half beside our half, each under a heading that names its setting (no shift, 50 splits, paper; shifted pool at 0.30, 60 splits, ours). Then the split bench, full width: a split list, the evidence sheet with the error-thread chart and a per-classifier table, a compare picker for a second split, a classifier walk-through and an export button. Then closed disclosures: reproduction, methods and limits, evidence, sources and licenses.

## Signature visualisation

Error threads: 7 rows, accuracy scale per split, ink notch for truth, filled red-violet dot for SSME, hollow grey square for BBSE, hollow ink ring for labeled alone, a thread from the notch to each mark. A legend uses the same marks. The chart sits inside a named scroll region so large text never forces sideways page scroll.

## Control states

Buttons and the split list: idle (sheet, hairline border), hover (page tint, hover-capable pointers only), focus (3px accent outline, 2px offset), pressed or selected (accent left rule and aria-pressed or aria-current), disabled (muted text, not used for core controls). Loading: status line with aria-busy. Error: explained message and Retry.

## Motion

One finite, user-started walk-through: it steps through the 7 classifiers on the selected split, one row highlighted per 1.2 s, and stops after the last. Pause and Reset sit beside Play. It pauses when the tab is hidden. Under reduced motion the Play button is hidden and every row stays highlighted with its explanation listed in full.

## Copy tone

Plain and specific. Every number has its denominator. Each claim sits under a heading that names its own setting. No hype, no exclamation marks, no dashes as punctuation.

## References used

1. Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), signs list: decided one accent used in two places only, no uppercase tracked labels, no card kit.
2. The paper's own figures of estimated against true metric per model (arXiv 2501.11866v3): decided to draw per-classifier estimates against truth rather than only an MAE bar.
3. Cleveland dot plots: decided dots on a shared scale with thin connectors instead of bars, since error is a distance.
4. The /ui skill's color rule: decided a warm grey ramp with one muted ink accent and no gradients.
