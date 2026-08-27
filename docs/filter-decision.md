# Filter decision: why we buy instead of build

**Decision: use the N6ARA/K6STR TinyFilter (2 m). The custom high-pass board is
not being built.**

## What was considered

| | HPF-120 (custom, rejected) | **TinyFilter (chosen)** |
|---|---|---|
| Type | 5-element Chebyshev high-pass | 3rd-order Chebyshev coupled-resonator bandpass |
| Insertion loss @ 144 MHz | 0.37 dB (sim) | ~3 dB (published, measured) |
| HF rejection | huge (sim) | huge (modelled) |
| Broadcast FM rejection | ~10 dB — **useless** | excellent |
| Pager / public service | none | good |
| Surge protection | GDT + clamp on board | none |
| Cost | ~$20 in parts + a PCB order | $39.99–$54.99 |
| Builder effort | order PCB, source 12 parts, solder, tune, sweep | solder two connectors, or none |
| Build variance | every unit different | pre-tuned at the factory |

## The reasoning

The custom board was designed to solve one failure mode: an RTL-SDR next to an HF
station getting its front end destroyed. It does that well and cheaply.

But the published TinyFilter design document from K6STR describes a topology that
solves the same problem incidentally. It is a coupled-resonator bandpass with
shunt parallel-LC sections — series capacitors block low frequencies while shunt
inductors short them to ground, three times over.

A reconstruction of that topology (`analysis/tinyfilter_model.py`) calibrates
against their published figures: it reproduces the ~3 dB insertion loss at an
inductor Q of 204, and predicts 81 dB at 288 MHz against their measured ~70 dB.
Slightly optimistic, as expected from a model with no package leakage in it.

Modelled response:

| Frequency | Modelled S21 |
|---|---|
| 14 MHz | −236 dB |
| 28 MHz | −193 dB |
| 50 MHz | −155 dB |
| 100 MHz | −100 dB |
| 146 MHz | −3.0 dB |
| 288 MHz | −81 dB (they measured ~70) |

**Read those stopband numbers as headroom, not prediction.** The real floor is set
by package leakage, and their own measurement puts that around 70 dB at UHF.
Leakage coupling weakens as frequency drops, so HF rejection should be at least
that good. Seventy dB is far more than enough to keep a dongle alive.

So the TinyFilter matches the custom design where it matters, beats it on FM and
pager rejection, and eliminates the PCB order, the parts sourcing, the tuning, and
the per-unit sweep. The only thing it loses on is insertion loss.

## The costs of this decision, stated plainly

**Money.** The node got more expensive, not less. Roughly $30 more for the filter
and another $20–30 for the LNA below. Per-node cost goes from about $110–130 to
about $150–200.

**Noise figure.** 3 dB of loss ahead of everything adds straight to system noise
figure. Into a bare dongle that is roughly 9 dB. **An LNA behind the filter is now
effectively mandatory** — with one, you are back around 4 dB. This is not optional
at a quiet site.

**A dependency.** N6ARA is, by their own description, a tiny business, and
backordered items can take several weeks. If they stop making it, this project
needs a new filter. The rejected design stays in `analysis/` for exactly that
reason.

## What we still build

The surge pigtail. See `hardware/surge-pigtail/`. The TinyFilter has no gas tube
and, being a 2 m bandpass, is transparent to in-band energy from a co-located
2 m transmitter.

## Open item

Nobody has swept a TinyFilter below 100 MHz. The HF numbers above are modelled,
and the model is a reconstruction rather than their actual component values.
**Sweep one 1–500 MHz before this file stops saying "modelled".**
