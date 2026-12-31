"""Bounded Excel COM probe of a harmless fixture, isolated from user workbooks."""
from pathlib import Path
import csv
import gc
import hashlib
import io
import json
import os
import site
import subprocess
import threading
import time

site.addsitedir(os.environ['PYTHONPATH'])
import win32api
import pythoncom
import win32com.client
import win32con
import win32event
import win32process

OUT = Path(__file__).resolve().parents[1]/'practice/runtime-evidence/b4-safety-prerequisite-review'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    target = OUT/'excel-consumer-python.json'
    xlsx = OUT/'excel-text-python.xlsx'
    assert not target.exists() and not xlsx.exists()
    csv_path = (OUT/'spreadsheet-demo.csv').resolve()
    text_path = (OUT/'import-text-demo.txt').resolve()
    assert not text_path.exists()
    text_path.write_bytes(csv_path.read_bytes())
    assert list(csv.reader(io.StringIO(csv_path.read_text(encoding='utf-8')))) == [['label','value'],['demo','=1+1']]
    tasks = subprocess.check_output(['tasklist.exe','/FI','IMAGENAME eq EXCEL.EXE','/FO','CSV','/NH']).decode(errors='replace')
    prior = {int(row[1]) for row in csv.reader(io.StringIO(tasks)) if row and row[0].lower() == 'excel.exe'}
    app = win32com.client.DispatchEx('Excel.Application')
    _, pid = win32process.GetWindowThreadProcessId(app.Hwnd)
    assert pid not in prior, 'Refuse an existing Excel process'
    handle = win32api.OpenProcess(win32con.PROCESS_TERMINATE | win32con.SYNCHRONIZE,False,pid)
    stage = ['created']

    def progress(name):
        stage[0] = name
        (OUT/'excel-python-progress.json').write_text(json.dumps(dict(stage=name,owned_pid=pid))+'\n',encoding='utf-8')

    def timeout():
        # Handle binds the original process object; no PID-reuse/global Excel kill.
        win32api.TerminateProcess(handle,124)
        (OUT/'excel-python-timeout.json').write_text(json.dumps(dict(passed=False,stage=stage[0],timeout_seconds=60,owned_pid=pid))+'\n',encoding='utf-8')
        os._exit(124)

    timer = threading.Timer(60,timeout)
    timer.daemon = True
    timer.start()
    cases, book = [], None
    try:
        app.Visible = False
        app.DisplayAlerts = False
        app.EnableEvents = False
        app.AskToUpdateLinks = False
        app.AutomationSecurity = 3
        version,build = str(app.Version),str(app.Build)
        for mode in ['general_csv','field_info_csv','field_info_txt','literal_workbook','xlsx_reopen']:
            progress('open_'+mode)
            if mode == 'literal_workbook':
                book = app.Workbooks.Add()
                text_cell = book.Worksheets(1).Cells(2,2)
                text_cell.NumberFormat = '@'
                text_cell.Value2 = '=1+1'
                del text_cell
            elif mode == 'xlsx_reopen':
                book = app.Workbooks.Open(str(xlsx.resolve()),UpdateLinks=0,ReadOnly=True)
            else:
                kwargs = dict(Filename=str(text_path if mode == 'field_info_txt' else csv_path),Origin=65001,StartRow=1,DataType=1,
                              TextQualifier=1,ConsecutiveDelimiter=False,Tab=False,Semicolon=False,Comma=True)
                if mode in ['field_info_csv','field_info_txt']:
                    variant = win32com.client.VARIANT
                    array_type = pythoncom.VT_ARRAY | pythoncom.VT_VARIANT
                    kwargs['FieldInfo'] = variant(array_type,[variant(array_type,[1,2]),variant(array_type,[2,2])])
                app.Workbooks.OpenText(**kwargs)
                book = app.ActiveWorkbook
            progress('inspect_'+mode)
            cell = book.Worksheets(1).Cells(2,2)
            row = dict(mode=mode,has_formula=bool(cell.HasFormula),value=cell.Value2,
                       text=str(cell.Text),number_format=str(cell.NumberFormat))
            cases.append(row)
            del cell
            if mode == 'literal_workbook':
                progress('save_text_xlsx')
                book.SaveAs(str(xlsx.resolve()),FileFormat=51)
            progress('close_'+mode)
            book.Close(SaveChanges=False)
            book = None
        observations = dict(excel_version=version,excel_build=build,cases=cases,helper_sha256=sha(Path(__file__)))
        (OUT/'excel-observations.json').write_text(json.dumps(observations,indent=2)+'\n',encoding='utf-8')
        assert cases[0]['has_formula'] and cases[0]['value'] == 2,cases
        assert all(not row['has_formula'] and row['value'] == '=1+1' for row in cases[3:]),cases
        result = dict(passed=True,excel_version=version,excel_build=build,cases=cases,
                      csv_sha256=sha(csv_path),identical_text_file_sha256=sha(text_path),xlsx_sha256=sha(xlsx),helper_sha256=sha(Path(__file__)),
                      macro_automation_disabled=True,external_link_updates_disabled=True,
                      attempted_import_text_not_counted_as_mitigation=True,
                      personal_workbooks_opened=0,production_database_writes=0,
                      limits='One harmless formula and one Excel build/import path; not all consumers, locales, formulas or CSV save/reopen cycles.')
    finally:
        progress('quit_owned_excel')
        if book is not None:
            book.Close(SaveChanges=False)
        app.Quit()
        del book, app
        gc.collect()
    exited = win32event.WaitForSingleObject(handle,5000) == win32event.WAIT_OBJECT_0
    timer.cancel()
    handle.Close()
    assert exited,'Owned Excel process remains live'
    result['owned_excel_process_exited'] = True
    target.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,excel_version=version,excel_build=build,cases=len(cases),owned_excel_process_exited=True)))


if __name__ == '__main__':
    main()
