"""Seeley W. Mudd's inscriptions: the bronze name over the campus door and the school's title beside it.
  blender -b --python tools/blender/b_mudd.py -- assets/models"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ["ONLY"] = "-"            # import the letter maker without making its own list
import letters
letters.make("txt_mudd_name", (["SEELEY W MUDD BUILDING"], .088, 1.86, 1, 1.12, .006, "BRONZE"))
letters.make("txt_mudd_fu1", (["THE", "FU FOUNDATION", "SCHOOL"], .072, 1.02, .118, 1.02, .003, "BRONZE"))
letters.make("txt_mudd_fu2", (["ENGINEERING"], .072, 1.02, 1, 1.02, .003, "BRONZE"))
letters.make("txt_mudd_fu3", (["APPLIED SCIENCE"], .072, 1.16, 1, 1.02, .003, "BRONZE"))
letters.make("txt_mudd_of", (["OF"], .042, 1, 1, 1.02, .003, "BRONZE"))
letters.make("txt_mudd_and", (["AND"], .042, 1, 1, 1.02, .003, "BRONZE"))
letters.make("txt_mudd_dock", (["LOADING DOCK", "NO PARKING"], .16, 2.4, .27, 1.05, .002, "SIGN"))
letters.make("txt_mudd_500", (["500 WEST 120TH STREET"], .16, 3.3, 1, 1.15, .012, "BRONZE"))
