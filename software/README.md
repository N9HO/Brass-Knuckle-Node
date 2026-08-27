# Skimmer software

**Status: not built here.** The software half of this node is bought
(CW Skimmer + RBN Aggregator, per the top-level README), and an open
replacement is being developed independently by the author of SOTAcat. This
repo focuses on the hardware and will link to that project when there is
something to link to.

What this file does instead: record what any skimmer software has to satisfy
to run on these nodes, so the hardware design and an external software effort
can meet in the middle without either side guessing.

## What the node offers the software

- An RTL-SDR presenting the 2 m weak-signal segment — roughly 144.000–144.300
  MHz in one pass. CW lives in the bottom 100 kHz; the beacon subband is
  144.275–144.300. The BOM treats the TCXO variant as optional, so the
  software should not assume one.
- A small x86 thin client running headless Linux. That is the whole CPU
  budget.
- 8-bit front-end dynamics, with an HF station next door. The hardware keeps
  the dongle alive; coping with what still leaks in-band is the decoder's
  problem.

## What the software has to satisfy

- **Feed the RBN through Aggregator.** The Aggregator→RBN upload protocol is
  not public, and routing around the RBN team is off the table. The clean
  integration point is CW Skimmer's telnet spot protocol, which a stock
  Aggregator consumes without caring what is behind it.
- **Frequency accuracy.** Spots are only useful if the frequency is right.
  With a TCXO dongle that is ±144 Hz at 144 MHz before calibration; with the
  cheaper dongle it is not, so calibration against a known local beacon has to
  be part of the software, not a setup chore done once.
- **Spot quality at CW Skimmer parity.** Busted spots pollute the network for
  everyone. Before a node feeds the RBN with new software, run it side by side
  against a licensed CW Skimmer on the same antenna, and take the numbers to
  [RBN-OPS](https://groups.io/g/RBN-OPS) — coordinating beforehand is cheaper
  than apologising after (see the top-level README).

## If the external effort stalls

An earlier revision of this file was a full plan for building the skimmer as
part of this project: scoring bench, milestone ladder, research tasks. It
lives in git history (`git log --follow -p -- software/README.md`) and can be
revived if it is ever needed.
