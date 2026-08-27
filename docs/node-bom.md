# Whole-node parts list

Roughly $150–200 per node excluding software. Estimates — treat this as a
shopping route, not a quote.

| Item | Est. | Source | Notes |
|---|---|---|---|
| N6ARA TinyFilter — 2 m | $40–55 | [n6ara.com](https://n6ara.com/product/tinyfilter-2m/) | Kit or assembled; SMA or BNC |
| LNA for 144 MHz | $20–30 | various | Required, not optional — goes *after* the filter |
| Surge pigtail parts | ~$12 | DigiKey / Mouser | See `hardware/surge-pigtail/BOM.csv` |
| Thin client (used) | $25–40 | eBay | Wyse 5070, HP t620/t630. Fanless x86 |
| RTL-SDR dongle | $15–40 | Amazon / RTL-SDR Blog | TCXO version costs more, drifts far less |
| Antenna | $10–15 | hardware store | Homebrew halo, copper tubing |
| Coax + adapters | $15–20 | RG-6 quad shield | F-to-SMA |
| Misc | $10 | | Storage, power, mounting |

**Software:** CW Skimmer is a paid license, one time, per node. No free alternative
feeds the RBN. Members can prove out a site on the trial before committing.

## Order of importance if someone is economising

1. **Don't skip the LNA.** Without it the filter's 3 dB loss lands on your noise
   figure and the node goes partially deaf. This is the worst place to save $25.
2. **Don't skip the surge pigtail.** $12 against a dead dongle and a site visit.
3. **Do consider the cheaper dongle.** The TCXO is a convenience; calibration
   against a local beacon gets you most of the way for free. Costs you a
   re-check every few months.
4. **Do buy the filter kit rather than assembled.** Saves money for anyone who can
   solder two connectors.

## Suppliers, and why these

- **N6ARA** — the filter. Small business; order early, backorders run weeks.
- **DigiKey / Mouser** — US stock, no minimum, shareable BOM carts.
- **eBay** — thin clients. Buy two; they are cheap and one will have a bad SSD.
