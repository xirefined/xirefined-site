# xirefined site

The website for the xirefined addons for FINAL FANTASY XI: what each addon does, how to install it, its docs,
xihdui's before-and-after pictures, and help.

The page is one file, `site/index.html`, with no build step. It reads each addon's README, docs and releases from
GitHub when it loads, so it stays current without being rebuilt. `site/snapshot.json` is a copy of what it reads,
used when GitHub can't be reached (and for previews).

## Layout

| Folder | What's in it |
|---|---|
| `site/` | What gets published: `index.html`, `snapshot.json`, `favicon.ico`, the pictures in `art/`, the fonts in `fonts/` |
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
`XIREFINED_GAME` to the folder that holds its `SquareEnix` folder. Each script says what it does at its top.

- `python tools/snap.py`: retakes `site/snapshot.json` from the addon repos' main branches.
- Remake the before-and-after pairs in `site/art/cmp`, in this order: `cmpart2.py`, `cmpart.py`, `cmpextra.py`,
  `cmpalpha.py`, `fontcmp.py`, `cmporig.py` (all in `tools/`). Both sides of a pair are coloured as the game draws
  them, from the vertex colours in `tints.py`. `cmpsize.py`, `cmpaudit.py` and `reviewsheet.py` check the result.
- `python tools/navicons.py`: remakes the menu's icons.
- `python tools/rbutton.py <button sheet> <out>`, then `python tools/favicon.py <out>/xi-button.png site`: remake the favicons
  from the XI button. The sheet is the newest `buttons_x64_*.png` in the org repo's `logo/work`.

## Publishing

`.github/workflows/pages.yml` publishes the `site` folder to GitHub Pages on every push to `main`, at
https://xirefined.com. Setting it up once:

1. In the repo's Settings, under Pages, set the source to **GitHub Actions**.
2. In the organisation's Settings, under Pages, add `xirefined.com` as a verified domain. GitHub shows a TXT record
   to add at the domain's registrar.
3. At the registrar, point the domain at GitHub Pages:
   - `A` records for `xirefined.com`: `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`
   - `AAAA` records for `xirefined.com`: `2606:50c0:8000::153`, `2606:50c0:8001::153`, `2606:50c0:8002::153`,
     `2606:50c0:8003::153`
   - a `CNAME` record for `www`: `xirefined.github.io`
4. In the repo's Settings, under Pages, enter `xirefined.com` as the custom domain, then tick **Enforce HTTPS** once
   GitHub has issued the certificate.

The page knows its own address from `SITE_HOST` near the top of the script in `site/index.html`.

At that address the page shows only the site: no review bar, wireframe notes, Review notes page, suggested shots or
pictures still to come. Add `?review` to the address (`https://xirefined.com/?review`) to see them there, or `?public`
to a preview's address to see the published look.

## Pictures

The before-and-after pairs show the game's own pictures, which belong to Square Enix, beside xihdui's. The rest of
the art is xihdui's own drawing or comes from sources listed in xihdui's
[ASSETS.md](https://github.com/xirefined/xihdui/blob/main/ASSETS.md). Screenshots are added by hand; none are generated.

## Licence

The site's code, text and xirefined's own pictures: MIT ([LICENSE](LICENSE)). Not covered by it:

- The game's pictures (the `-orig` half of each before-and-after pair in `site/art/cmp`) belong to Square Enix, and
  are shown for comparison only. FINAL FANTASY is a registered trademark of Square Enix Holdings Co., Ltd. This site
  isn't affiliated with Square Enix.
- The fonts in `site/fonts` keep their own licences, beside them: the SIL Open Font License (Source Sans 3, JetBrains
  Mono) and the GUST Font License (TeX Gyre Heros).
- Pictures made from other people's work keep those works' terms, credited in xihdui's
  [ASSETS.md](https://github.com/xirefined/xihdui/blob/main/ASSETS.md): Kenney's Input Prompts (CC0), and others under
  CC BY.
