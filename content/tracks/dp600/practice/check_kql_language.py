"""Compile private C# harness and bind source KQL with the official language package;not a Kusto engine."""
from pathlib import Path
import hashlib,json,os,re,shutil,subprocess,tempfile
import yaml

R=Path(__file__).resolve().parents[1]
E=R/'practice/runtime-evidence'


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    cases=[]
    path=R/'library/kql-real-time-intelligence.md'
    blocks=re.findall(r'```kusto\n(.*?)```',path.read_text(encoding='utf-8'),re.S)
    for number,query in enumerate(blocks,1):
        cases.append(dict(Name='library-block-'+str(number),Source='library/'+path.name,Query=query,ExpectErrors=number==2))
    deck=yaml.safe_load((R/'decks/dp600-rti-kql.yaml').read_text(encoding='utf-8'))
    for number,row in enumerate(deck['cards'],1):
        if row.get('example'):
            cases.append(dict(Name='rti-card-'+str(number),Source='decks/dp600-rti-kql.yaml#'+str(number),Query=row['example'],ExpectErrors=False))
    for name,number in [('prepare-3',1),('prepare-4',10)]:
        doc=yaml.safe_load((R/'questions'/(name+'.yaml')).read_text(encoding='utf-8'))
        q=doc['questions'][number-1]
        cases.append(dict(Name=name+'-q'+str(number),Source='questions/'+name+'.yaml#'+str(number),Query=q['options'][q['answer']],ExpectErrors=False))
    for name,query,errors in [('split-argmax','Devices | summarize arg_max(Timestamp, *) by DeviceId',False),
        ('split-timechart','Telemetry | where Timestamp > ago(1d) | summarize avg(Temp) by bin(Timestamp, 15m) | render timechart',False),
        ('proposed-rolling-90-day-upper-bound','Orders | where OrderDate > ago(90d) and OrderDate <= now()',False),
        ('unknown-column','Events | where MissingColumn > 0',True),
        ('datetime-versus-duration-accepted-not-a-rolling-filter','Orders | where OrderDate == 90d',False),
        ('case-sensitive-name','events | count',True),
        ('broken-syntax','Events | where Timestamp >',True)]:
        cases.append(dict(Name=name,Source='reviewer-only diagnostic control',Query=query,ExpectErrors=errors))
    cache=Path(tempfile.gettempdir())/'learning-os-kusto-language-12.4.1'
    cache.mkdir(exist_ok=True)
    env=os.environ.copy();env.update(DOTNET_CLI_TELEMETRY_OPTOUT='1',DOTNET_SKIP_FIRST_TIME_EXPERIENCE='1',DOTNET_GENERATE_ASPNET_CERTIFICATE='false',
        DOTNET_CLI_HOME=str(cache/'cli'),NUGET_PACKAGES=str(cache/'packages'))
    with tempfile.TemporaryDirectory(prefix='learning-os-kql-bind-') as temporary:
        root=Path(temporary)
        (root/'Review.csproj').write_text('<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup><OutputType>Exe</OutputType><TargetFramework>net10.0</TargetFramework><ImplicitUsings>enable</ImplicitUsings></PropertyGroup><ItemGroup><PackageReference Include="Microsoft.Azure.Kusto.Language" Version="12.4.1" /></ItemGroup></Project>',encoding='utf-8')
        (root/'NuGet.Config').write_text('<configuration><packageSources><clear/><add key="nuget.org" value="https://api.nuget.org/v3/index.json"/></packageSources></configuration>',encoding='utf-8')
        shutil.copyfile(R/'practice/KqlReview.cs',root/'Program.cs')
        (root/'cases.json').write_text(json.dumps(cases),encoding='utf-8')
        command=['dotnet','run','--project',str(root/'Review.csproj'),'--',str(root/'cases.json'),str(E/'kql-language-raw.json')]
        process=subprocess.run(command,cwd=root,env=env,capture_output=True,timeout=150)
        log=process.stdout+process.stderr;(E/'kql-language-build-run.log').write_bytes(log)
        assert process.returncode==0,log.decode('utf-8',errors='replace')
        result=json.loads((E/'kql-language-raw.json').read_text(encoding='utf-8'))
        assert result['Passed'] and all(row['Passed'] for row in result['Cases'])
        dll=Path(result['AssemblyPath']);assembly_sha=sha(dll)
        metadata=(cache/'packages/microsoft.azure.kusto.language/12.4.1/.nupkg.metadata')
        package_info=json.loads(metadata.read_text(encoding='utf-8'))
    files=['library/kql-real-time-intelligence.md','decks/dp600-rti-kql.yaml','questions/prepare-3.yaml','questions/prepare-4.yaml']
    receipt=dict(passed=True,scope='Official Microsoft Kusto.Language syntax and semantic binding;not KQL query execution',
        package='Microsoft.Azure.Kusto.Language',package_version='12.4.1',nuget_metadata=package_info,
        assembly_version=result['AssemblyVersion'],assembly_sha256=assembly_sha,case_count=len(cases),cases=result['Cases'],
        command=command,exit_code=process.returncode,log='practice/runtime-evidence/kql-language-build-run.log',log_sha256=hashlib.sha256(log).hexdigest(),
        raw_output='practice/runtime-evidence/kql-language-raw.json',raw_output_sha256=sha(E/'kql-language-raw.json'),
        source_sha256={p:sha(R/p) for p in files},helper_sha256={p:sha(R/p) for p in ['practice/KqlReview.cs','practice/check_kql_language.py']},
        existing_source_block_with_errors=['library/kql-real-time-intelligence.md:block2'],fixture_directory_removed=True,
        kusto_cluster_executed=False,fabric_executed=False,dax_engine_executed=False,source_edits=0,project_database_writes=0,seeded=False,deployed=False)
    (E/'kql-language-check.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,cases=len(cases),source_block_expected_error=True,kusto_cluster_executed=False)))


if __name__=='__main__':main()
