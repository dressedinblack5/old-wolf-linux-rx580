#!/usr/bin/env python3
import re, statistics, sys
from collections import Counter
ansi = re.compile(r'\x1b\[[0-9;]*m')
fps_re = re.compile(r'(?P<fps>[0-9.]+) fps, (?P<ms>[0-9.]+) ms/frame \((?P<prep>[0-9.]+) preparing: copies (?P<copies>[0-9.]+) ms (?P<copiesmb>[0-9.]+) MB, textures (?P<tex>[0-9.]+) ms (?P<texmb>[0-9.]+) MB; (?P<gpu>[0-9.]+) on the GPU; (?P<cb>[0-9.]+) copying back (?P<cbmb>[0-9.]+) MB\), (?P<draws>[0-9]+) draws/frame, dropped (?P<dropped>[0-9]+) without a host pipeline \((?P<beingmade>[0-9]+) being made\), skipped (?P<skipped>[0-9]+) by skip list \((?P<builder>[0-9]+) builder off\), and (?P<indirect>[0-9]+) indirect; heap buffers [0-9.]+ passes (?P<heap>[0-9.]+) ms')
fg_re = re.compile(r'same-card FG: ([0-9.]+) in-between frames a second, GPU ([0-9.]+) ms per in-between frame')
pace_re = re.compile(r'same-card FG pacing: active avg ([0-9.]+) ms, worst ([0-9.]+) ms \(overall avg ([0-9.]+) ms, worst ([0-9.]+) ms\)')
fb_re = re.compile(r'same-card FG: ([0-9.]+) % of pixels fell back, ([0-9.]+) frames repeated')
present_re = re.compile(r'times between presents over [0-9]+ frames: shortest [0-9.]+ ms, median ([0-9.]+), 95th percentile ([0-9.]+), 99th ([0-9.]+), longest ([0-9.]+) \(over 100 ms: ([0-9.]+)\); change from one to the next: median ([0-9.]+) ms, 95th percentile ([0-9.]+), largest ([0-9.]+)')
submit_re = re.compile(r'that thread worked ([0-9.]+) ms; threads of the title waited [0-9.]+ ms for room in the line, ([0-9.]+) ms at presents')
thin_re = re.compile(r'list calls translated by threads of ours per frame \(VICTORY_THIN\): ([0-9.]+) in ([0-9.]+) ms \(all threads\), ([0-9.]+) lists, ([0-9.]+) pieces')
emu_re = re.compile(r'emu mesh draws per frame: ([0-9.]+) indexed, ([0-9.]+) corner, ([0-9.]+) same pipeline')
batch_re = re.compile(r'emu mesh batches per frame: ([0-9.]+) flushes, ([0-9.]+) draws a batch')
ind_re = re.compile(r'indirect mesh dispatches: the largest group count asked for ([0-9.]+) \(run: at most [0-9]+\), ([0-9.]+) groups asked per frame; .*?packed_overflow ([0-9.]+)/frame')
flip_re = re.compile(r'a texture picked by index changed after its upload.*?slot=([0-9]+) address=(0x[0-9a-f]+)')
texref_re = re.compile(r'texture refreshes per frame, all threads: ([0-9.]+) ms')

def med(xs, i=0):
    if not xs: return None
    vals = []
    for x in xs:
        if isinstance(x, dict): vals.append(x[list(x.keys())[i]])
        elif isinstance(x, tuple): vals.append(x[i])
        else: vals.append(x)
    return round(statistics.median(vals), 1)
def medk(xs, k): return round(statistics.median(x[k] for x in xs), 1) if xs else None
def mx(xs, i=0):
    if not xs: return None
    return round(max(x[i] if isinstance(x, tuple) else x for x in xs), 1)

def parse(path):
    fps=[]; fg=[]; pace=[]; fb=[]; present=[]; submit=[]; thin=[]; emu=[]; batch=[]; ind=[]; texref=[]; flips=[]
    patch=audio=errs=firstbind=translated=hostpipe=0; cache=None; workers=None; wave=None; nullv=0
    with open(path, errors='replace') as f:
        for line in f:
            s = ansi.sub('', line)
            if 'fps-wave defaults' in s: wave = s.strip()
            if re.search(r'patch\s+0x', s): patch += 1
            if 'first block with sound' in s: audio += 1
            if re.search(r'double free|device removed|panic|fatal', s, re.I): errs += 1
            if 'first bind pipeline=' in s: firstbind += 1
            if 'shader translated stage=' in s: translated += 1
            if 'host pipeline shaders=' in s or 'host emulated mesh pipeline shaders=' in s: hostpipe += 1
            m = re.search(r'pipeline workers .*?workers=([0-9]+).*?screens=([0-9]+)', s)
            if m: workers = (int(m.group(1)), int(m.group(2)))
            m = re.search(r'shaders from the cache and translated so far hits=([0-9]+).*?misses=([0-9]+)', s)
            if m: cache = (int(m.group(1)), int(m.group(2)))
            m = re.search(r'buffer views left null[^:]*: ([0-9]+)', s)
            if m: nullv = max(nullv, int(m.group(1)))
            m = flip_re.search(s)
            if m: flips.append(m.groups())
            m = fps_re.search(s)
            if m and int(m['draws']) >= 1000: fps.append({k: float(v) for k, v in m.groupdict().items()})
            m = fg_re.search(s)
            if m: fg.append(tuple(map(float, m.groups())))
            m = pace_re.search(s)
            if m: pace.append(tuple(map(float, m.groups())))
            m = fb_re.search(s)
            if m: fb.append(tuple(map(float, m.groups())))
            m = present_re.search(s)
            if m: present.append(tuple(map(float, m.groups())))
            m = submit_re.search(s)
            if m: submit.append(tuple(map(float, m.groups())))
            m = thin_re.search(s)
            if m: thin.append(tuple(map(float, m.groups())))
            m = emu_re.search(s)
            if m: emu.append(tuple(map(float, m.groups())))
            m = batch_re.search(s)
            if m: batch.append(tuple(map(float, m.groups())))
            m = ind_re.search(s)
            if m: ind.append(tuple(map(float, m.groups())))
            m = texref_re.search(s)
            if m: texref.append(float(m.group(1)))
    bucket = [v for v in fps if 1500 <= v['draws'] < 2500]
    def wave_on(group, name):
        if not wave: return None
        m = re.search(rf"{group}=\[([^\]]*)\]", wave)
        return bool(m and name in [x.strip() for x in m.group(1).split(',') if x.strip()])
    peak = max(fps, key=lambda v: v['fps']) if fps else None
    addrs = Counter(f[1] for f in flips)
    return {
        'health': (patch, audio, errs, nullv), 'world': len(fps), 'bucket_n': len(bucket),
        'fps_med': medk(bucket,'fps'), 'frame_ms_med': medk(bucket,'ms'), 'prep_med': medk(bucket,'prep'),
        'copies_med': medk(bucket,'copies'), 'gpu_med': medk(bucket,'gpu'), 'cb_med': medk(bucket,'cb'),
        'heap_med': medk(bucket,'heap'), 'dropped_med': medk(bucket,'dropped'),
        'builder_med': medk(bucket,'builder'), 'peak': (round(peak['fps'],1), round(peak['ms'],1), int(peak['draws'])) if peak else None,
        'fg_inbetween_med': med(fg,0), 'fg_gpu_med': med(fg,1), 'fg_pacing_avg_med': med(pace,0),
        'fg_pacing_worst_med': med(pace,1), 'fg_overall_worst_med': med(pace,3),
        'fg_fallback_med': med(fb,0), 'fg_repeated_med': med(fb,1),
        'present_p50_med': med(present,0), 'present_p95_med': med(present,1), 'present_p99_med': med(present,2),
        'present_longest_med': med(present,3), 'present_over100_med': med(present,4),
        'submit_work_med': med(submit,0), 'present_wait_med': med(submit,1),
        'thin_allthreads_med': med(thin,1), 'thin_calls_med': med(thin,0),
        'mesh_indexed_med': med(emu,0), 'mesh_corner_med': med(emu,1), 'mesh_flushes_med': med(batch,0),
        'indirect_groups_med': med(ind,1), 'texrefresh_med': med(texref),
        'flips': len(flips), 'flips_per_world': round(len(flips)/len(fps),2) if fps else None,
        'flip_unique_addrs': len(addrs), 'flip_top_addr': addrs.most_common(1)[0] if addrs else None,
        'firstbind': firstbind, 'translated': translated, 'hostpipe_lines': hostpipe,
        'cache_last': cache, 'workers': workers,
        'wave_indirect_batch8_on': wave_on('gpu', 'indirect_batch8'),
        'wave_heap_pass_lite_on': wave_on('cpu', 'heap_pass_lite'),
        'wave_pso_fast_wait_on': wave_on('cpu', 'pso_fast_wait'),
    }

if __name__ == '__main__':
    if len(sys.argv) < 3:
        print('usage: compare-logs.py <baseline.log> <candidate.log> [more.logs...]')
        raise SystemExit(2)
    for p in sys.argv[1:]:
        r = parse(p)
        print('===', p, '===')
        for k, v in r.items(): print(f'{k}: {v}')
