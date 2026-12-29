"""Standalone reader for one specific LatMor macronizer transducer.

Supply a local pathlib.Path to Macronizer and call forms(word).
Data is distributed separately by the LatMor authors Uwe Springmann,
Dietmar Najock and Helmut Schmid under CC BY-NC-SA 4.0.
"""
from functools import lru_cache
from hashlib import sha256
from struct import unpack_from

EXPECTED = "a2bcf4ce83b3439dadbdd9f2b78e9ef2878a7076801b13cec02ed8a10f54dc87"


class Macronizer:
    def __init__(self, path):
        raw = path.read_bytes()
        if sha256(raw).hexdigest() != EXPECTED:
            raise ValueError("Unsupported transducer version")
        offset = 5
        nodes = []

        def visit():
            # First visits to a destination are stored inline in DFS order.
            nonlocal offset
            final, count = unpack_from("<BH", raw, offset)
            offset += 3
            edges = []
            nodes.append((final, edges))
            for _ in range(count):
                output, source, dest = unpack_from("<HHI", raw, offset)
                offset += 8
                edges.append((source, output, dest))
                if dest == len(nodes):
                    visit()
                if dest >= len(nodes):
                    raise ValueError("Invalid destination")

        visit()
        if len(nodes) != int.from_bytes(raw[1:5], "little"):
            raise ValueError("Invalid state count")
        count = unpack_from("<H", raw, offset + 1)[0]
        offset += 3
        symbols = {}
        for _ in range(count):
            key = unpack_from("<H", raw, offset)[0]
            offset += 2
            end = raw.index(0, offset)
            symbols[key] = raw[offset:end].decode()
            offset = end + 1
        self.nodes = [
            (final, [(symbols[x], symbols[y], dest) for x, y, dest in edges])
            for final, edges in nodes
        ]

    @lru_cache(maxsize=120000)
    def forms(self, word):
        """Return sorted lowercase candidates for an unmarked Latin form."""
        results = set()
        for variant in {word.lower(), word.capitalize()}:
            paths = [(0, "")]
            for character in variant:
                paths = [
                    (dest, prefix + output)
                    for state, prefix in paths
                    for source, output, dest in self.nodes[state][1]
                    if source == character
                ]
                if not paths:
                    break
            results.update(value.lower() for state, value in paths if self.nodes[state][0])
        return tuple(sorted(results))
