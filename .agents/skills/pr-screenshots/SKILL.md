---
name: pr-screenshots
description: Capture screenshots of the running EarthPrints app for a pull request and host them so the PR description can show them. Use for every pull request that changes anything a user can see, when asked for screenshots, or when a PR description needs images.
---

# PR screenshots

`scripts/pr-screenshots.mjs` takes a short JSON list of views, drives the running app to each one and saves a PNG per view at 1440×900 (2x) or phone width (390 px, 3x). It skips the guided tour and hides the Next.js dev badge.

## 1. Decide the views

Show what changed, not the whole app. For each change: the new state, and the old state or the default next to it if the difference is the point. Add a phone view when layout changed, and a view of each error or disabled state the change adds.

## 2. Write the spec and capture

```json
[
  { "name": "difference-monthly", "point": "51, 10.5",
    "clicks": ["Data#2", "shift+2016", "Fingerprint", "Difference"] },
  { "name": "power-daily", "store": "https://…/power_merra2_daily.zarr", "variable": "T2M",
    "clicks": ["Fingerprint"] },
  { "name": "phone", "point": "51, 10.5", "phone": true }
]
```

```bash
npm run dev                                  # in another terminal
node scripts/pr-screenshots.mjs shots.json /tmp/pr-NNN
```

- `clicks` are accessible names of buttons, tabs, radios or menu items, in order, falling back to visible text.
- `"shift+2016"` Shift-clicks (year ranges). Year buttons are named by the full year.
- `"Data#2"` takes the second element with that name: the toolbar has a "Data" panel button and an expanded "Data" view button.
- The script prints page errors per shot and exits 1 if there were any.

Open every PNG and look at it before using it. A shot of a loading spinner or an error you did not mean to show is worse than none.

## 3. Host them

Images must not land in the PR's own diff. Push them to an orphan branch named after the PR, then link the raw URLs:

```bash
git switch --orphan pr-NNN-screenshots
cp /tmp/pr-NNN/*.png . && git add *.png && git commit -m "Screenshots for PR #NNN"
git push -u origin pr-NNN-screenshots
git switch -                                     # back to your branch
```

`https://raw.githubusercontent.com/EarthyScience/EarthPrints/pr-NNN-screenshots/<name>.png`, shown with `<img src="…" width="640">` (phone shots `width="220"`). Keep the branch until the PR is merged and nobody needs the description; deleting it breaks the images.

Do not upload screenshots to gists or other outside services.
