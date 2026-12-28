---
name: site-change
description: Change how a website looks or works, and prove it with pictures. Runs the project's own visual comparison, link and accessibility checks, looks at the result at phone, tablet and desktop widths, and opens a pull request in plain language. Use when the user asks to change, fix or restyle something on a website - text, colors, photos, layout, menus, forms, "this looks wrong on my phone" - or asks for before and after pictures of a site change.
metadata:
  author: FlavioAmurrioCS
  license: MIT
  compatibility: opencode, claude-code
  tags: [website, frontend, visual, accessibility, pull-request]
---

# Site Change

For an owner who is **not a front-end developer**. They judge the result by
looking at it, so every change ends with something to look at and a summary
without jargon.

This skill holds the procedure. The project holds the commands.

## 1. Find the project's commands

Read `AGENTS.md`, `README.md` and the `package.json` scripts. Find the command
for each of these, and note the ones that are missing:

| Need | In a project like `desi` |
|---|---|
| Dev server | `vp dev` |
| Build | `vp run build` |
| Format, lint and types | `vp check` |
| Visual comparison | `vp run compare` |
| Links and buttons | `vp run check-links` |
| Accessibility | `vp run check-accessibility` |

If one is missing, do that step by hand in a browser and say so in the summary.
Don't add new tooling to the project as part of a visual change.

Then check whether you can publish from here:

```bash
gh auth status && git push --dry-run origin HEAD
```

If either fails, as in a sandbox, do everything up to step 6 and finish with
**Without GitHub access** below. Don't look for a way around the block.

## 2. Start

1. Create a branch from an up-to-date default branch. Leave uncommitted work
   that you didn't make alone.
2. Look at the page **before** changing it, at all three widths. When the
   request is about something measurable, such as contrast or size, measure it
   now, so you can compare later.
3. Start the dev server in the background and **send the user its address now**,
   in a message of its own, so they can watch. Do this even for a small change.

## 3. Change

First find out **which pages share what you are about to change**. A size, color
or spacing variable usually affects the whole site. Every page it touches is
part of this change, even if the user named only one.

Make the smallest change that does what was asked. Problems you notice on the
way get mentioned or become an issue. They don't join this change.

## 4. Check

Build first. Then run the comparison, link and accessibility checks. Run them at
the same time only if none of them rebuilds the folder that another one reads.

A failing check is fixed or reported, never skipped.

## 5. Look at the pictures

**Open the images and look at them.** A passing check doesn't mean that it looks
right: a change can meet every contrast rule and still look like a smudge.

- Look at phone (390 px), tablet (768 px) and desktop (1280 px).
- Check **every affected page** at 320 and 360 px too, unless a project check
  already does. Nothing may scroll sideways or be cut off. Small phones are where
  larger text or wider boxes break first.
- Open what is normally closed: the menu, dialogs, and the form after sending.
- Go through **every** view that the comparison lists as changed, and write down
  what is different in one line each. Compare the layout, not only the thing you
  changed: columns that became rows, fields that no longer fill the width, text
  that wraps, new gaps. You need this list for the pull request.
- If you can't say why a view changed, or it looks worse, it is a bug. Fix it or
  raise it.
- If a view that should have changed is not listed, find out why.
- When a picture disagrees with what you were about to claim, the picture is
  right.

If it looks wrong, go back to step 3. Show the user only a result that you would
defend. Stop the dev server when you are done.

### When something moves

If the change opens, moves or reacts, record it with `scripts/record.mjs` from
this skill. Run it from the project folder:

```bash
node <skill>/scripts/record.mjs http://localhost:5173/ menu.webm \
  --size phone --click "Toggle navigation" --click "Contact Us"
```

`--click` takes the text or the accessible name of a button or link. If the
browser reports that ffmpeg is missing, run
`npx playwright-core install ffmpeg` once. Open the video before you use it.

## 6. Commit

Follow the project's rules for commit messages and hooks. Never skip hooks.

## 7. Open the pull request

Use the project's pull request template. If it has none, use **What and why**
and **Testing**. Write for the owner:

- First sentence: what a visitor will notice.
- A before and after table for the one to three views that matter most. The full
  report has the rest.
- Side effects: every other change from your list in step 5, such as a form that
  now has one column. Group views that changed in the same way. Never leave one
  out because it seems minor.
- What you tested, and plainly what you did not.
- Leave any "what you checked yourself" line for the owner to fill in.

Before and after pictures are the ones the comparison wrote, such as
`compare-report/images/<view>-before.png` and `<view>-after.png`. Reference local files in the body and attach the same
paths. `gh` uploads them and rewrites the references:

```markdown
| Before | After |
|---|---|
| ![Menu before](./before.png) | ![Menu after](./after.png) |
```

```bash
gh pr create --title "..." --body-file pr.md \
  --attach ./before.png --attach ./after.png --attach ./menu.webm
```

Uploaded pictures are as visible as the repository. Check that they show no
private data.

Wait for the checks. If the project publishes a preview for each pull request,
open it and confirm that the change is there.

**Never merge.** That is the owner's decision.

### Review comments

When the user asks you to address a review, read every comment. Check each claim
yourself, since a reviewer can be wrong about the cause. Fix them in the same
pull request, repeat steps 4 and 5, and update the description and pictures.
Then reply to each comment with what you changed, or why you did not.

## 8. Tell the user

Keep it short, in this order:

1. The link to the pull request, and the preview link to open on their phone.
2. What changed, in words they would use with a client.
3. What you tested, and what still needs their eye.
4. At most one question, when a matter of taste is theirs to decide.

Say "the menu button", not "the navbar toggler".

## Without GitHub access

Finish with a commit, and put the rest where the user can pick it up:

```bash
out=.site-change/$(git branch --show-current)
mkdir -p "$out"
grep -qxF '.site-change/' "$(git rev-parse --git-path info/exclude)" ||
  echo '.site-change/' >> "$(git rev-parse --git-path info/exclude)"
```

Save the pull request text as `pr.md` and the chosen pictures and videos next to
it. Then give the user these commands to run on their own machine, with the real
branch, title and file names filled in:

```bash
git push -u origin <branch>
cd .site-change/<branch>
gh pr create --head <branch> --title "<title>" --body-file pr.md \
  --attach ./before.png --attach ./after.png
```

Say plainly that nothing has been pushed yet.

## Related skills

- `session-handoff` - when the work continues in another tool
