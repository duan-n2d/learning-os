"""Remaining-track adapter for Markdown/DOMPurify/CSS;never writes D1."""
import argparse,importlib.util,sys,yaml
from pathlib import Path

TRACKS=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('remaining_track_library_audit',TRACKS/'en/practice/check_library_render.py')
engine=importlib.util.module_from_spec(spec);spec.loader.exec_module(engine)

def main():
    parser=argparse.ArgumentParser(add_help=False);parser.add_argument('--track',choices=['dp600','kafka'],required=True)
    args,rest=parser.parse_known_args();root=TRACKS/args.track
    track=yaml.safe_load((root/'track.yaml').read_text(encoding='utf-8'))
    engine.ROOT=root;base=engine.article
    def article(path):
        item=base(path);item['id']=args.track+'/'+path.stem;item['track_id']=args.track;item['track_name']=track['name']
        return item
    engine.article=article;sys.argv=[sys.argv[0]]+rest;engine.main()

if __name__=='__main__':main()
