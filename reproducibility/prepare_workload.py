#!/usr/bin/env python3
"""Prepare a deidentified clinical-derived workload without exporting raw patient data."""
import csv,gzip,sys, pathlib,json
from collections import Counter
root=pathlib.Path(sys.argv[1]); dest=pathlib.Path(sys.argv[2])
def rows(name):
    with gzip.open(root/(name+'.csv.gz'),'rt',encoding='utf-8',newline='') as f: yield from csv.DictReader(f)
patients={r['subject_id']:int(r['anchor_age']) for r in rows('patients')}
admissions={(r['subject_id'],r['hadm_id']):r['insurance'] or 'UNKNOWN' for r in rows('admissions')}
# Use authentic ICD codes and dictionary titles, not free-text clinical notes.
# Names and SSN-like fields are synthetic sentinels and IDs locally remapped.
titles={(r['icd_version'],r['icd_code']):r['long_title'] for r in rows('d_icd_diagnoses')}
ids={k:i+1 for i,k in enumerate(sorted(patients))}
codes=Counter(); missing=0; total=0; people=set(); encounters=set(); ins=set(); versions=Counter(); row_count=0; truncated=0; no_title=0
with dest.open('w',encoding='utf8',newline='') as f:
    for i,r in enumerate(rows('diagnoses_icd')):
        row_count+=1; key=(r['subject_id'],r['hadm_id'])
        if key not in admissions or key[0] not in patients or not r['icd_code'] or not r['icd_version']:
            missing+=1; continue
        code='ICD-'+r['icd_version']+':'+r['icd_code']; title=titles.get((r['icd_version'],r['icd_code']),'')
        if not title: no_title+=1
        text=(code+' '+title).strip().replace('\t',' ').replace('\n',' ').replace('\r',' ')
        if len(text.encode())>63: truncated+=1
        diag=text.encode()[:63].decode('utf-8','ignore'); insurance=admissions[key]
        assert len(diag.encode())<=63 and len(insurance.encode())<=31 and '\t' not in insurance
        # remap IDs; use a distinct marker per row to check masking
        name=f'SYNTH_NAME_{i:06d}'; social=f'SYN{i:08d}'
        f.write(f'{ids[key[0]]}\t{patients[key[0]]}\t{name}\t{diag}\t{social}\t{insurance}\n')
        codes[code]+=1; people.add(key[0]); encounters.add(key); ins.add(insurance); versions[r['icd_version']]+=1; total+=1
print(json.dumps(dict(source_diagnosis_rows=row_count,mapped_rows=total,excluded_rows=missing,diagnosis_fields_truncated=truncated,missing_dictionary_titles=no_title,patient_count=len(people),encounters=len(encounters),distinct_codes=len(codes),icd_versions=versions,insurance_categories=len(ins),age_min=min(patients[k] for k in people),age_max=max(patients[k] for k in people)),indent=2))
