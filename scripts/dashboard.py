from pathlib import Path
import json
from statistics import mean
import streamlit as st
import chromadb

BASE = Path(__file__).resolve().parent.parent


def render_dashboard():
    st.header('Engineering Dashboard')
    st.caption('EZMBAI v0.9.0 | Meteorological Technical Support Platform')
    try:
        collection = chromadb.PersistentClient(path=str(BASE / 'vector_db')).get_collection('ezmbai_knowledge')
        count = collection.count()
        metadata = collection.get(include=['metadatas'])['metadatas'] or []
        documents = len({m['source'] for m in metadata if m and m.get('source')})
    except Exception as exc:
        count = documents = None
        st.warning(f'Knowledge database unavailable: {exc}')
    a,b = st.columns(2)
    a.metric('Knowledge documents', documents if documents is not None else 'Unavailable')
    b.metric('Knowledge chunks', count if count is not None else 'Unavailable')
    try:
        report = json.loads((BASE / 'reports' / 'qa_local.json').read_text(encoding='utf-8'))
        summary = report['summary']
        results = report['results']
        passed, failed, errors = (summary[k] for k in ('PASS','FAIL','ERROR'))
        total = passed + failed + errors
        a,b,c = st.columns(3)
        a.metric('Local QA passed', f'{passed}/{total}')
        b.metric('Failed', failed)
        c.metric('Execution errors', errors)
        st.caption(f"Report timestamp: {report.get('timestamp', 'Unknown')}")
        st.info(report.get('scope', 'Local QA only'))
        rows = []
        for item in results:
            r = item.get('retrieval', {})
            rows.append({'ID': item.get('id'), 'Test': item.get('title'), 'Status': item.get('status'), 'Standard (s)': r.get('standard', {}).get('seconds'), 'Advanced (s)': r.get('advanced', {}).get('seconds')})
        for mode in ('Standard (s)', 'Advanced (s)'):
            values = [r[mode] for r in rows if isinstance(r[mode], (int,float))]
            if values:
                st.metric(f'Mean retrieval: {mode}', f'{mean(values):.3f} s')
        st.dataframe(rows, width='stretch', hide_index=True)
        st.download_button('Download local QA report', json.dumps(report, indent=2), 'qa_local.json', 'application/json')
    except (OSError, ValueError, KeyError, TypeError) as exc:
        st.warning(f'QA report unavailable or invalid: {exc}')
    st.caption('Local smoke tests do not establish LLM accuracy or security.')
