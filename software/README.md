# Skimmer software

The open software half of the node: everything between the RTL-SDR and
reversebeacon.net.

**Status: nothing designed, nothing built.** This document frames the problem,
the one constraint that shapes the design, and a milestone ladder, so work can
start. Expect all of it to be revised by the people doing the work.

## The problem

The node architecture in the top-level README currently ends in:

```
RTL-SDR -> x86 thin client -> CW Skimmer -> RBN Aggregator -> reversebeacon.net
```

CW Skimmer (VE3NEA) is excellent, closed source, Windows-only, and licensed per
copy. Aggregator, the RBN team's uploader, is free but also closed and
Windows-only. For one node that is an annoyance. For a group of cheap deployable
nodes it is the wrong tail wagging the dog: every ~$150 node drags a Windows
environment and a skimmer license behind it.

The goal is an open pipeline that runs on the node's own thin client under
Linux: IQ samples in, spots on the RBN out.

## The constraint that shapes everything

The RBN ingests spots through Aggregator, and the protocol between Aggregator
and the RBN servers is not publicly documented. Operators who feed the network
are expected to run Aggregator. That is the RBN team's network to protect, and
this project does not try to route around them.

So the design splits at the skimmer telnet interface:

```
[this project]                                        [RBN's side]
IQ -> skimmer -> telnet server (skimmer protocol) ->  Aggregator -> RBN
```

CW Skimmer publishes its decoded spots as a small telnet server speaking
DX-cluster-style lines, and Aggregator consumes exactly that. If our skimmer
speaks the same protocol on the same kind of port, a stock Aggregator neither
knows nor cares what is behind it, and we never touch the undocumented upload
path. The DSP work is decoupled from network politics.

Where Aggregator itself runs is then a deployment detail with three options, in
order of preference: one Windows box or VM per group consuming several nodes'
feeds over the network, Aggregator under Wine on the node itself, or — long
term, only with the RBN team's blessing — a sanctioned direct path. Which of
these actually works is a research task below, not a decision.

## The risk that shapes everything else

**The RBN team has to be willing to accept spots from a skimmer that is not
CW Skimmer.** The network is built around VE3NEA's decoders, and their spot
quality is the standard. Feeding Aggregator from an unknown decoder may be
technically invisible, but doing it without asking would be exactly the bad
citizenship the top-level README warns about. Busted spots pollute the network
for everyone.

Mitigation, in order:

1. Open the conversation on [RBN-OPS](https://groups.io/g/RBN-OPS) early —
   about VHF nodes in general and an open skimmer in particular.
2. Run side by side against a licensed CW Skimmer on the same antenna and
   publish the comparison: decode rate, busted-call rate, frequency accuracy.
3. Go live only when the numbers say parity and the RBN folks say yes.

Until then, everything can be built and tested without feeding the network at
all.

## What the skimmer has to do

Coverage target is the US 2 m weak-signal segment: roughly 144.000–144.300 MHz.
CW lives in the bottom 100 kHz, the beacon subband is 144.275–144.300, and
everything fits inside one RTL-SDR pass with margin to spare.

The pipeline, stated as components rather than code:

| Stage | Job | The hard part |
|---|---|---|
| Capture | RTL-SDR to IQ stream | Nothing — solved by rtl-sdr/SoapySDR |
| Channelizer | Wide band to per-signal narrow channels | Finding and tracking signals that drift, fade, and overlap |
| Decoder | Narrow channel to text | Decoding near the noise floor with 8-bit front-end dynamics; this is the heart of the project |
| Spotter | Text to spots | CQ recognition, callsign extraction, plausibility gating (cty.dat), SNR and WPM estimation, dedupe |
| Telnet server | Spots to Aggregator | Matching CW Skimmer's wire format exactly |

Two numbers matter early:

- **Frequency accuracy.** RBN spots are only useful if the frequency is right.
  A 1 ppm TCXO dongle is ±144 Hz at 144 MHz; a calibration routine against a
  known local beacon should hold spots inside that.
- **CPU.** The whole pipeline has to fit comfortably on the node's thin client.
  Treat "well under one core for the full span" as the working budget until
  someone measures.

## Milestones

Ordered so that software work starts before any hardware exists, and so the
decoder — the actual hard problem — gets a scoring harness before anyone argues
about algorithms.

- **M0 — Test bench.** A synthetic CW scene generator (calibrated SNR, QSB,
  drift, timing jitter, overlapping signals) plus a corpus of real IQ
  recordings, and a scorer: decode error rate, spot precision/recall against
  ground truth. 2 m CW is sparse, so dense HF band recordings (a 40 m contest
  weekend, WebSDR/KiwiSDR IQ captures) are the torture test even though the
  target is 2 m. No hardware needed.
- **M1 — Single-signal decoder.** Detection, timing estimation, Morse to text.
  Scored on the bench against existing single-channel decoders (fldigi's CW
  modem, ggmorse) so improvement is a number, not an opinion.
- **M2 — Wideband.** Channelize the span, spawn/track/reap decoders, follow
  drifting signals. Hold the CPU budget.
- **M3 — Spot pipeline.** CQ recognition, callsign gate, SNR/WPM, dedupe, and
  the skimmer-protocol telnet server. Exit criterion: a stock Aggregator
  connects to it and forwards spots, believing it is talking to CW Skimmer.
- **M4 — Node service.** Config, systemd unit, watchdog, health reporting,
  beacon calibration routine. Soak next to an HF station. Side-by-side numbers
  against CW Skimmer, then the RBN-OPS conversation, then live.

## Research tasks

Small, checkable, and mostly independent — good first issues:

- [ ] Capture a live CW Skimmer telnet session and pin down the exact spot line
      format, including column spacing. Published examples exist; verify anyway.
- [ ] Confirm whether one Aggregator instance will consume skimmer feeds at
      remote addresses, and how many. If not: test Aggregator under Wine.
- [ ] Verify our spots come back on the RBN telnet feed
      (`telnet.reversebeacon.net` port 7000) as the test-loop closure for M3+.
- [ ] Survey prior art for reusable pieces: fldigi's CW modem, ggmorse,
      multimon-ng's Morse decoder, AG1LE's Bayesian/ML Morse decoding work,
      OpenWebRX+'s decoding internals. Expectation: nothing wideband exists in
      the open, which is why this project is worth doing.
- [ ] Start the RBN-OPS thread. This gates go-live, so it starts first, not
      last.

## Deliberately undecided

Left to the people writing the code:

- **Language and stack.** The only constraints are the CPU budget and that the
  node deploys headless on Linux.
- **Decoder approach.** Suggestion, not decision: classical first (matched
  filtering plus a statistical timing model) because it is debuggable and cheap,
  with the M0 bench kept honest so an ML decoder can compete later on numbers.
- **Repo layout.** Code grows here under `software/` for now; splitting into
  its own repo is cheap once there is code worth splitting.
- **A name.**

## License

Per `LICENSE.md`, software in this repo is intended to be MIT. The actual
license text needs to land before outside contributions do — a statement of
intent is not a license.
