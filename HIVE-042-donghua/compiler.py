import json, argparse, math
from pathlib import Path

def validate_semantics(pack):
    errors=[]; seen={}; ids=set()
    lib=pack['library']; limit=pack.get('character_limit',3)
    for s in pack['shots']:
        sid=s.get('id','?')
        def err(msg): errors.append(f'{sid}: {msg}')
        for k in ('id','scene','duration','characters','setting','camera','action','dialogue','subtitle','negative'):
            if k not in s: err('missing '+k)
        if sid in ids: err('duplicate shot id')
        ids.add(sid)
        d=s.get('duration',0)
        if not isinstance(d,(int,float)) or isinstance(d,bool) or not 0<d<=10: err('invalid duration'); d=0
        chars=s.get('characters',[])
        if len(chars)>limit: err('character limit exceeded')
        names=set()
        for c in chars:
            name=c.get('id'); costume=c.get('costume')
            if name in names: err('duplicate character')
            names.add(name)
            if name not in lib['characters']: err('unknown character'); continue
            if costume not in lib['costumes']: err('unknown costume')
            if c.get('appearance') != lib['characters'][name]: err('appearance drift')
            key=(s.get('scene'),name)
            if key in seen and seen[key]!=costume and not c.get('costume_change'): err('costume conflict')
            seen[key]=costume
        for k in ('setting','camera'):
            if s.get(k) not in lib[k+'s']: err('unknown '+k)
        for k in ('beginning','middle','end'):
            if not s.get('action',{}).get(k): err('missing action '+k)
        for line in s.get('dialogue',[]):
            if line.get('speaker') not in names: err('missing or unknown speaker')
            if not line.get('text'): err('missing dialogue text')
        if len(s.get('subtitle',''))>d*pack.get('subtitle_chars_per_second',8): err('subtitle too long')
    return errors

def structural_errors(value, schema, path="pack"):
    """Validate the exact JSON Schema subset used by schema.json."""
    kind = schema.get("type")
    types = {"object": dict, "array": list, "string": str, "boolean": bool,
             "integer": int, "number": (int, float)}
    if kind and (not isinstance(value, types[kind]) or
                 (kind in ("integer", "number") and isinstance(value, bool))):
        return [f"{path}: expected {kind}"]
    errors = []
    if kind == "object":
        props = schema.get("properties", {})
        for key in schema.get("required", []):
            if key not in value: errors.append(f"{path}: missing {key}")
        for key, item in value.items():
            rule = props.get(key, schema.get("additionalProperties", True))
            if rule is False: errors.append(f"{path}: unexpected {key}")
            elif isinstance(rule, dict): errors.extend(structural_errors(item, rule, f"{path}.{key}"))
    elif kind == "array":
        for i, item in enumerate(value):
            label = item.get("id", i) if isinstance(item, dict) else i
            errors.extend(structural_errors(item, schema["items"], f"{path}[{label}]"))
    elif kind == "string" and len(value) < schema.get("minLength", 0):
        errors.append(f"{path}: empty string")
    elif kind in ("number", "integer"):
        if not math.isfinite(value) or value < schema.get("minimum", -math.inf) or value <= schema.get("exclusiveMinimum", -math.inf) or value > schema.get("maximum", math.inf):
            errors.append(f"{path}: invalid duration" if path.endswith(".duration") else f"{path}: out of range")
    return errors

def validate(pack):
    schema = json.loads(Path(__file__).with_name("schema.json").read_text(encoding="utf-8"))
    errors = structural_errors(pack, schema)
    # Semantic checks can still report independent defects in a structurally
    # imperfect fixture, but never crash on malformed input.
    try:
        errors.extend(validate_semantics(pack))
    except (KeyError, TypeError, AttributeError, ValueError, OverflowError):
        if not errors: errors.append("pack: malformed structure")
    return list(dict.fromkeys(errors))

def compile_pack(pack):
    errors=validate(pack)
    if errors: raise ValueError('\n'.join(errors))
    lib=pack['library']; out=[]
    def fmt(x): return json.dumps(x,ensure_ascii=False,sort_keys=True)
    for s in pack['shots']:
        out.append('\n'.join([f"SHOT {s['id']} | {s['duration']} seconds",'LOCKED CHARACTERS: '+fmt([{'id':c['id'],'appearance':lib['characters'][c['id']],'costume':lib['costumes'][c['costume']]} for c in s['characters']]),'SETTING: '+fmt(lib['settings'][s['setting']]),'CAMERA: '+fmt(lib['cameras'][s['camera']]),'ACTION: '+fmt(s['action']),'DIALOGUE: '+fmt(s['dialogue']),'SUBTITLE: '+s['subtitle'],'NEGATIVE: '+s['negative']]))
    return '\n\n'.join(out)+'\n'

def main():
    p=argparse.ArgumentParser(); p.add_argument('pack'); p.add_argument('-o','--output'); a=p.parse_args()
    try:
        result=compile_pack(json.loads(Path(a.pack).read_text()))
        if a.output: Path(a.output).write_text(result)
        else: print(result,end='')
    except (ValueError,KeyError,TypeError,AttributeError,OSError) as e: p.exit(1,f'Invalid pack: {e}\n')
if __name__=='__main__': main()
