"""Check the published mixes or attach one to its unchanged, verified rerender.
Usage: python review_audio.py DIRECTORY [--render REPLAY_DIR --scene reserve --output fresh.mp4]
Never accepts a different cut. A changed action needs a new mix.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import imageio_ffmpeg as ff

ROOT = Path(__file__).resolve().parent
STUDY = ROOT.parent
def need(value, reason):
    if not value:
        raise ValueError(reason)
def data(path):
    return json.loads(path.read_text('utf-8-sig'))
def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for buf in iter(lambda: f.read(524288), b''):
            h.update(buf)
    return h.hexdigest()
def ffmpeg(*args):
    return subprocess.check_output([ff.get_ffmpeg_exe(), '-nostdin', '-hide_banner',
        '-v', 'error', '-xerror', '-threads', '1', *map(str, args)])
def stream(path, track):
    return ffmpeg('-i', path, '-map', '0:'+track+':0', '-c', 'copy', '-f',
                  'hash', '-hash', 'sha256', '-').decode().strip().split('=')[-1]
def check(path, item):
    need(sha(path) == item['sha256'], 'Unexpected release file: '+path.name)
    need(stream(path, 'v') == item['visual_sha256'], 'Unexpected picture')
    need(stream(path, 'a') == item['public_aac_sha256'] == item['original_aac_sha256'],
         'Different AAC mix')
    pcm = ffmpeg('-i', path, '-vn', '-ar', '48000', '-ac', '1', '-f', 's16le', '-')
    need(hashlib.sha256(pcm).hexdigest() == item['decoded_pcm_sha256'],
         'PCM differs. Check the FFmpeg build and decoder.')
    print('PASS', path.name, item['frames'], 'frames / AAC + decoded PCM')
def match_replay(replay, source, out, item):
    scene = item['scene']
    need(out.suffix.lower()=='.mp4' and not out.exists(), 'Choose an unused .mp4 output')
    meta = data(replay/'movie.json')
    tag = {'contact':'first','riposte':'prior','second':'latest','drawout':'return'}.get(scene, scene)
    old = data(ROOT/'tests'/(tag+'-film.json'))
    for k in ['scenes', 'samples', 'fps']:
        need(meta[k] == old[k], 'Changed cut: '+k)
    need(meta['preview'] == data(ROOT/'data/public-pages.json')[scene]['sha256'], 'Different page')
    picture = replay/('preview.mp4' if scene in ('contact','riposte') else 'silent.mp4')
    need(sha(picture) == meta['sha'] and stream(picture, 'v') == item['visual_sha256'],
         'The rendered video differs. Use the provided reference or review new cues by hand.')
    ffmpeg('-n', '-i', picture, '-i', source, '-map', '0:v:0', '-map', '1:a:0',
           '-map_metadata', '-1', '-map_chapters', '-1', '-c', 'copy', '-movflags', '+faststart', out)
    need(stream(out, 'v') == item['visual_sha256'] and stream(out, 'a') == item['original_aac_sha256'],
         'Stream mismatch after remux')
    print('PASS verified picture + previous review audio:', out.name)
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('directory', type=Path)
    ap.add_argument('--scene')
    ap.add_argument('--render', type=Path)
    ap.add_argument('--output', type=Path)
    ap.add_argument('--all', action='store_true', help='require all ten review clips')
    args = ap.parse_args()
    need((not args.output and not args.render) or (args.output and args.render and args.scene),
         'Provide --render, --scene and --output together')
    need(not (args.all and args.scene), 'Choose --all or --scene')
    table = {r['scene']: r for r in data(STUDY/'clips/manifest.json') if r['scene']}
    seen = 0
    for record in data(STUDY/'checks/audio.json'):
        scene = record['scene']
        if args.scene and args.scene != scene:
            continue
        src = args.directory / table[scene]['file']
        if not src.is_file() and not (args.scene or args.all):
            continue
        check(src, record)
        if args.render:
            match_replay(args.render, src, args.output, record)
        seen += 1
    need(seen and (not args.all or seen == 10), 'No matching clips or incomplete directory')
    print('Verified', seen, 'review mix(es)')
if __name__ == '__main__':
    main()
