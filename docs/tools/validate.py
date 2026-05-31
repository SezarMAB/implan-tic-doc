#!/usr/bin/env python3
import json, os, sys, glob

ROOT = '/home/sezar/projects/implantic/docs/implant-dataset'
mans = sorted([d for d in os.listdir(ROOT) if os.path.isdir(os.path.join(ROOT, d))])
report = {"manufacturers": [], "totals": {}, "warnings": []}
T = dict(implants=0, components=0, rules=0, sources=0, images=0, warnings=0)

def load(p):
    try:
        with open(p) as f: return json.load(f), None
    except Exception as e:
        return None, str(e)

def img_paths(obj):
    out = []
    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in ('images','image') and isinstance(v, dict):
                    for vv in v.values():
                        if isinstance(vv, str) and vv.endswith('.png'): out.append(vv)
                        elif isinstance(vv, list):
                            out.extend([x for x in vv if isinstance(x, str) and x.endswith('.png')])
                elif isinstance(v,str) and v.endswith('.png'): out.append(v)
                else: walk(v)
        elif isinstance(o, list):
            for it in o: walk(it)
    walk(obj); return out

for m in mans:
    md = os.path.join(ROOT, m)
    entry = {"manufacturer_slug": m, "files": {}, "implant_count":0,"component_count":0,
             "source_count":0,"rule_count":0,"image_files_on_disk":0,"missing_images":[],
             "dup_ids":[],"bad_mm":[],"json_errors":[]}
    data = {}
    for fn in ("sources.json","implants.json","prosthetic_components.json","compatibility_matrix.json"):
        p = os.path.join(md, fn)
        if not os.path.exists(p):
            entry["json_errors"].append(f"missing {fn}"); continue
        d, err = load(p)
        if err: entry["json_errors"].append(f"{fn}: {err}"); continue
        data[fn] = d
        entry["files"][fn] = True
    impl = data.get("implants.json",{}).get("implants",[])
    comp = data.get("prosthetic_components.json",{}).get("components",[])
    rules = data.get("compatibility_matrix.json",{}).get("compatibility",[])
    srcs = data.get("sources.json",{}).get("sources",[])
    entry["implant_count"]=len(impl); entry["component_count"]=len(comp)
    entry["rule_count"]=len(rules); entry["source_count"]=len(srcs)
    # rule sub-count: count evidence rules
    rule_evi = sum(len(r.get("rules",[])) for r in rules) if rules else 0
    entry["rule_evidence_count"]=rule_evi
    # id uniqueness
    ids = [x.get("id") for x in (impl+comp+rules) if x.get("id")]
    seen=set()
    for i in ids:
        if i in seen: entry["dup_ids"].append(i)
        seen.add(i)
    # numeric mm check
    for it in impl:
        for k in ("diameter_mm","length_mm","platform_diameter_mm"):
            v=it.get(k)
            if v is not None and not isinstance(v,(int,float)):
                entry["bad_mm"].append(f"{it.get('id')}:{k}={v}")
    # source refs present
    no_ref=[x.get("id") for x in impl if not x.get("source_references")]
    if no_ref: entry["implants_without_source_ref"]=no_ref
    # images on disk + missing links
    disk = glob.glob(os.path.join(md,"images","**","*.png"), recursive=True)
    entry["image_files_on_disk"]=len(disk)
    for obj in (impl, comp):
        for it in obj:
            for ip in img_paths(it):
                full=os.path.join(md, ip)
                if not os.path.exists(full): entry["missing_images"].append(ip)
    T["implants"]+=entry["implant_count"]; T["components"]+=entry["component_count"]
    T["rules"]+=rule_evi; T["sources"]+=entry["source_count"]; T["images"]+=len(disk)
    report["manufacturers"].append(entry)

report["totals"]=T
print(json.dumps(report, indent=2))
