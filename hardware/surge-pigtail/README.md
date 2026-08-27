# Surge pigtail

The only piece of hardware in this project you have to build. Everything else is
bought.

Goes between the antenna and the TinyFilter. Three components in a small tin.

```
ANT --+-----------------+---- TinyFilter
      |                 |
    [GDT 90 V]      [D1 || D2]
      |                 |
     GND               GND
```

## Why it exists

The TinyFilter is a bandpass. It gives you enormous rejection at HF — see
`docs/filter-decision.md` — so a co-located HF station can no longer destroy the
dongle. It does nothing about two other things:

1. **Static and lightning-adjacent energy.** No gas tube in the TinyFilter, and
   heatshrink over a PCB sandwich is not a surge path.
2. **In-band energy.** A 2 m transmitter at the same site passes straight through
   a 2 m bandpass at full strength. The filter is transparent to exactly the
   signal that would hurt you most.

The clamp is the only thing standing between a neighbour's 2 m amp and your
front end. Do not skip it because the filter "already protects the input."

## Buy vs build

**Buy path.** A commercial inline coax surge arrestor with a replaceable gas tube
covers item 1 and takes about ten seconds to install. If nobody at the site
transmits on 2 m, that alone is defensible and this whole module becomes a
purchase.

**Build path.** Tin box, SMA bulkhead at each end, GDT and diode pair soldered
between the centre pin and the box wall. About $12 and twenty minutes. Covers
both items.

## Build notes

- Solder both connector shells to the enclosure wall. The box is the ground return.
- Keep both shunt legs short. Under a quarter inch.
- Diodes go on the **filter side**, gas tube on the **antenna side**.
- No PCB needed. Dead-bug construction is fine here; there is no passband to
  preserve and nothing to tune.

## Verification

This one you can check without a VNA. Sweep it if you have one — insertion loss
across 144–148 MHz should be essentially zero and return loss better than 25 dB.
If it isn't, something is shorted or a lead is long.
