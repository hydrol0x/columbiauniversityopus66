"""The Schapiro Center's own part, the donor's name cut into the corner beside the steps:  blender -b --python tools/blender/b_cepsr.py -- assets/models"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ["ONLY"] = "-"            # import the letter maker without making its own list
import letters
plain = letters.mx.mat; letters.mx.mat = lambda n: plain(n, (92, 94, 100))      # the cut letters are filled with dark paint
letters.make("txt_schapiro", (["Morris A. Schapiro"], .105, 1.27, 1, 1.08, .004, "LIMESTONE"))
