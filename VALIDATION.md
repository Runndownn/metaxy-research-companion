# Validation receipt

Execution performed in an isolated ChatGPT container using the uploaded, hash-identified white paper. The Table 1 source was visually checked against rendered PDF page 68. The implementation is a new mathematical reconstruction, not evidence of a run of the private Phronesis-Metaxy checkout.

| Check | Observed result |
|---|---|
| Complete configuration grid | 60/60 |
| Decoder-result records | 180 |
| Exact joint probability normalization | 60/60 |
| Terminal-only agreement with closed-form baseline | 60/60 |
| Matched MAP no worse than either alternative | 60/60 |
| Matched MAP equals terminal-only when q=0.5 | 12/12 |
| Direct enumeration of three-round fault sequences | 32,768 |
| Direct enumeration vs recurrence | Exact agreement in all 512 joint cells |
| Printed Table 1 values at four decimal places | 15/15 |
| Headline relative reduction | 17.35% |
| Headline absolute reduction | 4.5635 percentage points |
| Excess failure under mismatched model at q=0.5 | 9.2186 percentage points |
| Second execution vs first execution | Byte-identical CSV and JSON output |

Both the favorable and unfavorable published outcomes were reproduced. At p=q=0.10, R=5, matched and mismatched MAP round to the same displayed percentage but are not exactly equal; the script verifies that distinction. The terminal-only baseline is independent of intermediate readout errors in this model because all methods receive an exact terminal syndrome. Exact arithmetic is used for all model evaluation; rounding occurs only for presentation.

## Limitations

No physical hardware results, real-world QEC threshold, security certification, product performance, or general improvement across quantum codes follows from this finite-model check. The original research program and historical source/run provenance have not been verified by executing the private repository. The original reconstruction did not execute or modify the private repository or a production service. External peer review remains separate.

Runtime: `Python 3.13.5`

## Release preparation

The source PDF hash and original package manifest were reverified. The mathematical recurrence, parameters, decision rules and result data were preserved. The reference runner now requires a fresh output directory and writes LF line endings. The verification utility checks the complete research payload and reruns the calculations in a temporary directory, comparing all three generated files byte-for-byte.

Release-preparation checks were executed locally with Python 3.13.5; Windows-specific execution has not been tested. These checks are not external peer review or verification of physical hardware.

Release-preparation observations: all eight manifest entries passed, the source PDF hash matched, and all three regenerated files were byte-identical. An attempted write to the existing results directory was rejected without changing the payload. A tampered CSV and an incorrect source PDF were each rejected by the verifier. The mathematical checks reported above all passed again.
