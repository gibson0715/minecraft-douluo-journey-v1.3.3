"""Restore real timings without re-encoding or inserting frames. Python >=3.10, PyAV 17."""
import argparse
import csv
import json
import math
import os
import statistics
import sys
import uuid
from pathlib import Path
from fractions import Fraction
os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
import av

TB=Fraction(1,90000)
HEADER="frame ms tick delta x y z yaw pitch mark read_ms".split()

def need(test, detail):
    if not test: raise ValueError(detail)

def parse(tsv, legacy=False):
    with tsv.open('r',encoding='utf-8-sig',newline='') as f:
        rows=csv.reader(f,delimiter='\t')
        if not legacy: need(next(rows,None)==HEADER,'Wrong TSV header')
        stamp=[]; marks=[]; costs=[]
        for i,row in enumerate(rows):
            need(len(row)==11 and int(row[0])==i,f'Nonconsecutive or damaged row at frame {i}')
            if legacy: need(int(row[3])==1,'Legacy duplicate frame counter is not one')
            ms=float(row[2 if legacy else 1])
            need(math.isfinite(ms) and ms>=0,'Invalid timestamp')
            pts=round(ms*90)
            if not stamp: need(pts==0,'First timestamp must be zero')
            else:need(pts>stamp[-1], f'Time went backwards or stalled at frame {i}')
            stamp.append(pts)
            if not legacy:
                need(all(math.isfinite(float(v))for v in row[2:9]+row[10:]),'Invalid camera row')
                costs.append(float(row[10]))
                if row[9]:marks.append(dict(frame=i,ms=round(ms,2),name=row[9]))
    need(len(stamp)>1,'Need two or more captured frames')
    return stamp,marks,costs

def quant(values,p):
    v=sorted(values)
    return round(v[math.ceil(len(v)*p)-1],3)

def finish(source, legacy=None, output=None):
    src=Path(source).resolve(strict=True)
    meta={}
    if legacy is None:
        need(src.is_dir(),'Pass one recording folder containing session.txt')
        need(not (src/'failed.txt').exists(),'Encoder failed. Check failed.txt and encoder.log')
        meta=dict(line.split('=',1) for line in (src/'session.txt').read_text('utf8').splitlines())
        movie=src/'raw.mp4'; table=src/'frames.tsv'
        need(int(meta['skipped'])>=0,'Invalid skip count')
    else:
        movie=src;table=Path(legacy).resolve(strict=True)
    dst=Path(output).resolve() if output else movie.with_name('review.mp4')
    report=dst.with_suffix('.json')
    need(dst.suffix.lower()=='.mp4' and not dst.exists() and not report.exists(),'Use a NEW output.mp4 and report name')
    stamp,marks,costs=parse(table,legacy is not None)
    if meta:need(int(meta['frames'])==len(stamp),'Session and TSV counts disagree')
    diff=[b-a for a,b in zip(stamp,stamp[1:])]
    dt=[d/90 for d in diff]
    durations=diff+[int(statistics.median(diff))]
    dst.parent.mkdir(parents=True,exist_ok=True)
    tmp=dst.with_name('.capture-'+uuid.uuid4().hex+'.mp4')
    temp_report=tmp.with_suffix('.json')
    try:
        with av.open(str(movie)) as source_video:
            need(len(source_video.streams)==1 and len(source_video.streams.video)==1,'Requires a single silent video track')
            vi=source_video.streams.video[0]
            need(vi.codec_context.name=='h264' and not vi.has_b_frames,'Requires H.264, no B frames')
            w,h=vi.width,vi.height
            if meta: need((w,h)==(int(meta['width']),int(meta['height'])),'Wrong resolution')
            n=0
            with av.open(str(tmp),'w',options={'movflags':'+faststart'}) as target:
                vo=target.add_stream_from_template(vi)
                vo.time_base=TB
                for packet in source_video.demux(vi):
                    if not packet.size:continue
                    need(packet.dts is not None and packet.pts==packet.dts,'Raw packet reordering or missing DTS')
                    need(n<len(stamp),'More video frames than timestamps')
                    if not n:need(packet.is_keyframe,'Missing keyframe')
                    packet.pts=packet.dts=stamp[n]
                    packet.duration=durations[n]
                    packet.time_base=TB
                    packet.stream=vo
                    target.mux(packet)
                    n+=1
                need(n==len(stamp),'Fewer video frames than timestamps')
        max_error=0
        with av.open(str(tmp)) as check:
            st=check.streams.video[0]
            st.thread_count=1
            decoded=0
            for frame in check.decode(st):
                need(decoded<n and frame.pts is not None,'Unexpected decoded frame or absent timestamp')
                max_error=max(max_error,abs(frame.time-stamp[decoded]/90000)*1000)
                decoded+=1
            need(decoded==n and max_error<0.3,'Frame count or timing verification failed')
        gaps=sorted(range(n-1),key=dt.__getitem__,reverse=True)
        stats=dict(frames=n,width=w,height=h,span_seconds=round(stamp[-1]/90000,5),
                   video_seconds=round((stamp[-1]+durations[-1])/90000,5),
                   fps_observed=round(1000/statistics.mean(dt),3),
                   p50_ms=quant(dt,.5),p95_ms=quant(dt,.95),p99_ms=quant(dt,.99),
                   worst_ms=round(max(dt),3),gte50ms=sum(t>=50 for t in dt),gte100ms=sum(t>=100 for t in dt),
                   longest_gaps=[dict(after_frame=i,at_ms=round(stamp[i]/90,2),gap_ms=round(dt[i],2)) for i in gaps[:5]],
                   queue_skipped=int(meta['skipped']) if meta else None,
                   stop_reason=meta.get('reason','legacy'),readback_p95_ms=quant(costs,.95) if costs else None,
                   max_pts_error_ms=round(max_error,7),mux_insertions=0,marks=marks)
        warnings=[]
        if not meta:warnings.append('Legacy capture. No queue skip counter.')
        elif int(meta['skipped']):warnings.append('Queue dropped renders. Repeat at lower resolution or lower render FPS.')
        if meta and meta.get('reason')!='manual': warnings.append('Automatic stop. Check the last visible frame.')
        if max(dt)>=50:warnings.append('Long gaps. Inspect longest_gaps and compare with recorder off.')
        stats['warnings']=warnings
        temp_report.write_text(json.dumps(stats,ensure_ascii=False,indent=2)+'\n','utf8')
        # Both temporaries are in the output directory. Never overwrite a previous take.
        if os.name=='nt':
            os.rename(tmp,dst)
            os.rename(temp_report,report)
        else:
            os.link(tmp,dst)
            os.link(temp_report,report)
    finally:
        tmp.unlink(missing_ok=True)
        temp_report.unlink(missing_ok=True)
    return dst,stats

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path,help='Recording folder, or legacy raw mp4 when --legacy-tsv is used')
    parser.add_argument('--legacy-tsv',type=Path,help='Original 11-column no-header QA TSV only')
    parser.add_argument('-o','--output',type=Path,help='New .mp4 output, default review.mp4 next to raw')
    args=parser.parse_args()
    try:
        dst,m=finish(args.source,args.legacy_tsv,args.output)
        print(dst)
        print(f"timing verified | {m['frames']} frames, {m['fps_observed']} observed fps, P95 {m['p95_ms']} ms, maximum {m['worst_ms']} ms, queue skipped {m['queue_skipped']}")
        for warning in m['warnings']: print('CHECK:',warning)
        print('Timing verified only. No gameplay verdict.')
    except Exception as exc:
        print('STOP:',exc,file=sys.stderr)
        return 1
    return 0

if __name__=='__main__':
    raise SystemExit(main())
