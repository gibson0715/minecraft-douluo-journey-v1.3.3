"""Check dependencies and exercise a tiny RGB -> H.264 -> real timestamps roundtrip."""
import argparse
import hashlib
import sys
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--ffmpeg',type=Path,help='Absolute path to known local FFmpeg')
    args=cli.parse_args()
    root=Path(__file__).resolve().parent
    if sys.version_info<(3,10):raise RuntimeError('Use Python 3.10 or above.')
    import av
    import finish
    jar=root/'atelier-capture-1.0.0-mc1.20.1.jar'
    with ZipFile(jar) as z:
        if z.testzip() or not {'fabric.mod.json','atelier.capture.refmap.json','atelier/capture/Recorder.class'}<=set(z.namelist()):
            raise ValueError('Wrong or corrupt capture jar')
    manifest=root/'SHA256SUMS.txt'
    if manifest.exists():
        for row in manifest.read_text('utf8').splitlines():
            expect,name=row.split('  ',1)
            p=(root/name).resolve(strict=True)
            if not p.is_relative_to(root) or hashlib.sha256(p.read_bytes()).hexdigest()!=expect:
                raise ValueError('File changed: '+name)
    if args.ffmpeg:
        exe=args.ffmpeg.resolve(strict=True)
    elif shutil.which("ffmpeg"):
        exe=Path(shutil.which("ffmpeg")).resolve()
    else:
        import imageio_ffmpeg
        exe=Path(imageio_ffmpeg.get_ffmpeg_exe()).resolve(strict=True)
    print("Python",sys.version.split()[0],"| PyAV",av.__version__)
    print(subprocess.check_output([str(exe),'-version'],timeout=10).decode(errors='replace').splitlines()[0])
    with TemporaryDirectory(prefix='dlrec-') as t:
        d=Path(t)
        # Intentionally irregular intervals; 30 Hz is not the final clock.
        cmd=[str(exe),'-hide_banner','-loglevel','error','-nostdin','-n','-f','rawvideo','-framerate','30',
             '-pixel_format','rgb24','-video_size','64x32','-i','pipe:0','-filter_threads','1','-vf',
             'vflip,scale=in_range=full:out_range=limited:out_color_matrix=bt709,format=yuv420p','-c:v','libx264',
             '-bf','0','-tune','zerolatency','-threads','1','-an',str(d/'raw.mp4')]
        subprocess.run(cmd,input=b''.join(bytes([r,48,70])*2048 for r in [13,72,163,225]),timeout=20,check=True)
        (d/'session.txt').write_text("frames=4\nskipped=0\nwidth=64\nheight=32\nreason=manual\n",'utf8')
        header="\t".join(finish.HEADER)+"\n"
        def write(values):
            (d/'frames.tsv').write_text(header+"".join(f"{i}\t{tm}\t1\t0\t0\t0\t0\t0\t0\t\t0\n" for i,tm in enumerate(values)),'utf8')
        write([0,18,18,107])
        try:finish.finish(d)
        except ValueError as exc:
            if "Time went backwards" not in str(exc):raise
        else:raise RuntimeError('Invalid timestamps accepted')
        write([0,18,91,107])
        out,m=finish.finish(d)
        if m['frames']!=4 or m['worst_ms']!=73 or m['gte50ms']!=1:raise RuntimeError('Wrong timing')
        prev=out.read_bytes()
        try:finish.finish(d)
        except ValueError:pass
        else:raise RuntimeError('Overwrite protection failed')
        if out.read_bytes()!=prev:raise RuntimeError('A previous output changed')
    print("OK | libx264, PyAV, 73 ms gap, invalid timing rejected, overwrite rejected")
    print("JVM arguments (two entries; keep the path together):")
    print("-Ddlrec.enable=true")
    print('"-Ddlrec.ffmpeg='+str(exe)+'"')
    print("For a launcher with one field per argument, remove outer quotation marks.")
if __name__=='__main__':
    try:main()
    except Exception as exc:
        print('STOP:',exc,file=sys.stderr)
        sys.exit(1)
