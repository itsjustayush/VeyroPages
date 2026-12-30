import csv
import io
import statistics

raw = 'name,team,score\n"Ada, Lovelace",core,96\nAlan,core,92\nGrace,web,98\nLinus,sys,90\nKen,sys,94'
recs = list(csv.DictReader(io.StringIO(raw)))
print(f"rows={len(recs)}")
print(f"first={recs[0]['name']}")
print(f"core_count={sum(1 for r in recs if r['team'] == 'core')}")
gc = {}
for r in recs:
    gc[r["team"]] = gc.get(r["team"], 0) + 1
print(f"groups core={gc['core']} web={gc['web']} sys={gc['sys']}")

scores = [96, 92, 98, 90, 94]
print(f"sum={sum(scores)} mean={int(statistics.mean(scores))} median={int(statistics.median(scores))}")
print(f"min={min(scores)} max={max(scores)} var={int(statistics.pvariance(scores))}")

buf = io.StringIO()
w = csv.writer(buf, lineterminator="\n")
w.writerows([["lang", "note"], ["veyro", "fast, clean"]])
print("csv=" + buf.getvalue().rstrip("\n"))
