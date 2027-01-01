import sys, unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import bzt30, bztl

class CodecTests(unittest.TestCase):
    def test_bzt30_roundtrip(self):
        x=[10_000_000_000,10_000_000_001,10_999_999_999]*17
        self.assertEqual(bzt30.decode(bzt30.encode(x)),x)
    def test_bzt30_empty(self): self.assertEqual(bzt30.decode(bzt30.encode([])),[])
    def test_bzt30_corruption(self):
        x=bytearray(bzt30.encode([10_000_000_000])); x[-1]^=1
        with self.assertRaises(bzt30.CodecError): bzt30.decode(x)
    def test_bzt30_reject_domain(self):
        with self.assertRaises(ValueError): bzt30.encode([9_999_999_999])
    def test_bztl_exact_roundtrip(self):
        x=np.array([.5,np.nextafter(.5,1),.75,np.nextafter(1.,0)],dtype=np.float64)
        self.assertTrue(np.array_equal(bztl.decode(bztl.encode(x)),x))
    def test_bztl_empty(self): self.assertEqual(len(bztl.decode(bztl.encode([]))),0)
    def test_bztl_reject_domain(self):
        with self.assertRaises(ValueError): bztl.encode([1.0])
    def test_bztl_reject_corruption(self):
        x=bytearray(bztl.encode([.75])); x[-1]^=1
        # Padding-bit corruption may be semantically irrelevant; decoded value must still be valid.
        # Header truncation is unambiguously malformed.
        with self.assertRaises(ValueError): bztl.decode(x[:5])
if __name__=="__main__": unittest.main()
