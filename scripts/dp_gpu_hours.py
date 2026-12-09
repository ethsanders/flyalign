"""GPU-hours of the depth study: Slurm elapsed time of the GPU jobs given on the command line (sacct), one GPU each.
  python scripts/dp_gpu_hours.py JOBID [JOBID ...]  ->  results/depth/gpu_hours.json"""
import json, subprocess, sys
rows = []
for j in sys.argv[1:]:
    o = subprocess.run(['sacct', '-X', '-n', '-P', '-j', j, '-o', 'JobID,JobName,ElapsedRaw,AllocTRES,NodeList'], capture_output=True, text=True).stdout.strip().splitlines()
    for line in o:
        jid, name, el, tres, node = line.split('|'); rows.append(dict(job=jid, name=name, elapsed_s=int(el), tres=tres, node=node))
json.dump(dict(jobs=len(rows), gpu='L40S (<cluster-login-host> nvidia-l40s)', gpu_hours=round(sum(r['elapsed_s'] for r in rows) / 3600, 3), rows=rows),
          open('results/depth/gpu_hours.json', 'w'), indent=1)
print(rows)
