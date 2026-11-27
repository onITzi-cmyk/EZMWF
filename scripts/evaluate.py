"""EZMBAI v0.8.0: local smoke tests; no external LLM calls."""
import json
import time
from pathlib import Path
from datetime import datetime, timezone
from scripts.diagnostics import analyze_diagnostics
from scripts.retrieve import retrieve_knowledge, retrieve_advanced

BASE = Path(__file__).resolve().parent.parent

def main():
    cases = json.loads((BASE / 'tests/test_cases.json').read_text())
    results = []
    for case in cases:
        start = time.perf_counter()
        result = {'id': case['id'], 'title': case['title']}
        try:
            d = analyze_diagnostics(case['text'])
            safe = d['sanitized_text']
            categories = {x['category'] for x in d['detected_categories']}
            privacy = all(secret not in json.dumps(d) for secret in case['forbidden'])
            classification = set(case['expected_categories']) <= categories
            retrieval = {}
            for name, fn in [('standard', lambda: retrieve_knowledge(safe, top_k=8)),
                             ('advanced', lambda: retrieve_advanced(safe, d, top_k=8, per_query=4))]:
                t = time.perf_counter()
                hits = fn()
                expected = case['expected_source_contains']
                retrieval[name] = {'seconds': round(time.perf_counter()-t, 3),
                    'chunks': len(hits), 'sources': [x['source'] for x in hits],
                    'expected_source_found': any(expected.lower() in x['source'].lower() for x in hits) if expected else None}
            result.update(classification_pass=classification if case['expected_categories'] else None,
                          privacy_pass=privacy if case['forbidden'] else None,
                          categories=sorted(categories), retrieval=retrieval,
                          status='PASS' if classification and privacy else 'FAIL')
        except Exception as exc:
            result.update(status='ERROR', error_type=type(exc).__name__)
        result['seconds'] = round(time.perf_counter()-start, 3)
        results.append(result)
        print(f"{case['id']} | {case['title']} | {result['status']} | {result['seconds']} s", flush=True)
    summary = {s: sum(r['status']==s for r in results) for s in ('PASS','FAIL','ERROR')}
    report = {'timestamp': datetime.now(timezone.utc).isoformat(), 'summary': summary,
              'scope': 'Local smoke tests only. Source hits are proxies, not relevance judgments. LLM accuracy, injection resistance and dialogue retention require separate tests.', 'results': results}
    out = BASE / 'reports' / 'qa_local.json'
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(report, indent=2), encoding='utf-8')
    print('\nQA Summary:', summary)
    print('Report:', out)
    return 1 if summary['FAIL'] or summary['ERROR'] else 0

if __name__ == '__main__':
    raise SystemExit(main())
