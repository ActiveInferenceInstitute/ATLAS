# Inspectable inquiry and graph-backed knowledge organization with ATLAS

This repository report documents the public implementation and its evidence.
Start with the [abstract](00_abstract.md) and [introduction](01_introduction.md).
The numbered Markdown sources assemble in order. [Configuration](config.yaml)
records metadata and enabled formats, and [the bibliography](references.bib)
records the source revisions. The [documentation hub](../README.md) links to
the operating guides.

## Render and validate

Run from a disposable checkout of this repository. Install Git, uv, Python 3.14
or newer for the renderer, Pandoc, XeLaTeX, latexmk, and the [template TeX dependencies](https://github.com/docxology/template/blob/87704feae0a4490ef7dad9c931d268e8c30273c2/docs/guides/startup-and-setup.md).
The [pinned renderer](https://github.com/docxology/template/tree/87704feae0a4490ef7dad9c931d268e8c30273c2)
discovers this `docs/manuscript/` and writes reports under `output/`.

```bash
source_checkout="$(pwd -P)"
project="$(basename "$source_checkout")"
renderer_checkout="$(mktemp -d)/template"
git clone https://github.com/docxology/template.git "$renderer_checkout"
git -C "$renderer_checkout" checkout --detach 87704feae0a4490ef7dad9c931d268e8c30273c2
cd "$renderer_checkout"
uv sync --locked --no-default-groups
mkdir -p projects/working
ln -s "$source_checkout" "projects/working/$project"
uv run --no-sync python scripts/pipeline/stage_03_render.py --project "working/$project"
uv run --no-sync python scripts/pipeline/stage_04_validate.py --project "working/$project"
```

Review `output/pdf/<project>_combined.pdf`, the combined HTML under
`output/web/`, and the verdict and provenance under `output/reports/`.
The renderer's output is derived from these sources.

## Cover artwork

The cover works through the [pattern engine](../../src/atlas/patterns/pattern_engine.py) with two illustrative patterns. Each row counts shared items and distinct items in the union. The three weighted terms sum to 41/60. The displayed value rounds the final sum to four decimals.

The [editable vector](cover.svg) and [print image](cover.png) form the cover. The template reads the print image via `paper.cover` in `config.yaml`. To update it after editing the vector, run `rsvg-convert --width 2400 --output cover.png cover.svg` from this directory. Check the image and author line on the first physical page after rendering.
