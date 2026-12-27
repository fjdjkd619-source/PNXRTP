#!/usr/bin/env python3
"""Check that the 62-section ledger covers the unabridged specification without assigning readiness from counts."""
import csv,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];spec=(ROOT/'PNXRTP_FULL_COMPLETION_SPEC.md').read_text();titles=[(int(i),t.strip()) for i,t in re.findall(r'^## (\d+)\. (.+)$',spec,re.M)]
rows=list(csv.DictReader((ROOT/'R16_SECTION_EVIDENCE.tsv').open(),delimiter='\t'))
if [r['section'] for r in rows]!=[str(i) for i in range(1,63)] or [(str(i),t) for i,t in titles]!=[(r['section'],r['requirement_section']) for r in rows]:sys.exit('spec headings and ledger do not match')
if any(not r[k].strip() for r in rows for k in ('priority','evidence_state','coverage','verified_here','remaining_or_reason','evidence')):sys.exit('empty scope/evidence')
for r in rows:
 if r['coverage'] not in ('OPEN','PROCESS','MANUAL_GATE'):sys.exit('invalid coverage')
 for f in r['evidence'].split(';'):
  p=ROOT/f
  if not p.is_file() or not p.resolve().is_relative_to(ROOT):sys.exit('missing local evidence file: '+f)
print('62/62 spec sections mapped; each scoped claim linked to present evidence. No readiness percentage computed from section/test counts.')
