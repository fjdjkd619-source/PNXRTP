import importlib.util
import pathlib
import unittest
H=pathlib.Path(__file__).parent
sp=importlib.util.spec_from_file_location('view_receipt',H/'run-ordinary-retained-view.py')
mod=importlib.util.module_from_spec(sp);sp.loader.exec_module(mod)
LOG=('Opening server on 127.0.0.1:19882\n'
     'ORDINARY_VIEW_START owners=2 physicalUnion=462 visibleUnion=30 physicalRadius=10 testedViewDistance=2 noRealPlayers=true noForcedComplete=true\n'
     'ORDINARY_VIEW_PASS elapsed=200 getChunkAsyncCallbacks=30 visible=30 ready=30 readyOriginCross=5/5 returnedLeases=true actualNetworkPackets=0\n')
def v(t):return mod.verify_closed_log(t,19882)
class ClosedOrdinaryWitness(unittest.TestCase):
 def test_valid(self):self.assertEqual(v(LOG),'ORDINARY_VIEW_PASS')
 def test_disallow_late_fail(self):self.assertNotEqual(v(LOG+'ORDINARY_VIEW_RELEASE_FAILED'),v(LOG))
 def test_reject_other_dimension_scheduler_failure(self):self.assertNotEqual(v(LOG+"ERROR Chunk generation scheduler failed for level 'world'"),v(LOG))
 def test_disallow_second_verdict(self):self.assertNotEqual(v(LOG+LOG.splitlines()[-1]),v(LOG))
 def test_disallow_headless_and_wildcard(self):
  for mutation in (LOG+'Runtime smoke requesting target neighborhood',LOG.replace('127.0.0.1','0.0.0.0'),LOG+'Opening server on :::19882'):self.assertNotEqual(v(mutation),v(LOG))
 def test_require_complete(self):
  for a,b in [('ready=30','ready=24'),('=5/5','=0/5'),('getChunkAsyncCallbacks=30','getChunkAsyncCallbacks=3'),('returnedLeases=true','returnedLeases=false')]:self.assertNotEqual(v(LOG.replace(a,b)),v(LOG))
 def test_wrong_profile_or_elapsed(self):
  for x in (LOG.replace('owners=2','owners=20'),LOG.replace('physicalUnion=462','physicalUnion=50'),LOG.replace('30','5'),LOG.replace('elapsed=200','elapsed=421'),LOG.replace('Packets=0','Packets=01'),LOG.replace('ready=30','ready=5')):self.assertNotEqual(v(x),v(LOG))
 def test_late_never_passes_strict(self):
  late=LOG.replace('ORDINARY_VIEW_PASS ','ORDINARY_VIEW_DEADLINE_MISSED elapsed=420 extraObservationSeconds=180\nORDINARY_VIEW_LATE ').replace('elapsed=200','elapsed=560')
  self.assertEqual(v(late),'DIAGNOSTIC_ONLY_LATE_READY')
  self.assertNotEqual(v(late.replace('DEADLINE_MISSED','UNEXPECTED')),v(late))
  self.assertNotEqual(v(late.replace('ready=30','ready=1')),v(late))
 def test_exact_deadline(self):self.assertEqual(v(LOG.replace('elapsed=200','elapsed=420')),v(LOG))
 def test_timeout_remains_failure(self):self.assertEqual(v(LOG.replace('VIEW_PASS','VIEW_TIMEOUT').replace('ready=30','ready=0')),'ORDINARY_VIEW_TIMEOUT')
if __name__=='__main__':unittest.main()
