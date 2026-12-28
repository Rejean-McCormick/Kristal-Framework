import importlib.util,json,tempfile,unittest
from pathlib import Path
file=Path(__file__).resolve().parents[1]/'tools/v11/documentary_companion.py'
spec=importlib.util.spec_from_file_location('companion',file);c=importlib.util.module_from_spec(spec);spec.loader.exec_module(c)
class CompanionTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.body='Lead passage.\n| birth_date = 1950\n==Career==\nA qualifying passage.\n==Africa==\nA specific population.'
        path=Path(self.tmp.name)/'body.txt';path.write_bytes(self.body.encode())
        self.docs={'s':{'path':path,'sha256':c.sha(path.read_bytes()),'qids':{'Q1'},'language':'en'}}
    def fact(self,quote,ctx,pid='P569',obj=None):
        return {'source_id':'s','subject_id':'Q1','predicate':pid,'object':obj or {'type':'date','value':'1950'},'statement':'example','quote':quote,'start_offset':self.body.index(quote),'context':ctx}
    def test_verified_locator_only(self):
        f=self.fact('| birth_date = 1950',{'champ_source':'birth_date','qualification':'approximate'})
        self.assertEqual(c.split_context(f,self.body),({'qualification':'approximate'},{'champ_source':'birth_date'}))
        f['predicate']='P570';self.assertEqual(c.split_context(f,self.body)[1],{})
        f=self.fact('A qualifying passage.',{'provenance':{'section':'Career'},'time':{'start':'1950','precision':'year'}})
        self.assertEqual(c.split_context(f,self.body)[1],{'provenance':{'section':'Career'}})
        f=self.fact('A specific population.',{'section':'Africa'});self.assertEqual(c.split_context(f,self.body)[1],{})
    def test_partial_precision_and_tamper(self):
        f=self.fact('| birth_date = 1950',{'champ_source':'birth_date','condition':'estimated'})
        rows=[{'ordinal':0,'proposal':f,'reason':'partial date'}]
        packet=c.packet(self.docs,[f],{'P569'},[],rows)
        self.assertEqual(packet['records'][0]['descriptor']['object']['date']['precision'],'year')
        self.assertEqual(packet['records'][0]['proposal'],f)
        self.assertEqual(c.validate(packet,self.docs,[f],{'P569'},[],rows)['companion_only_occurrences'],1)
        packet['records'][0]['descriptor']['object']['date']['precision']='day'
        with self.assertRaises(ValueError):c.validate(packet,self.docs,[f],{'P569'},[],rows)
        with self.assertRaises(ValueError):c.packet(self.docs,[f],{'P569'},[],[])
    def test_date_lexical(self):
        self.assertEqual(c.date_descriptor('1999-02')['precision'],'month')
        self.assertEqual(c.date_descriptor('2000-02-29')['precision'],'day')
        self.assertIsNone(c.date_descriptor('1999-02-29'))
    def test_changed_source_refused(self):
        self.docs['s']['path'].write_text('different')
        with self.assertRaisesRegex(ValueError,'digest changed'):c.packet(self.docs,[],set(),[],[])
if __name__=='__main__':unittest.main()
