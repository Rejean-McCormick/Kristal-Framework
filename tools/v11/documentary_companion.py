"""Experimental, noncanonical documentary companion for V11 candidates.

The adopted V11 graph and its compatibility lock are not changed. Every record
retains the complete proposal; descriptors expose precision and unresolved context.
"""
import hashlib, json, re
from pathlib import Path
from jsonschema import Draft202012Validator
from datetime import date

FORMAT='kristal.experimental.documentary-companion/0.1'
SCHEMA=Path(__file__).resolve().parents[2]/'schemas/experimental/documentary-companion-0.1.schema.json'
Q=re.compile(r'Q[1-9][0-9]*\Z')
P=re.compile(r'P[1-9][0-9]*\Z')
HEADING=re.compile(r'^\s*(={2,6})\s*(.*?)\s*\1\s*$',re.M)
FIELD=re.compile(r'^\s*\|\s*([A-Za-z][A-Za-z0-9_ ]*)\s*=')
SECTION_KEYS={'section','section_source'}
FIELD_KEYS={'champ_source','champ_infobox','infobox_field'}
NEUTRAL_SECTIONS={'introduction','lead','infobox','biography','early life','life','career','academic career','education','research','history','awards','honours','honors','publications','personal life','references','external links','further reading','abstracting and indexing','see also','background','overview'}
# The field must agree with the predicate, and be physically present at the
# quoted passage. Unknown fields, semantic headings, and mixed notes stay put.
FIELD_PID={'birth_date':{'P569'},'birth_place':{'P19'},'death_date':{'P570'},'death_place':{'P20'},'citizenship':{'P27'},'nationality':{'P27'},'fields':{'P101'},'field':{'P101'},'workplaces':{'P108'},'workplace':{'P108'},'alma_mater':{'P69'},'education':{'P69'},'occupation':{'P106'},'awards':{'P166'},'doctoral_advisor':{'P184'},'doctoral_students':{'P185'},'spouse':{'P26'},'children':{'P40'}}

def encode(v):
    return json.dumps(v,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode('utf-8')

def sha(b):
    return hashlib.sha256(b).hexdigest()

def split_context(f,body):
    """Move only verified locators into evidence, on a COPY of the context."""
    ctx=f.get('context',{})
    if not isinstance(ctx,dict):raise ValueError('Invalid documentary context')
    offset=f['start_offset'];prefix=body[:offset]
    headings=[(len(m[1]),m[2].strip()) for m in HEADING.finditer(prefix)]
    active=[]
    for level,name in headings:
        while active and active[-1][0]>=level:active.pop()
        active.append((level,name))
    line=body[body.rfind('\n',0,offset)+1:body.find('\n',offset) if '\n' in body[offset:] else len(body)]
    field=FIELD.match(line) or FIELD.match(f['quote'])
    evidence={};remaining=dict(ctx)
    def verified(k,v):
        if not isinstance(v,str):return False
        if k in SECTION_KEYS:
            key=v.strip().casefold()
            return key in NEUTRAL_SECTIONS and (key in {x[1].casefold() for x in active} or (not active and key in {'introduction','lead'}))
        if k in FIELD_KEYS and field:
            actual=field[1].strip().lower().replace(' ','_');wanted=v.strip().lower().replace(' ','_')
            return actual==wanted and f['predicate'] in FIELD_PID.get(actual,set())
        return False
    for k,v in ctx.items():
        if verified(k,v):evidence[k]=remaining.pop(k)
    # New packs use an explicit provenance envelope. Still verify each locator.
    if isinstance(ctx.get('provenance'),dict):
        keep={}
        for k,v in ctx['provenance'].items():
            if verified(k,v):evidence.setdefault('provenance',{})[k]=v
            else:keep[k]=v
        if keep:remaining['provenance']=keep
        else:remaining.pop('provenance',None)
    return remaining,evidence

def date_descriptor(v):
    if not isinstance(v,str) or not re.fullmatch(r'\d{4}(?:-\d{2}(?:-\d{2})?)?',v):return None
    try:date.fromisoformat(v+('-01-01' if len(v)==4 else '-01' if len(v)==7 else ''))
    except ValueError:return None
    return {'lexical':v,'precision':{4:'year',7:'month',10:'day'}[len(v)],'calendar':'UNSPECIFIED_IN_RETURN'}

def value_descriptor(obj):
    if not isinstance(obj,dict):return {'type':'untyped'}
    result={'type':obj.get('type','untyped')}
    if obj.get('type')=='date':result['date']=date_descriptor(obj.get('value'))
    if obj.get('type')=='number':result['numeric_value']=obj.get('value')
    # Additional value members (including units) are NOT discarded or inferred.
    result['extra_keys']=sorted(set(obj)-{'type','value'})
    return result

def describe(f,body):
    semantic,evidence=split_context(f,body)
    qs=semantic.get('qualifiers',[])
    return {'object':value_descriptor(f['object']),'verified_documentary_locators':evidence,
            'semantic_context':semantic,
            'typed_qualifiers':[{'predicate':row.get('predicate'),'object':value_descriptor(row.get('object'))} for row in qs if isinstance(row,dict)] if isinstance(qs,list) else [],
            'temporal_context':semantic.get('time'),
            'unmapped_context_keys':sorted(set(semantic)-{'qualifiers','time'})}

def _check_documents(documents):
    from pathlib import Path
    bodies={}
    for sid,d in documents.items():
        raw=Path(d['path']).read_bytes()
        if sha(raw)!=d['sha256']:raise ValueError('Document digest changed: '+sid)
        bodies[sid]=raw.decode('utf-8')
    return bodies

def packet(documents,facts,allowed,proofs,deferred):
    bodies=_check_documents(documents)
    linked={}
    for rows,status in ((proofs,'GRAPH_CANDIDATE'),(deferred,'COMPANION_ONLY')):
        for row in rows:
            i=row['ordinal']
            if type(i) is not int or not 0<=i<len(facts) or i in linked or row['proposal']!=facts[i]:raise ValueError('Invalid occurrence partition')
            if status=='GRAPH_CANDIDATE' and not all(re.fullmatch(r'K[AS][1-9][0-9]*',row.get(k,'')) and row[k].startswith(k) for k in ('KA','KS')):raise ValueError('Invalid graph proof link')
            linked[i]=(row,status)
    if len(linked)!=len(facts):raise ValueError('Missing documentary occurrence')
    records=[]
    for i,f in enumerate(facts):
        row,status=linked[i];sid=f.get('source_id');scope=documents.get(sid);body=bodies.get(sid,'')
        off=f.get('start_offset');quote=f.get('quote');subject=f.get('subject_id');pid=f.get('predicate')
        valid=(scope is not None and isinstance(subject,str) and Q.fullmatch(subject) and subject in scope['qids'] and isinstance(pid,str) and P.fullmatch(pid) and pid in allowed and isinstance(quote,str) and 5<=len(quote)<=500 and type(off) is int and off>=0 and body[off:off+len(quote)]==quote)
        if not valid and status=='GRAPH_CANDIDATE':raise ValueError('Graph proof outside source scope')
        desc=describe(f,body) if valid else None
        records.append({'ordinal':i,'proposal_sha256':sha(encode(f)),'proposal':f,'source_sha256':scope['sha256'] if scope else None,'projection':status if valid else 'UNVERIFIED_INPUT','descriptor':desc,
                        'graph':{'KA':row['KA'],'KS':row['KS']} if status=='GRAPH_CANDIDATE' else None,
                        'reserve_reason':row.get('reason')})
    return {'format':FORMAT,'state':'PRIVATE_CANDIDATES_ONLY','publication_authorized':False,'canonical_admission':False,'independent_qualification':'NOT_ESTABLISHED','records':records}

def validate(result,documents,facts,allowed,proofs,deferred):
    Draft202012Validator(json.loads(SCHEMA.read_bytes())).validate(result)
    if result!=packet(documents,facts,allowed,proofs,deferred):raise ValueError('Documentary companion differs from verified inputs')
    return {'format':FORMAT,'status':'PASS_REPRESENTATION_CHECK','records':len(facts),'graph_occurrences':len(proofs),'companion_only_occurrences':sum(r['projection']=='COMPANION_ONLY' for r in result['records']),'unverified_occurrences':sum(r['projection']=='UNVERIFIED_INPUT' for r in result['records']),'publication_authorized':False,'independent_qualification':'NOT_ESTABLISHED'}
