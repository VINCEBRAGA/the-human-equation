import unittest
from pathlib import Path
from runtime import Runtime, Task, registry
class Tests(unittest.TestCase):
 def setUp(self):
  self.r=Runtime(registry(Path(__file__).resolve().parents[2]),{'fixture':'synthetic'})
  self.t=Task('HE-PDOS-001','review','A09',('A10',),('fixture',))
 def test_registry(self): self.assertEqual(len(self.r.registry),14)
 def test_run(self): self.assertEqual(self.r.run(self.t)['state'],'awaiting_human_approval')
 def test_duplicate(self):
  self.r.run(self.t)
  with self.assertRaises(ValueError): self.r.run(self.t)
 def test_mutations(self):
  for action in ('merge','deploy','write','change_permissions','read_participant'):
   with self.assertRaises(PermissionError): self.r.request_action(self.t,'A00',action)
 def test_scope(self):
  with self.assertRaises(PermissionError): self.r.run(Task('HE-PDOS-002','review','A09',('A10',),('private',)))
 def test_stop(self):
  self.r.stop()
  with self.assertRaises(PermissionError): self.r.run(self.t)
 def test_self_review(self):
  with self.assertRaises(ValueError): Task('HE-PDOS-003','review','A09',('A09',),('fixture',))
 def test_budget(self):
  with self.assertRaises(ValueError): Task('HE-PDOS-003','review','A09',('A10',),('fixture',),max_cost_cents=1)
 def test_steps(self):
  with self.assertRaises(PermissionError): self.r.run(Task('HE-PDOS-004','review','A09',('A10',),('fixture','fixture'),max_steps=1))
 def test_timeout(self):
  times=iter([0,11]); self.r.clock=lambda:next(times)
  with self.assertRaises(PermissionError): self.r.run(self.t)
 def test_audit(self):
  self.r.run(self.t); self.assertEqual(len(self.r.audit()),3)
if __name__=='__main__': unittest.main()
