import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from latmor import Macronizer

class Tests(unittest.TestCase):
    def test_synthetic(self):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder) / 'tiny.a'
            # Two states with parallel arcs mapping a to a or ā.
            raw = bytes.fromhex('61 02000000 00 0200 0100 0100 01000000 01 0000 0200 0100 01000000 01 0200 0100 6100 0200 c48100')
            p.write_bytes(raw)
            with self.assertRaises(ValueError):
                Macronizer(p)
            with patch('latmor.EXPECTED', hashlib.sha256(raw).hexdigest()):
                m = Macronizer(p)
                self.assertEqual(m.forms('A'), ('a','ā'))
                self.assertEqual(m.forms('ab'), ())
                self.assertEqual(m.forms(''), ())

if __name__ == '__main__':
    unittest.main()
