# Acceptance test

What a node has to demonstrate before it goes on the RBN.

This replaced the per-node filter sweep. Buying a pre-tuned filter removed the
build variance that made the sweep necessary — but it did not remove the need to
prove the node works, and a node with a wrong frequency calibration is worse for
the network than no node at all.

## Once, by the group, not per node

Sweep one TinyFilter and one surge pigtail, 1–500 MHz, and publish the plots.

This is the open item from `docs/filter-decision.md`: the HF rejection figures in
this repo are modelled, not measured. One sweep closes that out for everybody.

| Check | Expect |
|---|---|
| Insertion loss, 144–148 MHz | ~3 dB |
| Return loss, 144–148 MHz | > 15 dB |
| Rejection at 14 MHz | > 50 dB (modelling says far more) |
| Rejection, 88–108 MHz | deep — this is the filter's headline feature |

If HF rejection comes back under 40 dB, stop and reopen the filter decision. The
rejected high-pass in `analysis/` exists for that case.

## Every node, before go-live

1. **It hears a beacon.** Tune a known local 2 m beacon or a scheduled test
   transmission. No decode, no go-live.
2. **Frequency is calibrated.** Spot frequency within ~100 Hz of actual.
   See build guide step 5.
3. **Remote access works.** Reach the box over Tailscale from somewhere other than
   the site, and reboot it remotely without anyone at the house touching it.
4. **It survives the local station.** If the site has an HF or 2 m transmitter,
   key it on every band while watching the skimmer. Look for spot rate collapse or
   a noise floor jump, then confirm the node still hears the beacon afterward.
5. **It comes back by itself.** Pull the power, restore it, walk away. Everything
   should be running in a few minutes with nobody logged in.

Item 5 catches more real failures than the RF items. Most dead nodes are dead
because something did not restart.

## Recording

One short text file per node: callsign, grid, antenna type and heading, filter
serial or purchase date, calibration value, and the date it passed. When a node
starts spotting oddly a year from now, that file is the first thing to read.
