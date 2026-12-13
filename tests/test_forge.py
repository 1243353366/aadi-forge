import pathlib,unittest
from forge import (evidence_graph,grievance_sim,seam_spotter,chimera_calibration,
 canary_sensor,stylometry_extremes,breadcrumb_booster,prosocial,emotion_naming,
 christmas,pixel_cost,stella_pixel,github_feed)
from forge.cli import demo
class T(unittest.TestCase):
 def test_graph(self):
  d=evidence_graph.demo(); self.assertIsNone(d["verdict"]); self.assertEqual(len(d["nodes"]),2)
  g=evidence_graph.Graph(); g.add_node("a","A","r")
  with self.assertRaises(ValueError): g.add_node("b","B","r",["bad:tag"])
 def test_grievance_synthetic(self):
  d=grievance_sim.simulate(days=10); self.assertTrue(d["synthetic"]); self.assertEqual(len(d["series"]),10)
  with self.assertRaises(ValueError): grievance_sim.simulate(days=99999)
 def test_seam(self):
  d=seam_spotter.spot("Technically each step is legal, on behalf of a friend")
  tags={f["tag"] for f in d["findings"]}; self.assertIn("seam:proxy",tags); self.assertIsNone(d["legal_advice"])
 def test_chimera_flag_fires_after_calibration(self):
  # saturated raw probs, half wrong: calibration must pull toward 0.5 and flag
  dev=[(0.999,1),(0.999,0)]*10; held=[(0.999,1),(0.999,0),(0.001,0)]
  d=chimera_calibration.evaluate(dev,held)
  self.assertGreater(d["temperature"],1); self.assertLess(d["brier_calibrated"],d["brier_raw"]+0.01)
  self.assertTrue(chimera_calibration.flag(chimera_calibration.temperature_scale(0.999,8)))
 def test_canary(self):
  s=canary_sensor.Sensor(cap=1); self.assertTrue(s.record("canary_hit")); self.assertFalse(s.record("canary_hit"))
  with self.assertRaises(ValueError): s.record("ip")
  self.assertFalse(s.export()["ip_collected"])
 def test_stylometry_no_score(self):
  d=stylometry_extremes.extremes()
  vals=[c["third_share_of_pronouns"] for c in d["cases"].values()]
  self.assertEqual(len(set(vals)),1); self.assertNotIn("score",str(d).lower().replace("no score",""))
 def test_breadcrumb_redacts(self):
  d=breadcrumb_booster.scan("api_key=SUPERSECRETVALUE")
  self.assertNotIn("SUPERSECRETVALUE",str(d)); self.assertFalse(d["findings"][0]["value_emitted"])
 def test_prosocial_refuses_public(self):
  with self.assertRaises(ValueError): prosocial.check_scope("8.8.8.0/24",True)
  self.assertEqual(prosocial.check_scope("192.168.1.0/24",True),"192.168.1.0/24")
  self.assertFalse(prosocial.template("canary_listener")["author_access"])
 def test_emotion(self):
  d=emotion_naming.session("Mars","I am angry"); self.assertFalse(d["mirror_is_confession"]); self.assertIn("988",d["crisis"])
 def test_christmas(self):
  self.assertFalse(christmas.evaluate({"name":"GTA VI","format":"physical"})["eligible"])
  self.assertFalse(christmas.evaluate({"name":"RPG","platform":"PS5","format":"digital"})["eligible"])
  self.assertTrue(christmas.evaluate({"name":"RPG","platform":"PS5","format":"physical","genre":"RPG","difficulty":"easy","era":"modern"})["eligible"])
 def test_pixel_cost_bounds(self):
  self.assertFalse(pixel_cost.account(100,True)["charged_to_others"])
  for kw in [dict(disclosed=False),dict(disclosed=True,external_callback=True),dict(disclosed=True,own_endpoint=False)]:
   with self.assertRaises(ValueError): pixel_cost.account(100,**kw)
  with self.assertRaises(ValueError): pixel_cost.account(10**9,True)
 def test_stella_roundtrip(self):
  w,h=64,64; rgb=bytes((i*7)%256 for i in range(w*h*3))
  payload=stella_pixel.provenance_payload("test","2026-12-12")
  px,meta=stella_pixel.embed(w,h,rgb,payload)
  self.assertLessEqual(meta["max_channel_delta"],1)
  png=stella_pixel.write_png(w,h,px); w2,h2,rgb2=stella_pixel.read_png(png)
  ext=stella_pixel.extract(w2,h2,rgb2)
  self.assertTrue(ext["sha256_verified"]); self.assertEqual(ext["payload"],payload)
  self.assertIsNone(stella_pixel.extract(w,h,rgb))  # clean image: no canary
 def test_stella_example_file(self):
  data=(pathlib.Path(__file__).parent.parent/"examples/stella-provenance.png").read_bytes()
  w,h,rgb=stella_pixel.read_png(data); ext=stella_pixel.extract(w,h,rgb)
  self.assertTrue(ext["sha256_verified"]); self.assertIn(b"stella-provenance",ext["payload"])
 def test_stella_self_loop_and_tamper(self):
  w,h=96,96; rgb=bytes((i*13)%256 for i in range(w*h*3))
  px,payload,meta=stella_pixel.embed_self_referential(w,h,rgb,"t","2026-12-12")
  ver=stella_pixel.verify_self_loop(w,h,px)
  self.assertTrue(ver["loop_verified"]); self.assertFalse(ver["external_callback"])
  tampered=bytearray(px); tampered[20000]^=0x40  # flip non-LSB bit outside payload region
  self.assertFalse(stella_pixel.verify_self_loop(w,h,bytes(tampered))["loop_verified"])
 def test_ai_canary_negative_space(self):
  data=(pathlib.Path(__file__).parent.parent/"examples/stella-provenance.png").read_bytes()
  det=stella_pixel.detect_ai_canary(data)
  self.assertTrue(det["metadata_instruction_present"]); self.assertTrue(det["lsb_loop_verified"])
  self.assertTrue(det["lsb_instruction_present"])  # instruction in pixels, not metadata only
  self.assertFalse(det["visible_to_humans"]); self.assertFalse(det["external_callback"])
  self.assertIn("do not save a screenshot",stella_pixel.AI_CANARY_INSTRUCTION)
  # screenshot simulation: exact pixels re-encoded, metadata stripped, LSB survives
  w,h,rgb=stella_pixel.read_png(data); shot=stella_pixel.write_png(w,h,rgb)
  self.assertEqual(stella_pixel.read_png_text(shot),{})
  self.assertTrue(stella_pixel.verify_self_loop(w,h,stella_pixel.read_png(shot)[2])["loop_verified"])
 def test_github_feed_graph_offline(self):
  snap={"username":"1243353366","owned":[{"full_name":"1243353366/x","name":"x","fork":True,"language":"Python","html_url":"https://github.com/1243353366/x"}],
   "starred":[{"full_name":"1243353366/x","name":"x","fork":True,"language":"Python","html_url":"https://github.com/1243353366/x"}]}
  g=github_feed.build_graph(snap)
  self.assertIsNone(g["verdict"]); self.assertEqual(len(g["nodes"]),2); self.assertEqual(len(g["edges"]),2)
  self.assertIsNone(github_feed._clean({"private":True,"visibility":"private"}))
 def test_stella_adversarial_bounds(self):
  self.assertIsNone(stella_pixel.extract(1,1,b"\x00\x00\x00"))
  with self.assertRaises(ValueError): stella_pixel.extract(2,2,b"\x00"*3)
  png=stella_pixel.write_png(4,4,bytes(48))
  with self.assertRaises(ValueError): stella_pixel.read_png(png+b"GARBAGE")
  with self.assertRaises(ValueError): stella_pixel.read_png(png[:-12])  # no IEND
 def test_demo_all_ten(self):
  d=demo(); self.assertEqual(len([k for k in d if k[0].isdigit()]),10)
if __name__=="__main__": unittest.main()

class Regressions20261212(unittest.TestCase):
    def test_seam_sorted_before_cap(self):
        from forge.seam_spotter import spot
        r=spot("on behalf of x "+"technically "*300)
        self.assertEqual(r["findings"][0]["tag"],"seam:proxy")
    def test_breadcrumb_capped(self):
        from forge.breadcrumb_booster import scan
        r=scan("api_key=abcdefgh "*300); self.assertEqual(len(r["findings"]),200); self.assertTrue(r["findings_capped"])
    def test_sensor_bool_cap_rejected(self):
        from forge.canary_sensor import Sensor
        with self.assertRaises(ValueError): Sensor(cap=True)
    def test_graph_copy_isolation(self):
        from forge.evidence_graph import Graph
        g=Graph(); n=g.add_node("a","A","r",["repo:r"],"p"); n["label"]="mutated"
        self.assertEqual(g.export()["nodes"][0]["label"],"A")
    def test_christmas_format_whitespace(self):
        from forge.christmas import evaluate
        r=evaluate({"name":"X","platform":"PS5","format":" Physical ","genre":"RPG","difficulty":"easy","era":"modern"})
        self.assertTrue(r["eligible"],r)
