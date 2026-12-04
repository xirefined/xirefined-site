# xirefined site

The website for the xirefined addons for FINAL FANTASY XI: what each addon does, how to install it, its docs,
xihdui's before-and-after pictures, and help.

The page is one file, `site/index.html`, with no build step. It reads each addon's README, docs and releases from
GitHub when it loads, so it stays current without being rebuilt. `site/snapshot.json` is a copy of what it reads,
used when GitHub can't be reached (and for previews).

## Layout

| Folder | What's in it |
|---|---|
| `site/` | What gets published: `index.html`, `snapshot.json`, the pictures in `art/`, the fonts in `fonts/` |
| `site/art/cmp/` | xihdui's before-and-after pairs: the game's picture (`-orig`) beside xihdui's, with `index.json` listing them |
| `site/art/nav/` | the menu's icons |
| `site/fonts/` | Source Sans 3, JetBrains Mono and TeX Gyre Heros, served from the site, each with its licence |
| `tools/` | the scripts that make the pictures and the snapshot from the addon repos |

## Previewing

Serve the `site` folder and open it, for example:

```
python -m http.server 8000 --directory site
```

## Updating the pictures and the snapshot

The scripts in `tools/` read the addon repos (xihdui's built files among them), which they expect beside this one,
in the same parent folder (or in the folder `XIREFINED_ROOT` names). `fontcmp.py` also reads the game: set
`XIREFINED_GAME` to its folder. Each script says what it does at its top.

- `python tools/snap.py`: retakes `site/snapshot.json` from the addon repos' main branches.
- `python tools/cmpart2.py`, then `python tools/cmpart.py`: remake the before-and-after pairs in `site/art/cmp`.
  `cmporig.py`, `cmpalpha.py`, `cmpsize.py` and `fontcmp.py` adjust them; `cmpaudit.py` and `reviewsheet.py` check
  them.
- `python tools/navicons.py`: remakes the menu's icons.

## Publishing

`.github/workflows/pages.yml` publishes the `site` folder to GitHub Pages on every push to `main`. In the repo's
Settings, under Pages, set the source to "GitHub Actions". The custom domain, once chosen, goes in `SITE_HOST` near
the top of the script in `site/index.html`, and in the Pages settings.

## Pictures

The before-and-after pairs show the game's own pictures, which belong to Square Enix, beside xihdui's. The rest of
the art is xihdui's own drawing or comes from sources listed in xihdui's
[ASSETS.md](https://github.com/xirefined/xihdui/blob/main/ASSETS.md). Screenshots are added by hand; none are generated.
