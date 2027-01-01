# Notes for whoever updates this profile

The picture at the top of `README.md` is `readme-art/graphical-abstract-{light,dark}.svg`.
It is generated, so do not edit the SVG by hand.

## Updating the GitHub numbers

1. Edit `stats.json` by hand, or recount with `python3 tools/update_stats.py` (needs the `gh` CLI, signed in).
2. Redraw: `python3 tools/abstract.py` (plain Python 3, no packages). It rewrites the SVG files in `readme-art/`.
3. Commit `stats.json` and `readme-art/`.

`stats.json` fields: `as_of` (date shown in the figure), `pull_requests`, `pull_requests_merged`, `commits`, `stars`, `issues`.

## Rules

- Count public activity only. The search API also returns private repositories to a signed-in owner, so keep `is:public` in every query and never list or name a private repository here.
- No external badge or stats services. Everything shown is a file in this repository.
- `tools/bake.json` holds the pre-rendered animal figures used by `tools/abstract.py`. Leave it alone unless the website figures change.
- The star and fork counts in the README text about the workflows repository are written by hand ("more than 120", "more than 30"); check them when you refresh the numbers.
