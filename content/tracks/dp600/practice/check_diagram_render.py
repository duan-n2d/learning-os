"""Source-fixture adapter for remaining tracks;all rendering uses the actual app."""
import argparse,importlib.util,sys,yaml
from pathlib import Path

TRACKS=Path(__file__).resolve().parents[2]
helper=TRACKS/'ai-eng/practice/check_diagram_render.py'
spec=importlib.util.spec_from_file_location('remaining_track_diagram_audit',helper)
engine=importlib.util.module_from_spec(spec);spec.loader.exec_module(engine)

def main():
    parser=argparse.ArgumentParser(add_help=False)
    parser.add_argument('--track',choices=['dp600','kafka','sysdesign'],required=True)
    args,rest=parser.parse_known_args();root=TRACKS/args.track
    track=yaml.safe_load((root/'track.yaml').read_text(encoding='utf-8'))
    base=engine.lesson_data
    def lessons(_):
        result=base(root)
        for lesson in result:
            lesson['id']=args.track+'/'+lesson['slug'];lesson['track_id']=args.track;lesson['track_name']=track['name']
        return result
    engine.lesson_data=lessons
    sys.argv=[sys.argv[0]]+rest
    engine.main()

if __name__=='__main__':main()
