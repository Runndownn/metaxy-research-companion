# Phronesis Metaxy | Research Companion

**Section 7: Exact analytical comparison of repetition-code decoding methods**

KSO Cybersecurity LLC · Public Technical White Paper, revision 1.9 · December 2026

## What this research demonstrates

When measurements are noisy, having more information does not guarantee a better decision. This finite mathematical study examines how measurement history and the accuracy of a decoder's assumed noise model affect logical recovery. It compares three decoding methods over 60 configurations, retaining exact probabilities rather than estimating them through random sampling.

For five rounds, with a physical bit-flip probability of 10% per position per round and a readout-error probability of 10% per parity bit, matched history-based decoding reduces logical failure from **26.3036% to 21.7401%**: an absolute reduction of 4.5635 percentage points, or **17.35% relative**. When readout error reaches 50%, the mismatched decoder performs worse than the terminal-only reference. These outcomes are specific to the stated model.

| Actual readout error | Terminal-only | Matched MAP | Mismatched MAP |
|---:|---:|---:|---:|
| 0% | 26.3036% | 12.5174% | 19.8851% |
| 2% | 26.3036% | 15.5194% | 20.0744% |
| 10% | 26.3036% | 21.7401% | 21.7401% |
| 20% | 26.3036% | 24.3564% | 24.9620% |
| 50% | 26.3036% | 26.3036% | 35.5223% |

Table 1 / Figure 15 of the paper, with five rounds, physical error p = 0.10 and an exact terminal syndrome. Values are rounded; the two MAP probabilities at q = 0.10 differ before rounding. MAP means maximum a posteriori probability.

## Reproduce the results

Download this repository using **Code > Download ZIP**, extract it, and open a terminal in the extracted folder. Python 3.10 or newer is required. No additional packages, account, network connection, GPU or quantum hardware are necessary.

Linux/macOS:

```sh
python3 -I verify.py
```

Windows PowerShell:

```powershell
py -3 -I verify.py
```

The verifier checks eight file hashes, regenerates the three result files in a temporary directory, compares their exact bytes against the supplied files and prints `SECTION_7_VERIFICATION=PASS` if every check succeeds. The distributed datasets remain unchanged. To retain a separate copy of the regenerated data instead, run `python3 -I reproduce.py --out reproduced-results` (Windows: `py -3 -I reproduce.py --out reproduced-results`). The destination must not already exist. You can also supply `--paper path/to/whitepaper.pdf` to the verifier to confirm the source PDF hash.

## Research files

| File | Purpose |
|---|---|
| [reproduce.py](reproduce.py) | Standalone exact-arithmetic reference calculation and mathematical cross-checks |
| [verify.py](verify.py) | Integrity and byte-for-byte reproduction check |
| [Exact results](results/exact-results.csv) | 180 decoder-result records, covering 60 configurations and three methods |
| [Table 1 and Figure 15 data](results/table-1-and-figure-15.csv) | Five comparative rows displayed above |
| [Validation receipt](results/validation.json) | Machine-readable calculation checks |
| [Validation report](VALIDATION.md) | Executed checks and limitations |
| [SHA256SUMS](SHA256SUMS) | Integrity manifest for the research payload |

The exact-results CSV preserves reduced rational numerators and denominators, common-denominator integer representations and rounded decimal values. Import large integer fields as text when using spreadsheet software to avoid precision loss. The manifest establishes byte integrity against this version, not authorship or independent certification.

## Mathematical scope

The initial accumulated error mask is zero. Each round independently introduces physical bit flips (p) in three positions and readout flips (q) in two adjacent parity checks. All methods receive the same exact final syndrome, with no additional data faults before that final observation. The parameter grid contains three history lengths (1, 3, 5 rounds), four physical error rates (0.02, 0.05, 0.10, 0.20) and five readout rates (0, 0.02, 0.10, 0.20, 0.50). The terminal-only reference selects the minimum Hamming-weight compatible mask. Matched MAP uses the actual noise parameters; mismatched MAP assumes p = q = 0.02. Equal scores select the smallest numeric mask. All decisions are evaluated under the actual joint probability distribution.

This companion is a newly generated reference reconstruction of the equations in the white paper, not the original historical experiment source. No proprietary Metaxy runtime, private repository components, customer data or cryptographic secrets are included. Results are analytical, not physical quantum-hardware measurements, enterprise benchmarks, security certification or evidence of general decoder superiority. Independent peer review remains separate.

## Source and citation

McCloskey, M., & Story, D. (2026, December). *Phronesis Metaxy: Public technical white paper* (Revision 1.9). K.S.O. Cybersecurity L.L.C. Section 7, Table 1 and Figure 15 (printed page 67; PDF page 68), and Appendix A (printed page 93).

Source PDF SHA-256: `9e3a2f3b7c7029a2d10031ec9dfceedd86e1ca8070b0946c97a66157c2f0354b`.

When citing the companion, include the repository commit identifier used to reproduce the results. Report discrepancies with the relevant configuration, expected and observed results, Python version and commit identifier. Do not include private data.

## Distribution scope

This repository is intended for inspection and reproduction of the specified analytical study. No open-source license has been selected. No license to the proprietary Metaxy platform or its patent-pending technology is represented by this companion. Broader reuse and redistribution are subject to applicable rights and permissions.
