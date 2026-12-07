"""Execute the published shopping/schedule examples using exact money arithmetic."""
from pathlib import Path
from decimal import Decimal
from datetime import date,datetime
import json
R=Path(__file__).resolve().parents[1];E=R/'practice/runtime-evidence'
case=json.loads((R/'practice/study-session-fixture.json').read_text(encoding='utf-8'))
assert case['fictional']
i=case['invoice'];notebooks=i['notebook_quantity']*Decimal(i['notebook_unit_price'])
mass_units=Decimal(i['apple_mass_grams'])/500
apples=mass_units*Decimal(i['apple_price_per_500g']);total=notebooks+apples
change=Decimal(i['payment'])-total
assert total==Decimal(i['expected_total']) and change==Decimal(i['expected_change'])
other=Decimal(case['comparison']['other_shop_notebook_unit_price'])
difference=other-Decimal(i['notebook_unit_price'])
assert difference==Decimal(case['comparison']['expected_price_difference']) and difference>0
s=case['schedule'];day=date.fromisoformat(s['date'])
assert day.isoweekday()==s['expected_iso_weekday']
def clock(value):return datetime.strptime(value,'%H:%M')
early=(clock(s['start'])-clock(s['arrival'])).total_seconds()/60
duration=(clock(s['end'])-clock(s['start'])).total_seconds()/60
assert early==s['expected_early_minutes'] and duration==s['expected_duration_minutes']
study=[]
for row in case['study_schedules']:
 minutes=row['weeks']*row['sessions_per_week']*row['minutes_per_session']
 assert minutes==row['expected_total_minutes']
 hours,rest=divmod(minutes,60);study.append({'minutes':minutes,'hours':hours,'remaining_minutes':rest})
invoice=(R/'library/money-shopping-and-practice.md').read_text(encoding='utf-8')
schedule=(R/'library/dates-schedules-and-practice.md').read_text(encoding='utf-8')
plan=(R/'library/study-plan-and-evidence.md').read_text(encoding='utf-8')
assert 'tổng 35 tệ' in invoice and 'tiền thừa 65 tệ' in invoice and 'táo 10 tệ (1 kg)' in invoice
assert 'trước 5 phút' in schedule and '90 phút' in schedule and '07/12/2026' in schedule
assert '23 giờ 20 phút' in plan and '13 giờ 20 phút' in plan
report={'passed':True,'fictional':True,'invoice':{'notebooks':str(notebooks),'apple_500g_units':str(mass_units),'apples':str(apples),'total':str(total),'change':str(change)},'price_difference':str(difference),'schedule':{'iso_weekday':day.isoweekday(),'early_minutes':early,'duration_minutes':duration},'study_schedules':study,'scope':'Arithmetic and calendar checks against the published fictional exercise;not Chinese pronunciation/handwriting grading or live prices','seeded':False}
(E/'final-practice-check.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
