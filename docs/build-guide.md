# Build guide

## Order of operations

1. Order the TinyFilter, LNA, dongle, thin client
2. Build the surge pigtail
3. Put up the antenna
4. Set up the receiver and software
5. Calibrate frequency
6. Run the acceptance test (`docs/acceptance.md`)
7. Go live

## 1. Ordering

| Item | Where |
|---|---|
| TinyFilter — 2 m | [n6ara.com](https://n6ara.com/product/tinyfilter-2m/) |
| Surge pigtail parts | DigiKey or Mouser |
| LNA | any 144 MHz LNA with a decent noise figure |
| RTL-SDR dongle | Amazon / RTL-SDR Blog |
| Thin client | eBay |

Order the TinyFilter early. N6ARA is a small operation and backordered items can
take several weeks.

**Connector choice matters.** The TinyFilter comes in SMA or BNC. Pick one for the
whole group and match the surge pigtail to it, so nobody ends up building an
adapter chain.

**Kit or assembled?** The kit only requires soldering the connectors and
heatshrink — all the surface-mount parts arrive pre-soldered and tuned. If someone
can solder a PL-259 they can do the kit. If they can't, buy assembled.

## 2. Surge pigtail

See `hardware/surge-pigtail/`. About twenty minutes and $12.

Gas tube on the antenna side, diode clamp on the filter side. The clamp is what
protects you from in-band 2 m energy, which the bandpass passes straight through.

## 3. Antenna

**Horizontal polarization.**

- **Halo** — omnidirectional, about 40 in of copper tubing and a hairpin match.
  Make one bending jig and the whole group builds them in an afternoon.
- **Small yagi** — more gain, one direction. Worth it if the group is coordinating
  coverage and this node owns a sector.

Feedline: RG-6 quad shield with F-to-SMA adapters. Loss at 144 MHz is acceptable
and cable installers give the stuff away.

## 4. Receiver and software

- **Computer:** used x86 thin client (Dell Wyse 5070, HP t620/t630). Fanless, low
  power, runs the skimmer and the uploader on one box — no separate Pi bridging
  the dongle onto the network.
- **Software:** CW Skimmer feeding RBN Aggregator. Aggregator ingests the telnet
  output of CW Skimmer or Skimmer Server; there is no free decoder that speaks
  that format today.
- **Coverage:** one 192 kHz slice covers 144.000–144.192, which is all the 2 m CW
  activity that matters.
- **Remote access:** put Tailscale on the box before it leaves your bench. This
  single decision determines whether the network is still alive in a year.

## 5. Frequency calibration

At 144 MHz, 1 ppm is 144 Hz of spot error, and a generic dongle can be tens of ppm
off.

- Calibrate against a known local beacon at install.
- Set the calibration parameter in the Skimmer .ini accordingly.
- Re-check periodically. SM7IUN publishes per-node RBN frequency accuracy
  analytics; that is how node operators keep themselves honest.
- Keep the box indoors and out of temperature swings.

## 6–7. Acceptance and go-live

See `docs/acceptance.md`. Then coordinate with
[RBN-OPS](https://groups.io/g/RBN-OPS) before the group's nodes appear.
