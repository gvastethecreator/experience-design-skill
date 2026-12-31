# The journey page

Write the text in the reader's language. The words before a colon and the states stay in English: the page translates them (English and Spanish).

````text
---
title: Saving a constellation in a fictional sky atlas
lang: en
---

Keep the drawing and offer a **new name in place** when a label is taken.

# path Today
## Draws a constellation | ok
Seen: browser mock atlas editor
```sketch
~ Five stars
> Silver Kite
[Save]
```
## Finds a duplicate name | stuck
The editor closes before the artist can rename the drawing.
Seen: browser mock atlas alert
```sketch
! Silver Kite already exists
[Back]
```
## Returns to a blank sky | lost
Seen: browser mock atlas after Back

# path With the change
## Picks another name | slow
The stars stay connected.
```sketch
! Silver Kite already exists
- Drawing | 5 stars
+ > Silver Kite II
+ [Save as new] [Keep editing]
```
## Saves both drawings | ok

# test
Question: Can artists save a second drawing without losing the first?
Who: Artists who enter a name already in the atlas.
Better: Both drawings survive | not counted | 90%
Worse: Artists discard the new drawing | 5%
Intent: Keep editing distinguishes unfinished drawings from abandoned ones.
How: Count name conflicts, saves and discards without storing drawings or labels.
````

The text before the first part is the decision: one or two sentences, with the change in bold.

**`# path Name`** has up to seven moments, `## Name | state`. The state is `ok`, `slow` (costs effort), `stuck` or `lost` (they give up or lose their work). A line falls where the path breaks, so the state is what you can defend, not a mood. Draw a sketch in the moments that matter; leave the others short.

**`# states Name`** has one `## Name | state` for each case, with `done`, `missing` or `unknown`. What is missing goes first.

**`# test`**: `Better` and `Worse` are written "what is counted | goal or limit". Put today's count in the middle, as `3/12` or `not counted`. `Question`, `Who`, `Intent`, `How` and `Cases` are one or two sentences. `Cases` says how often the moment happens. The reader types the results; the page says keep, fix, go back or not enough cases, and how many it takes at least.

Under each moment or state: one short sentence, then `Seen: code|browser|person|data where`, or `Guess: what you suppose`.

## Sketches

Up to eight short lines. Show the part of the screen where it happens.

| You write | It draws |
|---|---|
| `# Title` | A heading |
| `> typed text`, or `>` alone | A field, full or empty |
| `- Name \| value` | A row |
| `[Save] [Cancel]` | Buttons |
| `! message` | An error or warning |
| `~ photo` | A picture |
| `60% Uploading` | A bar |
| `+ ` before any of them | What the change adds, in colour |
| Anything else | Text |
