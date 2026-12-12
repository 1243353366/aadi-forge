import json,sys
from . import (evidence_graph,grievance_sim,seam_spotter,chimera_calibration,
 canary_sensor,stylometry_extremes,breadcrumb_booster,prosocial,emotion_naming,
 christmas,pixel_cost)
def demo():
    s=canary_sensor.Sensor(); s.record("canary_hit"); s.record("legitimate_pass")
    return {
     "1_evidence_graph":evidence_graph.demo(),
     "2_grievance_sim":grievance_sim.simulate(days=5),
     "3_seam_spotter":seam_spotter.spot("Technically the rule only says X, each step is legal."),
     "4_chimera_calibration":chimera_calibration.evaluate(
        [(0.999,1),(0.999,0),(0.001,0),(0.001,1)]*5,[(0.999,1),(0.999,0),(0.5,1)]),
     "5_canary_sensor":s.export(),
     "6_stylometry_extremes":stylometry_extremes.extremes(),
     "7_breadcrumb":breadcrumb_booster.scan("token=EXAMPLEONLY123"),
     "8_prosocial":prosocial.template("local_inventory"),
     "9_emotion_naming":emotion_naming.session("Hephaestus","I am angry and I will build."),
     "10_christmas":christmas.compare(
        {"name":"Like a Dragon: Infinite Wealth","platform":"PS5","format":"physical","edition":"Standard","price":"supplied"},
        {"name":"Like a Dragon: Infinite Wealth","platform":"PS5","format":"physical","edition":"Launch","price":"supplied"}),
     "pixel_cost_simulator":pixel_cost.account(4096,disclosed=True)}
def main(argv=None):
    argv=sys.argv[1:] if argv is None else argv
    if argv and argv[0]!="demo": print("usage: python -m forge.cli demo"); return 2
    print(json.dumps(demo(),indent=2)); return 0
if __name__=="__main__": raise SystemExit(main())
