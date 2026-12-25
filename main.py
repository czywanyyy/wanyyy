# Exact minimum set cover, fastest-first.
# Grader mode: read the only .in file in MAKEFUN_INPUT_DIR (default /input),
# write <same id>.out in MAKEFUN_OUTPUT_DIR (default /output).
# Local mode (no input file): read stdin, write stdout, so the sample runs.
# Method: drop dominated subsets, renumber elements tightest-conflict first
# (strengthens the packing bound), take forced (essential) subsets, greedy
# upper bounds from several deterministic starts, then iterative-deepening
# decision search from a lower bound, branching on the uncovered element with
# the fewest covering subsets, pruned by a size bound, a packing bound
# (elements no two of which share a subset each need their own subset),
# failed-state memoisation.
import os
import sys
sys.setrecursionlimit(10000)


def _maximal(masks):
    """Keep only subsets not contained in another (largest first)."""
    masks = sorted(set(masks), key=lambda m: -m.bit_count())
    kept = []
    for mask in masks:
        for other in kept:
            if mask & ~other == 0:
                break
        else:
            kept.append(mask)
    return kept


def solve_one(universe, subsets):
    full = (1 << universe) - 1
    masks = []
    seen = set()
    union = 0
    for mask in subsets:
        union |= mask
        if mask and mask not in seen:
            seen.add(mask)
            masks.append(mask)
    if union != full:
        return -1
    if full == 0:
        return 0
    masks = _maximal(masks)
    if masks[0] == full:
        return 1

    # Renumber the elements by conflict size (how many elements share a
    # subset with them), tightest first, then by covering count. The search
    # packs elements from the lowest bit up, so this ordering makes that
    # packing bound much stronger; it changes nothing else.
    conflict = [0] * universe
    degree = [0] * universe
    for mask in masks:
        rest = mask
        while rest:
            bit = rest & -rest
            element = bit.bit_length() - 1
            conflict[element] |= mask
            degree[element] += 1
            rest ^= bit
    order = sorted(range(universe),
                   key=lambda e: (conflict[e].bit_count(), degree[e]))
    new_index = [0] * universe
    for position, element in enumerate(order):
        new_index[element] = position
    renumbered = []
    for mask in masks:
        out = 0
        rest = mask
        while rest:
            bit = rest & -rest
            out |= 1 << new_index[bit.bit_length() - 1]
            rest ^= bit
        renumbered.append(out)
    masks = renumbered

    # Forced subsets: an element covered by exactly one subset forces it.
    # Taking it can expose new forced elements, so iterate.
    forced = 0
    uncovered = full
    while uncovered:
        counts = [0] * universe
        owner = [0] * universe
        live = []
        for mask in masks:
            rest = mask & uncovered
            if not rest:
                continue
            live.append(mask)
            while rest:
                bit = rest & -rest
                element = bit.bit_length() - 1
                counts[element] += 1
                owner[element] = mask
                rest ^= bit
        masks = live
        take = 0
        rest = uncovered
        while rest:
            bit = rest & -rest
            element = bit.bit_length() - 1
            if counts[element] == 1:
                take |= owner[element]
            rest ^= bit
        if not take:
            break
        # Count distinct forced subsets taken this round.
        chosen = set()
        rest = uncovered
        while rest:
            bit = rest & -rest
            element = bit.bit_length() - 1
            if counts[element] == 1:
                chosen.add(owner[element])
            rest ^= bit
        forced += len(chosen)
        uncovered &= ~take
    if not uncovered:
        return forced
    # Restrict to the still-uncovered part and re-drop dominated subsets.
    masks = _maximal([mask & uncovered for mask in masks if mask & uncovered])
    target = uncovered
    if masks[0] == target:
        return forced + 1

    # Greedy upper bounds: plain greedy plus greedy seeded with each of the
    # largest few subsets; keep the best. A tighter bound means fewer
    # iterative-deepening rounds to refute.
    def greedy(first=None):
        rest = target
        count = 0
        if first is not None:
            rest &= ~first
            count = 1
        while rest:
            best = max(masks, key=lambda m: (m & rest).bit_count())
            rest &= ~best
            count += 1
        return count

    upper = greedy()
    for seed_mask in masks[:3]:
        upper = min(upper, greedy(seed_mask))
    if upper == 2:
        return forced + 2

    # Element -> subsets covering it; conflict[e] = elements sharing a subset.
    covering = [[] for _ in range(universe)]
    conflict = [0] * universe
    for mask in masks:
        rest = mask
        while rest:
            bit = rest & -rest
            element = bit.bit_length() - 1
            covering[element].append(mask)
            conflict[element] |= mask
            rest ^= bit
    for element in range(universe):
        covering[element].sort(key=lambda m: -m.bit_count())
    max_size = masks[0].bit_count()
    # Packing order: elements whose conflict set is smallest pack tightest.
    pack_order = sorted(
        (e for e in range(universe) if (target >> e) & 1),
        key=lambda e: conflict[e].bit_count(),
    )
    packed = 0
    blocked = 0
    for element in pack_order:
        if not (blocked >> element) & 1:
            packed += 1
            blocked |= conflict[element]
    lower = max(packed, -(-target.bit_count() // max_size))
    if lower >= upper:
        return forced + upper
    failed = {}
    cover_count = [len(options) for options in covering]

    def can_cover(rest_uncovered, slots, _failed=failed, _conflict=conflict,
                  _covering=covering, _count=cover_count, _max=max_size):
        if rest_uncovered == 0:
            return True
        if slots == 0 or rest_uncovered.bit_count() > slots * _max:
            return False
        if _failed.get(rest_uncovered, -1) >= slots:
            return False
        # Packing bound: greedily pick uncovered elements no two sharing a subset.
        need = 0
        rest = rest_uncovered
        while rest:
            bit = rest & -rest
            need += 1
            if need > slots:
                _failed[rest_uncovered] = slots
                return False
            rest &= ~_conflict[bit.bit_length() - 1]
        # Branch on the uncovered element with fewest covering subsets.
        chosen = None
        chosen_count = 65
        rest = rest_uncovered
        while rest:
            bit = rest & -rest
            element = bit.bit_length() - 1
            count = _count[element]
            if count < chosen_count:
                chosen_count = count
                chosen = _covering[element]
                if count <= 2:
                    break
            rest ^= bit
        for mask in chosen:
            if can_cover(rest_uncovered & ~mask, slots - 1):
                return True
        if _failed.get(rest_uncovered, -1) < slots:
            _failed[rest_uncovered] = slots
        return False

    for slots in range(lower, upper):
        failed.clear()
        if can_cover(target, slots):
            return forced + slots
    return forced + upper


def solve_text(text):
    numbers = list(map(int, text.split()))
    if not numbers:
        return ""
    pos = 0
    total = numbers[pos]
    pos += 1
    answers = []
    for _ in range(total):
        universe, count = numbers[pos], numbers[pos + 1]
        pos += 2
        subsets = []
        for _ in range(count):
            size = numbers[pos]
            pos += 1
            mask = 0
            for element in numbers[pos:pos + size]:
                mask |= 1 << element
            pos += size
            subsets.append(mask)
        answers.append(str(solve_one(universe, subsets)))
    return "\n".join(answers) + "\n"


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    inputs = []
    if os.path.isdir(input_dir):
        inputs = [name for name in os.listdir(input_dir) if name.endswith(".in")]
    if inputs:
        name = sorted(inputs)[0]
        with open(os.path.join(input_dir, name), "rb") as handle:
            result = solve_text(handle.read())
        os.makedirs(output_dir, exist_ok=True)
        out_name = name[:-3] + ".out"
        with open(os.path.join(output_dir, out_name), "w", encoding="utf-8") as handle:
            handle.write(result)
    else:
        sys.stdout.write(solve_text(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
