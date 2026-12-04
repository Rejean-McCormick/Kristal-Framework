import importlib.util
import json
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools/v11'))
from qualify_batch_local import run_batch, main


def cases():
    e=ROOT/'examples/v11'
    base={k:str(e/f'{n}.example.json') for k,n in [('registry','identity-registry'),('graph','semantic-graph'),('crosswalk','external-crosswalk')]}
    return [dict(base,id='lex',lexicons=[str(e/'lexicon-fr.example.json')]),
            dict(base,id='catalog',catalog=str(e/'dictionaries/catalog.json'),locales=['fr','en','fr-CA']),
            dict(base,id='bad',graph=str(e/'missing.json'),lexicons=[str(e/'lexicon-fr.example.json')])]


def test_mixed_batch(tmp_path):
    m=tmp_path/'cases.json'; m.write_text(json.dumps(cases()))
    out=tmp_path/'report.json'
    assert main([str(m),'--output',str(out)])==1
    result=json.loads(out.read_text())
    assert result['qualification']=='NOT_ESTABLISHED'
    assert result['publication_authorized'] is False
    assert [r['status'] for r in result['cases']]==['PASS_NATIVE_CHECK','PASS_NATIVE_CHECK','CHECK_NOT_PASSED']
    assert result['cases'][1]['native_report']['graph']['coverage_by_locale']
    import pytest
    with pytest.raises(SystemExit): main([str(m),'--output',str(out)])


def test_identity_tampered(tmp_path):
    row=cases()[0]; graph=json.loads(Path(row['graph']).read_text()); graph['entities'].append('KQ999999')
    target=tmp_path/'bad.json'; target.write_text(json.dumps(graph)); row['graph']=str(target)
    m=tmp_path/'cases.json'; m.write_text(json.dumps([row]))
    assert run_batch(m)['cases'][0]['status']=='CHECK_NOT_PASSED'
