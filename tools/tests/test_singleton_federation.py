from copy import deepcopy
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import validate_singleton_federation as f

S='sha256:'+'a'*64
O='b'*40

def registry():
    d={'format':f.REGISTRY,'owner':'Example-Owner','source_repository':'Example-Owner/kristal-public',
       'source_revision':O,'created_at':'2026-12-28T12:00:00+00:00','remote_checked':True,
       'parent_registry_digest':S,'repositories':{
           'kristal-math':{'baseline_commit':O,'visibility':'private','categories':['science'],
                           'members':{'math':{'tree':O,'state_ref':'urn:test:math','surface_digest':S}},
                           'provenance':{'repository':'Example-Owner/kristals-formal-sciences','commit':O}}
       }}
    d['registry_digest']=f.seal_digest(d,'registry_digest');return d

def catalog():
    d={'format':f.CATALOG,'owner':'Example-Owner','audience':'public','created_at':'2026-12-28T12:00:00+00:00','remote_checked':True,
       'count':1,'kristals':[{'slug':'math','repository':'Example-Owner/kristal-math','title':'Mathématiques','visibility':'public',
         'commit':O,'tree':O,'surface_digest':S,'state_ref':'urn:test:math','entrypoint':'kristals/math/AI_START_HERE.md','entrypoint_sha256':S,'categories':['science']}]}
    d['catalog_digest']=f.seal_digest(d,'catalog_digest');return d

class ContractTests(unittest.TestCase):
    def test_positive(self):
        f.validate(registry());f.validate(catalog())
    def test_reject_tamper(self):
        d=registry();d['created_at']='changed'
        with self.assertRaises(ValueError):f.validate(d)
    def test_reject_routes(self):
        for mode in ('wrong-member','two-members','wrong-owner','invalid-slug'):
            d=registry();r=d['repositories']['kristal-math']
            if mode=='wrong-member':r['members']['other']=r['members'].pop('math')
            elif mode=='two-members':r['members']['other']=deepcopy(r['members']['math'])
            elif mode=='wrong-owner':d['source_repository']='Not-Owner/kristal-public'
            else:
                d['repositories']['kristal-math\n']=d['repositories'].pop('kristal-math')
                r['members']['math\n']=r['members'].pop('math')
            d['registry_digest']=f.seal_digest(d,'registry_digest')
            with self.subTest(mode=mode),self.assertRaises(ValueError):f.validate(d)
    def test_reject_exposure(self):
        for mode in ('private','private-registry-digest','not-observed','wrong-entrypoint','limited-entrypoint','bad-route'):
            d=catalog();r=d['kristals'][0]
            if mode=='private':r['visibility']='private'
            elif mode=='private-registry-digest':d['registry_digest']=S
            elif mode=='not-observed':d['remote_checked']=False
            elif mode=='wrong-entrypoint':r['entrypoint']='kristals/other/AI_START_HERE.md'
            elif mode=='limited-entrypoint':r['entrypoint']='kristals/math/README.md'
            else:r['repository']='OtherOwner/kristal-math'
            d['catalog_digest']=f.seal_digest(d,'catalog_digest')
            with self.subTest(mode=mode),self.assertRaises(ValueError):f.validate(d)
    def test_local_limited_is_allowed(self):
        d=catalog();d['audience']='local-private';d['remote_checked']=False
        d['kristals'][0].update({'visibility':'private','entrypoint':'kristals/math/README.md'})
        d['catalog_digest']=f.seal_digest(d,'catalog_digest');f.validate(d)

if __name__=='__main__':unittest.main()
