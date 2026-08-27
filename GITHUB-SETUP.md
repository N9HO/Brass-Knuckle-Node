# Pushing to GitHub

Repo: **github.com/n9ho/brass-knuckle-node**

## If the repo already exists and is empty

From the repo root:

```bash
git init -b main
git add .
git commit -m "2m RBN node: TinyFilter-based design, surge pigtail, analysis"
git remote add origin git@github.com:n9ho/brass-knuckle-node.git
git push -u origin main
```

Use `https://github.com/n9ho/brass-knuckle-node.git` instead if you aren't set up
with SSH keys.

## If GitHub initialised it with a README or license

Your first push will be rejected because the histories differ. Either:

```bash
git pull --rebase origin main   # keep what GitHub created, replay yours on top
git push -u origin main
```

or, if what GitHub created is throwaway:

```bash
git push -u --force origin main
```

## If you haven't created it yet

```bash
gh repo create n9ho/brass-knuckle-node --public --source=. --push
```

## Before making it public

- [ ] Replace `LICENSE.md` with real license text (see the note in that file)
- [ ] Sweep one TinyFilter 1–500 MHz and replace the modelled HF numbers in
      `docs/filter-decision.md` with measured ones. Until then, leave the file
      saying "modelled" — it currently does, on purpose.
- [ ] Confirm the GDT part number in the surge pigtail BOM
- [ ] Pick SMA or BNC for the group and say so in the build guide
- [ ] Photograph a finished node and its acceptance sweep, add to `images/`
- [ ] Post to RBN-OPS before a group of nodes goes live

## A note on the credits

The filter analysis in this repo leans entirely on K6STR's published design
document. The README credits it; keep that credit in place if the repo gets
reorganised. Reconstructing someone's topology to evaluate their product is fair
game — passing it off as independent work is not.

## Suggested description and topics

> Cheap, deployable 2 m CW skimmer nodes for the Reverse Beacon Network — built to
> survive life next to an HF station.

`ham-radio` `amateur-radio` `rbn` `reverse-beacon-network` `sdr` `rtl-sdr`
`cw` `morse-code` `vhf` `2m` `open-hardware`
