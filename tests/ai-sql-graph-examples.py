"""Reexecute the thirteen added Python/SQL blocks bound to included receipts.

Requires Pydantic. The historical graph receipt records the separate real Neo4j
run; this script does not start a graph service or claim to rerun Cypher.
"""
from contextlib import redirect_stdout
import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[1]
E=ROOT/'docs/releases/2026-12-05-ai-sql-graph-evidence'
rows=[]
for phase in ['cross-bank-prerequisite-review-01','cross-bank-sql-prerequisite-review-02']:
    native=json.loads((E/(phase+'-native.json')).read_text(encoding='utf-8'))
    for row in native['python_blocks']:
        text=(ROOT/'content/tracks/ai-eng/library'/(row['slug']+'.md')).read_text(encoding='utf-8')
        blocks=re.findall(r'^```python\n(.*?)^```',text,re.M|re.S)
        matches=[code for code in blocks if hashlib.sha256(code.encode()).hexdigest()==row['code_sha256']]
        assert len(matches)==1,(phase,row)
        output=io.StringIO()
        with redirect_stdout(output):exec(compile(matches[0],row['slug'],'exec'),{'__name__':'course_block'})
        rows.append(dict(slug=row['slug'],code_sha256=row['code_sha256'],passed=True))
assert len(rows)==13

# Exercise the prerequisite in a new private repository with synthetic secrets.
with tempfile.TemporaryDirectory(prefix='learning-os-git-env-') as folder:
    p=Path(folder).resolve()
    assert p.parent==Path(tempfile.gettempdir()).resolve() and p.name.startswith('learning-os-git-env-')
    subprocess.run([sys.executable,'-m','venv',str(p/'.venv'),'--without-pip'],check=True,timeout=60)
    interpreter=p/'.venv'/('Scripts/python.exe' if os.name=='nt' else 'bin/python')
    actual=subprocess.check_output([str(interpreter),'-c','import sys;print(sys.executable)'],text=True).strip()
    assert Path(actual).resolve()==interpreter.resolve()
    (p/'.gitignore').write_text('.venv/\n.env\n__pycache__/\n*.pyc\npractice-output/\n')
    (p/'.env').write_text('LLM_API_KEY=api_fake_DO_NOT_LOG\n')
    (p/'clean_tickets.py').write_text("print('offline fixture')\n")
    subprocess.run(['git','-C',str(p),'init','-q'],check=True,capture_output=True)
    subprocess.run(['git','-C',str(p),'add','.gitignore','clean_tickets.py'],check=True,capture_output=True)
    tracked=subprocess.check_output(['git','-C',str(p),'ls-files'],text=True).splitlines()
    assert tracked==['.gitignore','clean_tickets.py']
    assert subprocess.check_output([str(interpreter),str(p/'clean_tickets.py')],text=True).strip()=='offline fixture'
    text=(ROOT/'content/tracks/ai-eng/library/git-env-practice.md').read_text(encoding='utf-8')
    code=re.findall(r'^```python\n(.*?)^```',text,re.M|re.S)[0]
    env=dict(os.environ,APP_MODE='offline',LLM_API_KEY='api_fake_DO_NOT_LOG')
    result=subprocess.run([str(interpreter),'-c',code],env=env,capture_output=True,text=True,check=True)
    assert 'api_fake_DO_NOT_LOG' not in result.stdout+result.stderr and "'has_key': True" in result.stdout
    env['APP_MODE']='live';env.pop('LLM_API_KEY')
    failed=subprocess.run([str(interpreter),'-c',code],env=env,capture_output=True,text=True)
    assert failed.returncode!=0 and 'Missing LLM_API_KEY' in failed.stderr
print(json.dumps(dict(passed=True,added_python_sql_blocks=len(rows),git_environment_prerequisite_verified=True,cypher_reexecuted=False,production_writes=0)))
