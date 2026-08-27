# Analysis

Evidence behind the decisions in `docs/`. Both scripts are runnable and write
their own output.

| File | What it is |
|---|---|
| `tinyfilter_model.py` | Reconstruction of the TinyFilter topology from K6STR's published design document, used to estimate HF rejection — a number the published specs do not give |
| `hpf120_sim.py` | The custom high-pass that was designed and then rejected |

```bash
pip install numpy scipy matplotlib
python3 tinyfilter_model.py
python3 hpf120_sim.py
```

## On the HPF-120

It was a good design and it is not being used. Kept here because:

- if the TinyFilter becomes unavailable, this is the fallback
- the component values were picked by an E24 grid search rather than by rounding,
  which beat the textbook nearest-value choice on match, loss, *and* rejection
  simultaneously (27/13/43 vs 22/13/47: return loss 32 dB vs 14 dB)
- the reasoning for rejecting it should be inspectable, not just asserted

Neither script's deep stopband numbers are predictions. Both models are lossless
of package leakage, which is what actually sets the floor in a real build.
