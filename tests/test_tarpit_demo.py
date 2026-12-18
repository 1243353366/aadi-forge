import unittest
from forge.tarpit_demo import simulate,MAX_STEPS,MAX_SIMULATED_DELAY_S
class T(unittest.TestCase):
 def test_bounds(self):
  r=simulate(10000); assert r["steps_processed"]==MAX_STEPS
  assert r["simulated_delay_s"]<=MAX_SIMULATED_DELAY_S
  assert r["executed"]==0 and r["real_credentials"]==0
  assert r["instruction_channel"]=="data_not_system"
if __name__=="__main__": unittest.main()
