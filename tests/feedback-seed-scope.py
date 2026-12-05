"""Apply generated seed SQL to a private D1 export in memory; report counts only."""
import argparse,hashlib,json,sqlite3
from pathlib import Path
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--before',type=Path,required=True);parser.add_argument('--seed',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    root=Path(__file__).resolve().parents[1];manifest=json.loads((root/'docs/releases/2026-12-05-feedback.json').read_text(encoding='utf-8'))
    selected={'ai-eng/'+Path(p).stem for p in manifest['source_sha256']}
    db=sqlite3.connect(':memory:');db.executescript(args.before.read_text(encoding='utf-8-sig'))
    tables=[r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")]
    def snapshot(table):
        cols=[r[1] for r in db.execute('PRAGMA table_info("'+table+'")')]
        rows=[dict(zip(cols,row)) for row in db.execute('SELECT * FROM "'+table+'"')]
        if table in ['articles','concepts']:rows=[{k:v for k,v in row.items() if k not in ['updated_at','created_at']} for row in rows]
        if table=='articles':rows=[row for row in rows if row['id'] not in selected]
        if table=='content_concepts':rows=[row for row in rows if not(row['content_type']=='article' and row['content_id'] in selected)]
        return sorted(json.dumps(row,sort_keys=True,ensure_ascii=False) for row in rows)
    old={t:snapshot(t) for t in tables}
    ids_before={t:{r[0] for r in db.execute('SELECT id FROM '+t)} for t in ['cards','questions','lessons','learn_lessons','articles']}
    db.executescript(args.seed.read_text(encoding='utf-8-sig'))
    for t in tables:assert old[t]==snapshot(t), 'Seed changes unrelated table: '+t
    for t in ['cards','questions','lessons','learn_lessons']:assert ids_before[t]=={r[0] for r in db.execute('SELECT id FROM '+t)},t
    article_ids={r[0] for r in db.execute('SELECT id FROM articles')}
    assert ids_before['articles']<=article_ids and article_ids-ids_before['articles']==set(manifest['new_article_ids'])
    assert db.execute('PRAGMA foreign_key_check').fetchall()==[]
    result=dict(passed=True,tables_unchanged_except_selected_articles_and_their_concept_links=len(tables),new_articles=len(article_ids-ids_before['articles']),existing_article_ids_removed=0,card_question_path_learn_ID_changes=0,learner_tables_unchanged=True,backup_sha256=hashlib.sha256(args.before.read_bytes()).hexdigest())
    args.output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result));db.close()
if __name__=='__main__':main()
