"""difflib's exact answer for long, nearly identical token streams, much faster.

T1 hands two whole-document token streams (up to about 80,000 tokens a side) to
``difflib.SequenceMatcher(autojunk=False)``. Almost all of its time goes to one
step, ``find_longest_match``: for every token of one side it visits every
position of the same token on the other, and 'the' or ',' has thousands.

``TokenMatcher`` inherits everything else from difflib (the recursion around
each longest run, the merging of adjacent runs, the opcodes) and replaces only
that step with one that returns the same run. The answer difflib defines is:
the longest common run in the two windows; among equals the one starting
earliest in ``a``; among those the one starting earliest in ``b``.

Why the replacement is exact. Cut ``a`` into aligned blocks of ``BLOCK``
tokens. A common run of at least ``2 * BLOCK - 1`` tokens contains one whole
aligned block wherever it starts, so looking every block up in ``b`` and
extending each hit both ways finds every maximal common run that long. Any run
inside a window is part of one of those, clipped to the window. So when the
best clipped run reaches ``2 * BLOCK - 1``, every run of that length or more
has been compared and the tie-break is applied to all of them. When it does
not, the window is searched by difflib's own loop. No heuristic is involved,
and ``test_token_diff.py`` replays the equality against difflib.

Text that keeps repeating itself has a long run for every pair of repeats. If
the runs together outgrow the two texts ``MAX_OVERLAP`` times over, they are
dropped and every window takes difflib's loop: then no faster than difflib, but
no hungrier either.
"""

import difflib
from bisect import bisect_left

BLOCK = 16
MAX_OVERLAP = 4    # the archive's cards stay below 1


def difflib_matcher(a, b) -> difflib.SequenceMatcher:
    """The plain difflib matcher ``TokenMatcher`` must always agree with."""
    return difflib.SequenceMatcher(None, a, b, autojunk=False)


class TokenMatcher(difflib.SequenceMatcher):
    """``difflib.SequenceMatcher(None, a, b, autojunk=False)``, faster."""

    def __init__(self, a, b, block: int = BLOCK):
        self._block, self._floor = block, 2 * block - 1
        super().__init__(None, a, b, autojunk=False)

    # difflib lets a matcher be reused with new sequences; the runs found for
    # the old ones must go
    def set_seq1(self, a):
        super().set_seq1(a)
        self._runs = None

    def set_seq2(self, b):
        super().set_seq2(b)
        self._runs = None

    def _long_runs(self) -> list[tuple[int, int, int]]:
        """Every maximal common run holding an aligned block of ``a``, as
        ``(length, start in a, start in b)``, longest first; or none at all if
        they outgrow the texts (``MAX_OVERLAP``)."""
        block = self._block
        a, b, positions = self.a, self.b, self.b2j
        room = MAX_OVERLAP * (len(a) + len(b))
        runs = []
        covered: dict[int, int] = {}   # diagonal (j - i) -> end in a of its last run
        for start in range(0, len(a) - block + 1, block):
            tokens = a[start:start + block]
            # only the rarest token's positions can start a whole-block match
            offset, places = min(
                ((k, positions.get(token, ())) for k, token in enumerate(tokens)),
                key=lambda item: len(item[1]))
            for place in places:
                j = place - offset
                if j < 0 or covered.get(j - start, 0) > start or b[j:j + block] != tokens:
                    continue
                lo, hi = start, start + block
                shift = j - start
                while lo and lo + shift and a[lo - 1] == b[lo + shift - 1]:
                    lo -= 1
                while hi < len(a) and hi + shift < len(b) and a[hi] == b[hi + shift]:
                    hi += 1
                covered[shift] = hi
                runs.append((hi - lo, lo, lo + shift))
                room -= hi - lo
                if room < 0:
                    return []
        runs.sort(key=lambda run: -run[0])
        return runs

    def find_longest_match(self, alo=0, ahi=None, blo=0, bhi=None):
        ahi = len(self.a) if ahi is None else ahi
        bhi = len(self.b) if bhi is None else bhi
        best = (0, -alo, -blo)     # (length, -i, -j): the maximum is difflib's choice
        if ahi - alo >= self._floor and bhi - blo >= self._floor:
            if self._runs is None:
                self._runs = self._long_runs()
            for length, i, j in self._runs:
                if length < best[0]:
                    break
                skip = max(alo - i, blo - j, 0)
                clipped = min(ahi - i, bhi - j, length) - skip
                if clipped >= best[0]:
                    best = max(best, (clipped, -(i + skip), -(j + skip)))
        if best[0] < self._floor:
            best = self._scan(alo, ahi, blo, bhi)
        return difflib.Match(-best[1], -best[2], best[0])

    def _scan(self, alo: int, ahi: int, blo: int, bhi: int) -> tuple[int, int, int]:
        """difflib's own search, entering each position list at ``blo``."""
        a, positions = self.a, self.b2j
        best_i, best_j, best_size = alo, blo, 0
        ending: dict[int, int] = {}    # end in b -> length of the run ending there
        for i in range(alo, ahi):
            previous, ending = ending, {}
            places = positions.get(a[i], ())
            for at in range(bisect_left(places, blo), len(places)):
                j = places[at]
                if j >= bhi:
                    break
                size = ending[j] = previous.get(j - 1, 0) + 1
                if size > best_size:
                    best_i, best_j, best_size = i - size + 1, j - size + 1, size
        return best_size, -best_i, -best_j
