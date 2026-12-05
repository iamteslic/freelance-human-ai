#!/usr/bin/env python3
import os, sys, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
if __name__ == "__main__":
    suite = unittest.defaultTestLoader.discover(os.path.dirname(os.path.abspath(__file__)))
    r = unittest.TextTestRunner(verbosity=2).run(suite)
    raise SystemExit(0 if r.wasSuccessful() else 1)
