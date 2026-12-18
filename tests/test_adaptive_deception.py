import unittest
from forge.adaptive_deception import simulate,MAX_ROUNDS
class T(unittest.TestCase):
 def test_bounds(self):
  r=simulate(999); assert r["rounds"]==MAX_ROUNDS and not r["outbound_flood"] and r["executed"]==0
if __name__=="__main__": unittest.main()
