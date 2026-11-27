from pathlib import Path
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

BASE_DIR = Path(__file__).resolve().parent.parent
KNOWLEDGE_DIR = BASE_DIR / 'knowledge_base'
MANIFEST = KNOWLEDGE_DIR / 'sources.json'
MAX_BYTES = 5 * 1024 * 1024
SOURCES = {}
def add(category, repo, branch, files):
    for name, path in files.items():
        SOURCES[name] = (category, [f'https://raw.githubusercontent.com/{repo}/{b}/{path}' for b in branch.split('|')])

add('meteorology','ecmwf/cfgrib','master|main',{'cfgrib.rst':'README.rst'})
add('meteorology','ecmwf/eccodes','develop|master',{'eccodes.md':'README.md'})
add('data_access','ecmwf/ecmwf-opendata','main|master',{'ecmwf_opendata.md':'README.md'})
add('data_access','ecmwf/ecmwf-datastores-client','main|master',{'ecmwf_datastores.md':'README.md'})
add('data_access','ecmwf/cdsapi','master|main',{'cdsapi.md':'README.md','cdsapi_example.py.txt':'example-era5.py'})
add('meteorology','ecmwf/metview-python','main|master|develop',{'metview.md':'README.md'})
add('meteorology','ecmwf/earthkit-data','main|develop',{'earthkit_data.md':'README.md'})
add('meteorology','ecmwf/earthkit-regrid','main|develop',{'earthkit_regrid.md':'README.md'})
add('meteorology','ecmwf/eccodes-python','develop|main|master',{'eccodes_python.md':'README.md'})
add('meteorology','ecmwf/climetlab','main|master',{'climetlab.md':'README.md'})
add('data_formats','Unidata/netcdf4-python','master|main',{'netcdf4_python.md':'README.md'})
add('data_formats','Unidata/netcdf-c','main|master',{'netcdf_c.md':'README.md'})
add('python','pydata/xarray','main',{'xarray.md':'README.md',**{f'xarray_{n}.rst':f'doc/user-guide/{n}.rst' for n in ['io','indexing','combining','dask','weather-climate','terminology','data-structures','computation','reshaping']}})
add('python','python/cpython','3.13',{'python_exceptions.rst':'Doc/tutorial/errors.rst','python_venv.rst':'Doc/library/venv.rst','python_os.rst':'Doc/library/os.rst','python_pathlib.rst':'Doc/library/pathlib.rst','python_socket.rst':'Doc/library/socket.rst','python_ssl.rst':'Doc/library/ssl.rst','python_logging.rst':'Doc/library/logging.rst','python_traceback.rst':'Doc/library/traceback.rst','python_builtin_exceptions.rst':'Doc/library/exceptions.rst','python_shutil.rst':'Doc/library/shutil.rst','python_json.rst':'Doc/library/json.rst','python_csv.rst':'Doc/library/csv.rst'})
add('network','psf/requests','main',{'requests_quickstart.rst':'docs/user/quickstart.rst','requests_advanced.rst':'docs/user/advanced.rst','requests_api.rst':'docs/api.rst'})
add('network','urllib3/urllib3','main',{'urllib3_user_guide.rst':'docs/user-guide.rst','urllib3_advanced.rst':'docs/advanced-usage.rst'})
add('network','curl/curl','master',{'curl_errors.md':'docs/libcurl/libcurl-errors.md','curl_tls.md':'docs/SSLCERTS.md','curl_proxy.md':'docs/cmdline-opts/proxy.md','curl_timeout.md':'docs/cmdline-opts/connect-timeout.md','curl_retry.md':'docs/cmdline-opts/retry.md'})
add('linux','mkerrisk/man-pages','master',{'linux_path_resolution.txt':'man7/path_resolution.7','linux_credentials.txt':'man7/credentials.7','linux_open.txt':'man2/open.2','linux_chmod.txt':'man2/chmod.2','linux_stat.txt':'man2/stat.2','linux_access.txt':'man2/access.2'})
add('linux','coreutils/coreutils','master',{'linux_coreutils.texi.txt':'doc/coreutils.texi'})

def fetch(entry):
    name,(category,urls)=entry
    errors=[]
    with requests.Session() as session:
        session.mount('https://', HTTPAdapter(max_retries=Retry(total=2,backoff_factor=0.5,status_forcelist=[429,500,502,503,504],allowed_methods=['GET'])))
        for url in urls:
            try:
                with session.get(url,timeout=(10,30),stream=True) as response:
                    response.raise_for_status()
                    data=bytearray()
                    for block in response.iter_content(65536):
                        data.extend(block)
                        if len(data)>MAX_BYTES: raise ValueError('Document exceeds size limit')
                    content=bytes(data)
                    if not content.strip() or b'\x00' in content: raise ValueError('Empty or binary document')
                    content.decode('utf-8')
                    if content.lstrip().lower().startswith((b'<!doctype html',b'<html')): raise ValueError('Unexpected HTML')
                    return name,category,response.url,content,None
            except (requests.RequestException,ValueError) as exc:
                errors.append(f'{url}: {exc}')
    return name,category,None,None,'; '.join(errors)

def atomic_write(path,data):
    tmp=path.with_name(path.name+'.tmp')
    tmp.write_bytes(data)
    tmp.replace(path)

def main():
    KNOWLEDGE_DIR.mkdir(parents=True,exist_ok=True)
    manifest=json.loads(MANIFEST.read_text(encoding='utf-8')) if MANIFEST.exists() else {}
    counts={'new':0,'updated':0,'unchanged':0,'failed':0}
    print(f'EZMBAI Documentation Downloader v0.6.0 | {len(SOURCES)} candidate sources')
    with ThreadPoolExecutor(max_workers=4) as pool:
        for name,category,url,content,error in pool.map(fetch,SOURCES.items()):
            if error:
                counts['failed']+=1
                print(f'FAILED {name}: {error}',flush=True)
                continue
            target=KNOWLEDGE_DIR/name
            checksum=hashlib.sha256(content).hexdigest()
            old=manifest.get(name,{})
            same=target.exists() and hashlib.sha256(target.read_bytes()).hexdigest()==checksum
            status='unchanged' if same else ('updated' if target.exists() else 'new')
            if not same: atomic_write(target,content)
            now=datetime.now(timezone.utc).isoformat()
            manifest[name]={**old,'source_url':url,'category':category,'downloaded_at':old.get('downloaded_at',now) if same else now,'checked_at':now,'sha256':checksum,'size_bytes':len(content)}
            atomic_write(MANIFEST,json.dumps(manifest,indent=2,ensure_ascii=False).encode('utf-8'))
            counts[status]+=1
            print(f'{status.upper():10} {name} ({len(content):,} bytes)',flush=True)
    print('\nDownload summary:',json.dumps(counts,indent=2))
    print('Manifest entries:',len(manifest))
    print('Existing documents preserved on download failure.')

if __name__=='__main__':
    main()
