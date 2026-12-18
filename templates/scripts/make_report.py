#!/usr/bin/env python3
"""Validity gates, summary.json / summary.md and one HTML report per language.

Reads experiment.json, data/dataset.jsonl, report_i18n.json, error_causes.json and a raw.csv
produced by run_trials.py. Standard library only. Exits 1 if a validity gate fails.
"""
import argparse
import csv
import html
import json
import os
import re
import sys
from collections import defaultdict
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stats import fmt_p, fmt_rate, mcnemar_exact, percentile, wilson  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SERIES = ["#257de0", "#f47230", "#00b894"]  # validated categorical slots 1-3 (light surface)
FIG_ORDER = ["motivation", "architecture", "metrics"]
TAB_ORDER = ["dataset", "results", "comparisons", "latency", "categories", "errors"]


def load_json(name, default=None):
    path = os.path.join(ROOT, name)
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load_rows(path):
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["round"] = int(r["round"])
        r["expected"] = int(r["expected"])
        r["observed"] = int(r["observed"])
        r["latency_ms"] = float(r["latency_ms"])
    return rows


def prop(k, n):
    return {"k": k, "n": n, "value": (k / n) if n else None, "ci": wilson(k, n)}


# ---------------------------------------------------------------- analysis
def analyse(cfg, data, rows):
    conds = [c["id"] for c in cfg["conditions"]]
    rounds = cfg["rounds"]
    ids = [s["id"] for s in data]
    exp = {s["id"]: int(s["expected"]) for s in data}
    cat = {s["id"]: s["category"] for s in data}
    cats = sorted(set(cat.values()))

    seen = defaultdict(dict)
    lat = defaultdict(lambda: defaultdict(list))
    for r in rows:
        seen[(r["condition"], r["sample_id"])][r["round"]] = r["observed"]
        lat[r["condition"]][r["round"]].append(r["latency_ms"])

    missing = sum(1 for c in conds for s in ids for k in range(1, rounds + 1)
                  if k not in seen.get((c, s), {}))
    inconsistent = [(c, s) for c in conds for s in ids if len(set(seen.get((c, s), {}).values())) > 1]

    def majority(c, s):
        v = list(seen.get((c, s), {}).values())
        return 1 if v and 2 * sum(v) > len(v) else 0

    per = {}
    for c in conds:
        obs = {s: majority(c, s) for s in ids}
        pos = [s for s in ids if exp[s] == 1]
        neg = [s for s in ids if exp[s] == 0]
        tp = sum(obs[s] for s in pos)
        fp = sum(obs[s] for s in neg)
        m = {"positive_rate": prop(tp, len(pos))}
        if neg:
            m["false_positive_rate"] = prop(fp, len(neg))
            m["precision"] = prop(tp, tp + fp)
        m["accuracy"] = prop(sum(obs[s] == exp[s] for s in ids), len(ids))
        round_p50 = [percentile(lat[c][k], 50) for k in sorted(lat[c])]
        all_lat = [x for k in lat[c] for x in lat[c][k]]
        per[c] = {
            "observed": obs,
            "correct": {s: obs[s] == exp[s] for s in ids},
            "metrics": m,
            "categories": {k: prop(sum(obs[s] for s in ids if cat[s] == k),
                                   sum(1 for s in ids if cat[s] == k)) for k in cats},
            "latency": {"p50": percentile(all_lat, 50), "p95": percentile(all_lat, 95),
                        "round_p50_spread": (max(round_p50) - min(round_p50)) if round_p50 else None},
        }

    pairs = list(zip(conds, conds[1:]))
    if len(conds) > 2:
        pairs.append((conds[0], conds[-1]))
    comps = []
    for a, b in pairs:
        ca, cb = per[a]["correct"], per[b]["correct"]
        only_a = sum(ca[s] and not cb[s] for s in ids)
        only_b = sum(cb[s] and not ca[s] for s in ids)
        p = mcnemar_exact(only_a, only_b)
        la, lb = per[a]["latency"], per[b]["latency"]
        noise = max(la["round_p50_spread"] or 0, lb["round_p50_spread"] or 0)
        diff = (lb["p50"] or 0) - (la["p50"] or 0)
        comps.append({"from": a, "to": b, "only_from_correct": only_a, "only_to_correct": only_b,
                      "p": p, "significant": p < 0.05,
                      "latency_diff_ms": diff, "latency_noise_ms": noise,
                      "latency_within_noise": abs(diff) <= noise})

    gates = [
        {"id": "complete", "passed": missing == 0, "detail": f"{missing} missing condition x sample x round cells"},
        {"id": "consistent", "passed": (not inconsistent) or not cfg.get("require_consistency", True),
         "detail": f"{len(inconsistent)} condition x sample pairs differ across rounds"
                   + ("" if cfg.get("require_consistency", True) else " (reported, not enforced)")},
    ]
    if cfg["task_type"] == "detection":
        flagged = sum(per[conds[0]]["observed"].values())
        gates.append({"id": "baseline_inert", "passed": flagged == 0,
                      "detail": f"baseline {conds[0]} flagged {flagged} samples"})
    else:
        bad = sum(1 for s in ids if exp[s] != 1)
        gates.append({"id": "success_labels", "passed": bad == 0,
                      "detail": f"{bad} samples have expected != 1 (success tasks need expected = 1)"})

    final = conds[-1]
    errors = [s for s in data if not per[final]["correct"][s["id"]]]
    return {"conditions": conds, "categories": cats, "per": per, "comparisons": comps,
            "gates": gates, "errors": errors, "final": final,
            "n_samples": len(ids), "n_rows": len(rows), "rounds": rounds,
            "positive_share": prop(sum(exp.values()), len(ids))}


# ---------------------------------------------------------------- rendering helpers
def esc(x):
    return html.escape(str(x))


def metric_keys(res):
    keys = ["positive_rate"]
    if "false_positive_rate" in res["per"][res["conditions"][0]]["metrics"]:
        keys += ["false_positive_rate", "precision"]
    return keys


def numbering():
    fig = {k: i + 1 for i, k in enumerate(FIG_ORDER)}
    tab = {k: i + 1 for i, k in enumerate(TAB_ORDER)}
    return fig, tab


def fill(text, L):
    """Replace {fig:key} / {tab:key} with numbered labels."""
    fig, tab = numbering()
    text = re.sub(r"\{fig:(\w+)\}", lambda m: f"{L['figure']} {fig[m.group(1)]}", text)
    return re.sub(r"\{tab:(\w+)\}", lambda m: f"{L['table']} {tab[m.group(1)]}", text)


def inline_svg(path):
    full = os.path.join(ROOT, path)
    if not os.path.exists(full):
        return f"<p class='missing'>[missing figure: {esc(path)}]</p>"
    with open(full, encoding="utf-8") as f:
        svg = f.read()
    return re.sub(r"<\?xml[^>]*\?>", "", svg).strip()


def bar_chart(res, L):
    keys = metric_keys(res)
    conds = res["conditions"]
    W, H, left, top, bottom = 720, 320, 48, 40, 40
    plot_w, plot_h = W - left - 16, H - top - bottom
    gw = plot_w / len(conds)
    bw = min(28, (gw - 24) / len(keys))
    y = lambda v: top + plot_h * (1 - v)
    out = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{esc(L["captions"]["metrics"])}" '
           f'xmlns="http://www.w3.org/2000/svg" font-family="system-ui,sans-serif" font-size="12">']
    for t in (0, 0.25, 0.5, 0.75, 1):
        out.append(f'<line x1="{left}" x2="{W-16}" y1="{y(t):.1f}" y2="{y(t):.1f}" stroke="#e5e5e5"/>'
                   f'<text x="{left-6}" y="{y(t)+4:.1f}" text-anchor="end" fill="#666">{t:.2f}</text>')
    lx = left
    for i, k in enumerate(keys):
        out.append(f'<rect x="{lx}" y="10" width="10" height="10" rx="2" fill="{SERIES[i]}"/>'
                   f'<text x="{lx+14}" y="19" fill="#191919">{esc(L["metric"][k])}</text>')
        lx += 24 + 7 * len(L["metric"][k])
    for gi, c in enumerate(conds):
        x0 = left + gi * gw + (gw - bw * len(keys) - 2 * (len(keys) - 1)) / 2
        for i, k in enumerate(keys):
            m = res["per"][c]["metrics"].get(k)
            if not m or m["value"] is None:
                continue
            x = x0 + i * (bw + 2)
            v, (lo, hi) = m["value"], m["ci"]
            h = max(plot_h * v, 0.5)
            tip = f'{c} {L["metric"][k]}: {fmt_rate(v, m["ci"])} ({m["k"]}/{m["n"]})'
            out.append(f'<g><title>{esc(tip)}</title>'
                       f'<rect x="{x:.1f}" y="{y(v):.1f}" width="{bw:.1f}" height="{h:.1f}" rx="3" fill="{SERIES[i]}"/>'
                       f'<line x1="{x+bw/2:.1f}" x2="{x+bw/2:.1f}" y1="{y(hi):.1f}" y2="{y(lo):.1f}" stroke="#191919" stroke-width="1.2"/>'
                       f'<line x1="{x+bw/2-4:.1f}" x2="{x+bw/2+4:.1f}" y1="{y(hi):.1f}" y2="{y(hi):.1f}" stroke="#191919"/>'
                       f'<line x1="{x+bw/2-4:.1f}" x2="{x+bw/2+4:.1f}" y1="{y(lo):.1f}" y2="{y(lo):.1f}" stroke="#191919"/>'
                       f'</g>')
        out.append(f'<text x="{left + gi*gw + gw/2:.1f}" y="{H-14}" text-anchor="middle" fill="#191919">{esc(c)}</text>')
    out.append("</svg>")
    return "".join(out)


def table(headers, rows, cls=""):
    h = "".join(f"<th>{esc(x)}</th>" for x in headers)
    b = "".join("<tr>" + "".join(f"<td>{x}</td>" for x in r) + "</tr>" for r in rows)
    return f'<table class="{cls}"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>'


def caption(kind, key, text, L):
    fig, tab = numbering()
    n = fig[key] if kind == "fig" else tab[key]
    word = L["figure"] if kind == "fig" else L["table"]
    return f"<p class='caption'><b>{word} {n}.</b> {fill(text, L)}</p>"


# ---------------------------------------------------------------- report
def render(cfg, data, res, L, lang, causes, versions):
    conds, per = res["conditions"], res["per"]
    names = {c["id"]: c.get("name", c["id"]) for c in cfg["conditions"]}
    keys = metric_keys(res)
    S = L["sections"]
    H = L["headings"]

    # dataset table
    counts = defaultdict(lambda: defaultdict(int))
    langs = sorted({s.get("lang", "") for s in data})
    for s in data:
        counts[s["category"]][s.get("lang", "")] += 1
    ds_rows = [[esc(k)] + [str(counts[k][g]) for g in langs] + [str(sum(counts[k].values()))]
               for k in res["categories"]]
    ds_tab = table([L["col"]["category"]] + [g or "-" for g in langs] + [L["col"]["total"]], ds_rows)

    res_rows = [[f"<b>{esc(c)}</b> {esc(names[c])}"]
                + [fmt_rate(per[c]["metrics"][k]["value"], per[c]["metrics"][k]["ci"])
                   + f' <span class="n">({per[c]["metrics"][k]["k"]}/{per[c]["metrics"][k]["n"]})</span>'
                   for k in keys] for c in conds]
    res_tab = table([L["col"]["condition"]] + [L["metric"][k] for k in keys], res_rows, "num")

    comp_rows, comp_text = [], []
    for cp in res["comparisons"]:
        comp_rows.append([f'{esc(cp["from"])} → {esc(cp["to"])}', str(cp["only_from_correct"]),
                          str(cp["only_to_correct"]), esc(fmt_p(cp["p"]))])
        tmpl = L["auto"]["sig" if cp["significant"] else "nonsig"]
        comp_text.append(tmpl.format(a=cp["from"], b=cp["to"], p=fmt_p(cp["p"]),
                                     b_only=cp["only_to_correct"], a_only=cp["only_from_correct"]))
    comp_tab = table([L["col"]["comparison"], L["col"]["only_from"], L["col"]["only_to"], "p"], comp_rows, "num")

    lat_rows = [[esc(c), f'{per[c]["latency"]["p50"]:.1f}', f'{per[c]["latency"]["p95"]:.1f}',
                 f'{per[c]["latency"]["round_p50_spread"]:.1f}'] for c in conds]
    lat_tab = table([L["col"]["condition"], "p50 (ms)", "p95 (ms)", L["col"]["spread"]], lat_rows, "num")
    lat_text = [L["auto"]["lat_noise" if cp["latency_within_noise"] else "lat_real"].format(
        a=cp["from"], b=cp["to"], diff=f'{cp["latency_diff_ms"]:+.1f}', noise=f'{cp["latency_noise_ms"]:.1f}')
        for cp in res["comparisons"]]

    cat_rows = [[esc(k)] + [f'{per[c]["categories"][k]["k"]}/{per[c]["categories"][k]["n"]}' for c in conds]
                for k in res["categories"]]
    cat_tab = table([L["col"]["category"]] + conds, cat_rows, "num")

    err_rows = [[esc(s["id"]), esc(s["category"]), str(s["expected"]), str(per[res["final"]]["observed"][s["id"]]),
                 esc(causes.get(s["id"], L["col"]["cause_todo"])), esc(str(s.get("text", ""))[:80])]
                for s in res["errors"]]
    err_tab = (table([L["col"]["id"], L["col"]["category"], L["col"]["expected"], L["col"]["observed"],
                      L["col"]["cause"], L["col"]["excerpt"]], err_rows)
               if err_rows else f"<p>{esc(L['auto']['no_errors'])}</p>")

    gates = "".join(f'<li><b class="{"pass" if g["passed"] else "fail"}">{"PASS" if g["passed"] else "FAIL"}</b> '
                    f'<code>{esc(g["id"])}</code>: {esc(g["detail"])}</li>'
                    for g in res["gates"])
    refs = "".join(f"<li>{r}</li>" for r in L["references"])
    ps = res["positive_share"]
    meta = L["auto"]["meta"].format(n=res["n_samples"], rounds=res["rounds"], rows=res["n_rows"],
                                    share=f'{ps["value"]:.2f}', seed=cfg.get("seed", "-"))
    figs = cfg.get("figures", {})

    body = f"""
<header>
  <h1>{esc(L['title'])}</h1>
  <p class="byline">{esc(cfg.get('author', ''))} · {esc(L['generated'])} {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC</p>
  <div class="disclaimer">{L['disclaimer']}</div>
</header>
<section class="abstract"><h2>{esc(H['abstract'])}</h2>{fill(L['abstract'], L)}
<p class="kw"><b>{esc(H['keywords'])}:</b> {esc(L['keywords'])}</p></section>
<h2>1. {esc(H['motivation'])}</h2>{fill(S['motivation'], L)}
<figure>{inline_svg(figs.get('motivation', 'docs/motivation.svg'))}{caption('fig', 'motivation', L['captions']['motivation'], L)}</figure>
<h2>2. {esc(H['setup'])}</h2>{fill(S['setup'], L)}
<figure>{inline_svg(figs.get('architecture', 'docs/architecture.svg'))}{caption('fig', 'architecture', L['captions']['architecture'], L)}</figure>
<h2>3. {esc(H['dataset'])}</h2>{fill(S['dataset'], L)}
{caption('tab', 'dataset', L['captions']['dataset'], L)}{ds_tab}
<h2>4. {esc(H['metrics'])}</h2>{fill(S['metrics'], L)}
<h2>5. {esc(H['results'])}</h2><p>{esc(meta)}</p>
<h3>{esc(H['gates'])}</h3><ul class="gates">{gates}</ul>
{caption('tab', 'results', L['captions']['results'], L)}{res_tab}
<figure>{bar_chart(res, L)}{caption('fig', 'metrics', L['captions']['metrics'], L)}</figure>
{caption('tab', 'comparisons', L['captions']['comparisons'], L)}{comp_tab}
<ul>{''.join(f'<li>{esc(t)}</li>' for t in comp_text)}</ul>
{caption('tab', 'latency', L['captions']['latency'], L)}{lat_tab}
<ul>{''.join(f'<li>{esc(t)}</li>' for t in lat_text)}</ul>
{caption('tab', 'categories', L['captions']['categories'], L)}{cat_tab}
<h2>6. {esc(H['errors'])}</h2>{fill(S['errors'], L)}
{caption('tab', 'errors', L['captions']['errors'], L)}{err_tab}
<h2>7. {esc(H['discussion'])}</h2>{fill(S['discussion'], L)}
<h2>8. {esc(H['limitations'])}</h2>{fill(S['limitations'], L)}
<h2>9. {esc(H['conclusion'])}</h2>{fill(S['conclusion'], L)}
<h2>{esc(H['environment'])}</h2><pre>{esc(versions)}</pre>
<h2>{esc(H['references'])}</h2><ol class="refs">{refs}</ol>
"""
    css = """
:root{color-scheme:light}
body{font-family:Georgia,'Noto Serif TC',serif;max-width:860px;margin:2rem auto;padding:0 1.2rem;
 color:#191919;background:#fff;line-height:1.6;text-align:left}
h1{font-size:1.7rem;line-height:1.25}h2{margin-top:2.2rem;border-bottom:1px solid #ddd}
.byline{color:#666}.disclaimer{border-left:4px solid #f2a600;background:#fff8e6;padding:.6rem .9rem}
.abstract{background:#f6f6f6;padding:.2rem 1rem 1rem}figure{margin:1.5rem 0}figure svg{width:100%;height:auto}
.caption{font-size:.9rem;color:#333}table{border-collapse:collapse;width:100%;font-size:.9rem;margin:.5rem 0 1rem}
th,td{border-bottom:1px solid #e5e5e5;padding:.35rem .5rem;text-align:left;vertical-align:top}
table.num td{font-variant-numeric:tabular-nums}.n{color:#666}.gates{list-style:none;padding-left:0}
pre{background:#f6f6f6;padding:.6rem;overflow-x:auto}.missing{color:#ec4647}
.pass{color:#008a17}.fail{color:#c62828}
"""
    return (f'<!doctype html><html lang="{esc(L.get("lang_attr", lang))}"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{esc(L["title"])}</title><style>{css}</style></head><body>{body}</body></html>')


def summary_md(cfg, res):
    keys = metric_keys(res)
    lines = [f"# Summary - {cfg['title']}", "", "## Validity gates"]
    lines += [f"- {'PASS' if g['passed'] else 'FAIL'} `{g['id']}`: {g['detail']}" for g in res["gates"]]
    lines += ["", "## Metrics (95% Wilson CI)", "", "| condition | " + " | ".join(keys) + " |",
              "|---|" + "---|" * len(keys)]
    for c in res["conditions"]:
        m = res["per"][c]["metrics"]
        lines.append(f"| {c} | " + " | ".join(fmt_rate(m[k]["value"], m[k]["ci"]) for k in keys) + " |")
    lines += ["", "## Paired comparisons (exact McNemar)"]
    lines += [f"- {cp['from']} -> {cp['to']}: b={cp['only_from_correct']}, c={cp['only_to_correct']}, {fmt_p(cp['p'])}; "
              f"p50 diff {cp['latency_diff_ms']:+.1f} ms (noise {cp['latency_noise_ms']:.1f} ms)"
              for cp in res["comparisons"]]
    lines += ["", f"## Errors in final condition {res['final']}"]
    lines += [f"- {s['id']} ({s['category']}, expected {s['expected']})" for s in res["errors"]] or ["- none"]
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default=os.path.join(ROOT, "results", "raw.csv"))
    ap.add_argument("--out-dir", default=os.path.join(ROOT, "results"))
    args = ap.parse_args()

    cfg = load_json("experiment.json")
    with open(os.path.join(ROOT, cfg.get("dataset", "data/dataset.jsonl")), encoding="utf-8") as f:
        data = [json.loads(x) for x in f if x.strip()]
    i18n = load_json("report_i18n.json")
    causes = load_json("error_causes.json", {})
    causes = {k: v for k, v in causes.items() if not k.startswith("_")}
    vpath = os.path.join(ROOT, "results", "versions.txt")
    versions = open(vpath, encoding="utf-8").read() if os.path.exists(vpath) else "(results/versions.txt not found)"

    res = analyse(cfg, data, load_rows(args.raw))
    os.makedirs(args.out_dir, exist_ok=True)

    summary = {k: v for k, v in res.items() if k not in ("per", "errors")}
    summary["metrics"] = {c: res["per"][c]["metrics"] for c in res["conditions"]}
    summary["latency"] = {c: res["per"][c]["latency"] for c in res["conditions"]}
    summary["errors"] = [s["id"] for s in res["errors"]]
    with open(os.path.join(args.out_dir, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    with open(os.path.join(args.out_dir, "summary.md"), "w", encoding="utf-8") as f:
        f.write(summary_md(cfg, res))

    for lang, L in i18n.items():
        if lang.startswith("_"):
            continue
        L["metric"] = dict(L["metric"])
        if cfg["task_type"] == "success":
            L["metric"]["positive_rate"] = L["metric"].get("success_rate", "Success rate")
        name = "report.html" if lang == "en" else f"report.{lang}.html"
        with open(os.path.join(args.out_dir, name), "w", encoding="utf-8") as f:
            f.write(render(cfg, data, res, L, lang, causes, versions))
        print(f"wrote {os.path.join(args.out_dir, name)}")

    todo = sum(json.dumps(L, ensure_ascii=False).count("[TODO") for k, L in i18n.items() if not k.startswith("_"))
    if todo:
        print(f"[WARN] report_i18n.json still has {todo} [TODO] placeholders - fill them before Gate D")
    failed = [g for g in res["gates"] if not g["passed"]]
    for g in res["gates"]:
        print(f"[{'PASS' if g['passed'] else 'FAIL'}] {g['id']}: {g['detail']}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
