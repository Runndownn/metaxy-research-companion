#!/usr/bin/env python3
"""Independent reference reconstruction of Phronesis Metaxy v1.9, Section 7.

Standard library only. This implements the published finite mathematical model,
not the proprietary Metaxy runtime or a physical quantum experiment.
"""
import argparse
import csv
import itertools
import json
from decimal import Decimal, localcontext
from fractions import Fraction
from pathlib import Path

PAPER_SHA256 = '9e3a2f3b7c7029a2d10031ec9dfceedd86e1ca8070b0946c97a66157c2f0354b'
ROUNDS = (1, 3, 5)
PS = tuple(map(Fraction, ('0.02', '0.05', '0.10', '0.20')))
QS = tuple(map(Fraction, ('0', '0.02', '0.10', '0.20', '0.50')))
ASSUMED = Fraction(1, 50)
METHODS = ('terminal-only', 'matched-map', 'mismatched-map')


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def syndrome(mask):
    # H = [[1,1,0],[0,1,1]], mask = x1 + 2*x2 + 4*x3.
    a, b, c = (mask >> k & 1 for k in range(3))
    return (a ^ b) | ((b ^ c) << 1)


COMPATIBLE = tuple(tuple(x for x in range(8) if syndrome(x) == s) for s in range(4))
TERMINAL = tuple(min(c, key=lambda x: (x.bit_count(), x)) for c in COMPATIBLE)


def weight(rate, width, mask):
    n, d = rate.numerator, rate.denominator
    k = mask.bit_count()
    return n ** k * (d - n) ** (width - k)


def joint_distribution(rounds, p, q):
    """Eq. 26: integer numerators sharing the Appendix A denominator."""
    transition = [[weight(p, 3, x ^ z) for z in range(8)] for x in range(8)]
    emission = [[weight(q, 2, y ^ syndrome(z)) for z in range(8)] for y in range(4)]
    joint = {(): (1, 0, 0, 0, 0, 0, 0, 0)}
    for _ in range(rounds):
        nxt = {}
        for h, ns in joint.items():
            prior = [sum(ns[x] * transition[x][z] for x in range(8)) for z in range(8)]
            for y in range(4):
                nxt[h + (y,)] = tuple(prior[z] * emission[y][z] for z in range(8))
        joint = nxt
    denominator = (p.denominator**3 * q.denominator**2)**rounds
    require(len(joint) == 4**rounds, 'history count')
    require(sum(sum(ns) for ns in joint.values()) == denominator, 'exact normalization')
    return joint, denominator


def decisions(joint):
    # Lowest numeric mask wins ties, including zero-probability observations.
    return {h: tuple(max(c, key=lambda x: (ns[x], -x)) for c in COMPATIBLE) for h, ns in joint.items()}


def fail_probability(joint, denominator, selection):
    # Eq. 27: one correct terminal state per exact syndrome, all histories.
    successful = sum(sum(ns[x] for x in selection(h)) for h, ns in joint.items())
    return Fraction(denominator - successful, denominator)


def baseline(rounds, p):
    b = (1 - (1 - 2*p)**rounds) / 2
    return 3*b*b - 2*b*b*b


def enumerate_faults(rounds, p, q):
    """Independent direct enumeration of all 5-bit fault patterns per round.

    Unlike Eq. 26, this builds actual fault sequences, then derives observations.
    No decoder or recurrence is used to populate the joint distribution.
    """
    joint = {h: [0]*8 for h in itertools.product(range(4), repeat=rounds)}
    for seq in itertools.product(range(32), repeat=rounds):
        state, history, numerator = 0, [], 1
        for event in seq:
            data_fault, readout_fault = event & 7, event >> 3
            state ^= data_fault
            # Compute adjacent parity independently of syndrome().
            bits = tuple(state >> i & 1 for i in range(3))
            observed = ((bits[0] + bits[1]) % 2) + 2*((bits[1] + bits[2]) % 2)
            history.append(observed ^ readout_fault)
            numerator *= weight(p, 3, data_fault)*weight(q, 2, readout_fault)
        joint[tuple(history)][state] += numerator
    return {h: tuple(ns) for h, ns in joint.items()}


def decimal_text(value, places):
    with localcontext() as ctx:
        ctx.prec = 100
        return format(Decimal(value.numerator)/Decimal(value.denominator), f'.{places}f')


# Table 1 on printed page 67 (PDF page 68), transcribed from the rendered table.
EXPECTED = (
    ('26.3036', '12.5174', '19.8851'),
    ('26.3036', '15.5194', '20.0744'),
    ('26.3036', '21.7401', '21.7401'),
    ('26.3036', '24.3564', '24.9620'),
    ('26.3036', '26.3036', '35.5223'),
)


def run(out):
    require(not out.exists() and not out.is_symlink(), "output directory must not exist; choose a fresh path")
    results = {}
    rows = []
    for rounds in ROUNDS:
        assumed_joint, _ = joint_distribution(rounds, ASSUMED, ASSUMED)
        assumed_decisions = decisions(assumed_joint)
        for p, q in itertools.product(PS, QS):
            joint, denominator = joint_distribution(rounds, p, q)
            matched = decisions(joint)
            vals = (fail_probability(joint, denominator, lambda h: TERMINAL),
                    fail_probability(joint, denominator, matched.__getitem__),
                    fail_probability(joint, denominator, assumed_decisions.__getitem__))
            require(all(0 <= v <= 1 for v in vals), 'probability bounds')
            require(vals[0] == baseline(rounds, p), 'closed-form baseline')
            require(vals[1] <= min(vals[0], vals[2]), 'matched MAP optimality')
            if q == Fraction(1, 2):
                require(vals[0] == vals[1], 'uninformative observations')
            if p == q == ASSUMED:
                require(vals[1] == vals[2], 'identical actual and assumed model')
            results[rounds, p, q] = vals
            for method, prob in zip(METHODS, vals):
                # Reduced rational and original common-denominator numerator.
                raw = prob * denominator
                require(raw.denominator == 1, 'common-denominator integer')
                rows.append(dict(rounds=rounds, actual_p=decimal_text(p,2), actual_q=decimal_text(q,2),
                    decoder=method, assumed_p=decimal_text(p if method == 'matched-map' else ASSUMED,2) if method != 'terminal-only' else '',
                    assumed_q=decimal_text(q if method == 'matched-map' else ASSUMED,2) if method != 'terminal-only' else '',
                    failure_numerator=prob.numerator, failure_denominator=prob.denominator,
                    common_failure_numerator=raw.numerator, common_denominator=denominator,
                    logical_failure_probability=decimal_text(prob,18), logical_failure_percent=decimal_text(prob*100,4)))
    require(len(results) == 60 and len(rows) == 180, 'configuration count')
    reference_joint, _ = joint_distribution(3, Fraction(1,10), Fraction(1,10))
    direct = enumerate_faults(3, Fraction(1,10), Fraction(1,10))
    require(reference_joint == direct, 'independent direct enumeration parity')
    table_rows = []
    for q, expected in zip(QS, EXPECTED):
        vals = results[5, Fraction(1,10), q]
        actual = tuple(decimal_text(v*100,4) for v in vals)
        require(actual == expected, f'Table 1 discrepancy at q={q}: {actual} != {expected}')
        table_rows.append(dict(actual_q=decimal_text(q,2), **dict(zip(METHODS, actual))))
    t,m,_ = results[5,Fraction(1,10),Fraction(1,10)]
    bad = results[5,Fraction(1,10),Fraction(1,2)][2]
    rel = decimal_text(100*(t-m)/t,2)
    require(rel == '17.35', 'headline relative reduction')
    require(decimal_text(100*(t-m),4) == '4.5635', 'headline absolute reduction')
    require(decimal_text(100*(bad-t),4) == '9.2186', 'mismatch excess')
    # The paper explicitly distinguishes exact values that round identically.
    require(results[5,Fraction(1,10),Fraction(1,10)][1] < results[5,Fraction(1,10),Fraction(1,10)][2], 'matched/mismatched rounded tie')
    def write_csv(name, data):
        with (out/name).open('w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=list(data[0]), lineterminator='\n')
            writer.writeheader(); writer.writerows(data)
    out.mkdir(parents=True, exist_ok=False)
    write_csv('exact-results.csv', rows)
    write_csv('table-1-and-figure-15.csv', table_rows)
    validation = dict(status='PASS', scope='independent reconstruction of published finite analytical model only',
        source_pdf_sha256=PAPER_SHA256, source_sections=['Section 7','Appendix A','Table 1','Figure 15'],
        configurations=60, decoder_results=180, exactly_normalized_distributions=60,
        exact_baseline_agreements=60, matched_map_optimality_checks=60, q_half_baseline_agreements=12,
        direct_fault_sequences=32**3, direct_joint_cells=8*4**3, direct_enumeration_exact_agreement=True,
        table_1_printed_values_matched=15, relative_reduction_percent=rel,
        absolute_reduction_percentage_points=decimal_text(100*(t-m),4),
        mismatch_excess_percentage_points=decimal_text(100*(bad-t),4),
        random_sampling=False, physical_hardware=False, proprietary_runtime_executed=False)
    (out/'validation.json').write_text(json.dumps(validation, indent=2)+'\n', encoding='utf-8', newline='\n')
    print(json.dumps(validation, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=Path('reproduced-results'), help='new directory for generated results (must not exist)')
    run(parser.parse_args().out)
