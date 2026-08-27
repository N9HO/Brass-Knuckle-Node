# Brass Knuckle Node

An inexpensive 2 m CW skimmer node that feeds the Reverse Beacon Network, designed
so it can be built by someone who is not an RF engineer and sited at a station that
runs HF power without dying the first time the amp keys up.

**Status:** design settled, nothing built yet. Every performance number here is
modelled. Nobody has swept a real one.

## Why this exists

144 MHz is nearly empty on the RBN across most of the US. The hardware to fix that
is cheap. What kills these nodes is not cost — it is that a wideband dongle sitting
near an HF station gets its front end destroyed, usually within weeks.

So protection came first, and it drove every other decision here.

## Node architecture

```
2 m horizontal antenna (halo or small yagi)
        |
   surge pigtail          <- the only thing you build
        |
   N6ARA TinyFilter       <- bought, pre-tuned
        |
   LNA                    <- required, not optional; see below
        |
   RTL-SDR dongle
        |
   x86 thin client  ->  CW Skimmer  ->  RBN Aggregator  ->  reversebeacon.net
```

**Antenna polarization is not optional.** 2 m CW and SSB are horizontal. A vertical
gives up roughly 20 dB of cross-pol and the node will spot almost nothing.

**The LNA is not optional either.** The TinyFilter costs ~3 dB of insertion loss,
which lands straight on system noise figure. Filter into a bare dongle is about
9 dB. Filter, then LNA, then dongle is about 4 dB.

## What's here

| Path | What it is |
|---|---|
| `docs/filter-decision.md` | Why we buy the filter instead of building one |
| `docs/build-guide.md` | Assembly, start to finish |
| `docs/acceptance.md` | What a node must demonstrate before it goes live |
| `docs/node-bom.md` | Parts list and suppliers |
| `hardware/surge-pigtail/` | The one DIY module |
| `analysis/` | The modelling behind the decisions, runnable |
| `software/` | What the node needs from skimmer software — the software itself is external |

## Cost

Roughly $150–200 per node in hardware, plus a CW Skimmer license. An open
replacement for the closed software chain is being developed independently —
`software/README.md` records what it has to satisfy to run on these nodes.

That is higher than the ~$110–130 an all-DIY node would cost. The trade is that
almost nothing has to be built, sourced, or tuned by the person deploying it, and
there is no build variance to debug remotely six months later. See
`docs/filter-decision.md` for the full accounting.

## Before a group of these goes on the air

Talk to [RBN-OPS](https://groups.io/g/RBN-OPS). Bad spots pollute the network, and
coordinating new VHF nodes with them beforehand is cheaper than apologising after.

## Credits

Maintained by N9HO.

The 2 m TinyFilter is designed by Mike K6STR and sold by N6ARA. Their published
[design and theory of operation document](https://n6ara.com/product/tinyfilter-2m/)
is what made the analysis in `docs/filter-decision.md` possible. This project is
not affiliated with N6ARA.

## License

See `LICENSE.md`.
