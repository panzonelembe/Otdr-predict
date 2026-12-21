#!/usr/bin/env python3
"""
Verificação COMPLETA da API OTDR Predict (só leitura). Correr a partir de backend/, com a API a correr:

    python scripts/verify_api.py --expect-method ml_model
    python scripts/verify_api.py --expect-method rules --base http://127.0.0.1:8001
    python scripts/verify_api.py --expect-method ml_model --export-mocks ../docs/mock --report ../docs/verificacao-api.md

Verifica: contrato de chaves de todas as respostas (igual a docs/api-contrato.md), valores, NaN, consistência entre
rotas, filtros, paginação, ordenação, 404/422, alertas, CORS, método de risco esperado e tempos.
FALHA = quebra o contrato (o front pode rebentar). AVISO = estranho mas não bloqueia.
Código de saída: 0 se não há FALHA, 1 caso contrário.
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
import time
from datetime import datetime
from pathlib import Path

import httpx

LEVELS = {"low", "medium", "high", "failed"}
METHODS = {"rules", "ml_model"}
SEVERITY_ORDER = ["critical", "high", "medium"]
KINDS = {"failure", "high_risk", "medium_risk", "tapping"}
EVENT_TYPES = {"normal", "fiber_tapping", "bad_splice", "bending_event", "dirty_connector", "fiber_cut"}
FORBIDDEN = {"failure_within_h", "gt_scenario", "gt_days_to_failure", "gt_is_failure_row"}

K_MEASUREMENT = {"timestamp", "wavelength_nm", "pulse_ns", "snr_db", "total_loss_db", "delta_loss_db", "n_events",
                 "max_event_loss_db", "max_reflectance_db", "event_position_m", "event_type"}
K_RISK = {"score", "level", "method", "horizon_days", "reasons"}
K = {
    "meta": {"app", "version", "data_source", "is_simulated", "warning", "data_available", "dataset", "hint"},
    "dataset": {"n_fibers", "n_rows", "start_date", "end_date", "n_fibers_with_failure", "n_fibers_failed_in_window",
                "positive_rate", "horizon_days"},
    "summary": {"fiber_id", "fiber_length_km", "n_measurements", "first_timestamp", "last_timestamp",
                "baseline_loss_db", "last", "risk"},
    "fiber_list": {"total", "counts", "items"},
    "measurements": {"fiber_id", "baseline_loss_db", "total", "items"},
    "risk_detail": K_RISK | {"fiber_id", "as_of", "fail_loss_db", "metrics"},
    "metrics": {"current_event_loss_db", "slope_db_per_day", "days_to_threshold"},
    "alert": {"id", "fiber_id", "kind", "severity", "message", "timestamp", "risk_score", "event_type"},
    "alert_list": {"as_of", "window_days", "total", "items"},
}


def _bad_const(x):
    raise ValueError(f"valor não-JSON na resposta: {x}")


class Report:
    def __init__(self):
        self.rows, self.fail, self.warn, self.ok = [], 0, 0, 0

    def check(self, name, cond, detail="", soft=False):
        cond = bool(cond)
        if cond:
            self.ok += 1
            return True
        status = "AVISO" if soft else "FALHA"
        self.warn += soft
        self.fail += (not soft)
        self.rows.append((status, name, str(detail)[:300]))
        print(f"  [{status}] {name} {('— ' + str(detail)[:200]) if detail else ''}")
        return False


class Api:
    def __init__(self, base, timeout=120):
        self.c = httpx.Client(base_url=base, timeout=timeout)
        self.times, self.first = [], {}

    def get(self, path, params=None, headers=None):
        t = time.perf_counter()
        r = self.c.get(path, params=params, headers=headers)
        dt = time.perf_counter() - t
        self.times.append(dt)
        self.first.setdefault(path.split("?")[0].split("/")[1] if path.count("/") else path, dt)
        try:
            body = json.loads(r.text, parse_constant=_bad_const)
            err = None
        except ValueError as e:
            body, err = None, str(e)
        return r.status_code, body, err, r


def keys_ok(R, name, obj, expected, soft=False):
    if not isinstance(obj, dict):
        return R.check(f"{name}: é um objeto", False, type(obj).__name__)
    got = set(obj)
    return R.check(f"{name}: chaves", got == expected,
                   f"em falta={sorted(expected - got)} a mais={sorted(got - expected)}", soft=soft)


def is_num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def check_measurement(R, name, m):
    if not keys_ok(R, f"{name}", m, K_MEASUREMENT):
        return
    R.check(f"{name}: sem campos proibidos", not (FORBIDDEN & set(m)))
    R.check(f"{name}: event_type válido", m["event_type"] in EVENT_TYPES, m["event_type"])
    nums = ["wavelength_nm", "pulse_ns", "snr_db", "total_loss_db", "delta_loss_db", "n_events",
            "max_event_loss_db", "event_position_m"]
    R.check(f"{name}: números não nulos", all(is_num(m[k]) for k in nums), {k: m[k] for k in nums if not is_num(m[k])})
    R.check(f"{name}: reflectância nula ou número", m["max_reflectance_db"] is None or is_num(m["max_reflectance_db"]))
    try:
        datetime.fromisoformat(m["timestamp"])
    except Exception:
        R.check(f"{name}: timestamp ISO", False, m["timestamp"])


def check_risk(R, name, r, horizon):
    R.check(f"{name}: score em [0,1]", is_num(r["score"]) and 0 <= r["score"] <= 1, r["score"])
    R.check(f"{name}: nível válido", r["level"] in LEVELS, r["level"])
    R.check(f"{name}: método válido", r["method"] in METHODS, r["method"])
    R.check(f"{name}: motivos", isinstance(r["reasons"], list) and r["reasons"] and all(isinstance(x, str) and x for x in r["reasons"]))
    if horizon is not None:
        R.check(f"{name}: horizonte = H do dataset", r["horizon_days"] == horizon, f"{r['horizon_days']} vs {horizon}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", default="http://127.0.0.1:8000")
    ap.add_argument("--expect-method", choices=["rules", "ml_model"], default=None,
                    help="método esperado nas fibras NÃO falhadas (as falhadas são sempre 'rules')")
    ap.add_argument("--origin", default="http://localhost:3000")
    ap.add_argument("--sample", type=int, default=0, help="verificar só N fibras em detalhe (0 = todas)")
    ap.add_argument("--export-mocks", default=None, help="pasta onde gravar JSON de exemplo para o front")
    ap.add_argument("--report", default=None, help="gravar o relatório em Markdown")
    a = ap.parse_args()

    R, api = Report(), Api(a.base)
    print(f"A verificar {a.base} (método esperado: {a.expect_method or 'qualquer'})\n")

    # ---------------- health / openapi ----------------
    print("1. health e OpenAPI")
    try:
        st, body, err, _ = api.get("/health")
    except httpx.HTTPError as e:
        print(f"Não consegui ligar a {a.base}: {e}\nA API está a correr? (cd backend && python -m uvicorn app.main:app)")
        sys.exit(2)
    R.check("/health 200 e {'status':'ok'}", st == 200 and body == {"status": "ok"}, body)
    st, spec, err, _ = api.get("/openapi.json")
    R.check("/openapi.json 200", st == 200 and spec is not None, err)
    if spec:
        paths = set(spec["paths"])
        want = {"/health", "/meta", "/fibers", "/fibers/{fiber_id}", "/fibers/{fiber_id}/measurements",
                "/fibers/{fiber_id}/risk", "/alerts"}
        R.check("OpenAPI tem as 7 rotas do contrato", want <= paths, sorted(want - paths))
        R.check("OpenAPI: só GET", all(set(v) <= {"get"} for v in spec["paths"].values()))

    # ---------------- meta ----------------
    print("2. /meta")
    st, meta, err, _ = api.get("/meta")
    R.check("/meta 200 sem NaN", st == 200 and err is None, err)
    horizon = None
    if keys_ok(R, "/meta", meta, K["meta"]):
        R.check("/meta: is_simulated coerente com data_source", meta["is_simulated"] == (meta["data_source"] == "synthetic"))
        if meta["is_simulated"]:
            R.check("/meta: banner (warning) preenchido quando simulado", isinstance(meta["warning"], str) and len(meta["warning"]) > 10)
        R.check("/meta: data_available", meta["data_available"] is True, meta.get("hint"))
        ds = meta["dataset"]
        if ds and keys_ok(R, "/meta.dataset", ds, K["dataset"]):
            horizon = ds["horizon_days"]
            R.check("/meta.dataset: positive_rate em [0,1]", ds["positive_rate"] is None or 0 <= ds["positive_rate"] <= 1)
            if ds["n_fibers_failed_in_window"] is not None and ds["n_fibers_with_failure"] is not None:
                R.check("/meta.dataset: observadas <= planeadas", ds["n_fibers_failed_in_window"] <= ds["n_fibers_with_failure"])
            R.check("/meta.dataset: n_fibers_failed_in_window preenchido (simulado)", ds["n_fibers_failed_in_window"] is not None, soft=True)

    # ---------------- lista de fibras ----------------
    print("3. /fibers (lista, filtros, paginação, ordenação)")
    t0 = time.perf_counter()
    items, offset, total, counts = [], 0, None, None
    while True:
        st, fl, err, _ = api.get("/fibers", {"limit": 500, "offset": offset})
        if not R.check(f"/fibers offset={offset} 200", st == 200 and err is None, err or st):
            break
        if offset == 0:
            keys_ok(R, "/fibers", fl, K["fiber_list"])
            total, counts = fl["total"], fl["counts"]
        items += fl["items"]
        offset += 500
        if offset >= fl["total"]:
            break
    cold = time.perf_counter() - t0
    R.check("/fibers: 1.º pedido (cálculo do risco) < 60 s", cold < 60, f"{cold:.1f}s", soft=True)
    if counts is None:
        print("Sem lista de fibras: não dá para continuar.")
        sys.exit(1)
    R.check("/fibers: counts tem os 4 níveis", set(counts) == LEVELS, set(counts))
    R.check("/fibers: nº de itens = total", len(items) == total, f"{len(items)} vs {total}")
    R.check("/fibers: ids únicos", len({i["fiber_id"] for i in items}) == len(items))
    if meta and meta.get("dataset"):
        R.check("/fibers: total = n_fibers do /meta", total == meta["dataset"]["n_fibers"])
    tally = {l: sum(1 for i in items if i["risk"] and i["risk"]["level"] == l) for l in LEVELS}
    R.check("/fibers: counts = contagem real dos itens", tally == counts, f"{tally} vs {counts}")

    by_id = {}
    for it in items:
        n = f"/fibers[{it.get('fiber_id')}]"
        if not keys_ok(R, n, it, K["summary"]):
            continue
        by_id[it["fiber_id"]] = it
        check_measurement(R, n + ".last", it["last"])
        R.check(f"{n}: risco presente", it["risk"] is not None)
        if it["risk"]:
            keys_ok(R, n + ".risk", it["risk"], K_RISK)
            check_risk(R, n + ".risk", it["risk"], horizon)
            lvl, mth = it["risk"]["level"], it["risk"]["method"]
            if lvl == "failed":
                R.check(f"{n}: failed usa regras", mth == "rules", mth)
            elif a.expect_method:
                R.check(f"{n}: método = {a.expect_method}", mth == a.expect_method, mth)
        R.check(f"{n}: last.timestamp = last_timestamp", it["last"]["timestamp"] == it["last_timestamp"])
        R.check(f"{n}: delta = total - referência", abs(it["last"]["total_loss_db"] - it["baseline_loss_db"] - it["last"]["delta_loss_db"]) < 0.01, soft=True)

    # filtros / ordenação / paginação / validação
    for lv in sorted(LEVELS):
        st, b, err, _ = api.get("/fibers", {"level": lv, "limit": 500})
        R.check(f"/fibers?level={lv}", st == 200 and b["total"] == counts[lv] and all(i["risk"]["level"] == lv for i in b["items"]), f"total={b and b.get('total')} esperado={counts[lv]}")
    for et in sorted({i["last"]["event_type"] for i in items}):
        exp = sum(1 for i in items if i["last"]["event_type"] == et)
        st, b, err, _ = api.get("/fibers", {"event_type": et, "limit": 500})
        R.check(f"/fibers?event_type={et}", st == 200 and b["total"] == exp and all(i["last"]["event_type"] == et for i in b["items"]), f"{b and b.get('total')} vs {exp}")
    st, b, *_ = api.get("/fibers", {"q": "zzzz-nao-existe"})
    R.check("/fibers?q=inexistente → total 0", st == 200 and b["total"] == 0 and b["items"] == [])
    first_id = items[0]["fiber_id"]
    st, b, *_ = api.get("/fibers", {"q": first_id[:3], "limit": 500})
    R.check("/fibers?q=prefixo devolve a fibra", st == 200 and first_id in {i["fiber_id"] for i in b["items"]})
    st, b, *_ = api.get("/fibers", {"sort": "fiber_id", "limit": 500})
    ids = [i["fiber_id"] for i in b["items"]]
    R.check("/fibers?sort=fiber_id ascendente", ids == sorted(ids))
    for srt in ("risk", "delta_loss", "last_seen"):
        st, b, *_ = api.get("/fibers", {"sort": srt, "limit": 500})
        R.check(f"/fibers?sort={srt} 200", st == 200 and b["total"] == total)
    st, b, *_ = api.get("/fibers", {"sort": "delta_loss", "limit": 500})
    d = [i["last"]["delta_loss_db"] for i in b["items"]]
    R.check("/fibers?sort=delta_loss descendente", all(x >= y - 1e-9 for x, y in zip(d, d[1:])), soft=True)
    st, b, *_ = api.get("/fibers", {"sort": "risk", "limit": 500})
    rank = {"failed": 3, "high": 2, "medium": 1, "low": 0}
    rr = [rank[i["risk"]["level"]] for i in b["items"]]
    R.check("/fibers?sort=risk: nível não crescente", all(x >= y for x, y in zip(rr, rr[1:])), soft=True)
    p1 = api.get("/fibers", {"sort": "fiber_id", "limit": 7, "offset": 0})[1]
    p2 = api.get("/fibers", {"sort": "fiber_id", "limit": 7, "offset": 7})[1]
    p14 = api.get("/fibers", {"sort": "fiber_id", "limit": 14, "offset": 0})[1]
    R.check("/fibers paginação coerente (7+7 = 14)", [i["fiber_id"] for i in p1["items"] + p2["items"]] == [i["fiber_id"] for i in p14["items"]] and p1["total"] == total)
    for q, nm in [({"limit": 0}, "limit=0"), ({"limit": 501}, "limit=501"), ({"offset": -1}, "offset=-1"),
                  ({"level": "bogus"}, "level inválido"), ({"sort": "bogus"}, "sort inválido"), ({"event_type": "bogus"}, "event_type inválido")]:
        R.check(f"/fibers {nm} → 422", api.get("/fibers", q)[0] == 422)

    # ---------------- por fibra ----------------
    print("4. detalhe, histórico e risco de cada fibra")
    ids_all = list(by_id)
    chosen = ids_all if not a.sample else ids_all[: a.sample]
    for k, fid in enumerate(chosen):
        n = f"[{fid}]"
        st, s, err, _ = api.get(f"/fibers/{fid}")
        R.check(f"{n} GET /fibers/id 200", st == 200 and err is None, err or st)
        if st == 200:
            R.check(f"{n} detalhe = item da lista", s == by_id[fid])
        st, m, err, _ = api.get(f"/fibers/{fid}/measurements")
        if R.check(f"{n} measurements 200", st == 200 and err is None, err or st) and keys_ok(R, f"{n} measurements", m, K["measurements"]):
            its = m["items"]
            R.check(f"{n} measurements: total >= itens e = n_measurements", m["total"] >= len(its) and m["total"] == by_id[fid]["n_measurements"], f"{m['total']} vs {by_id[fid]['n_measurements']}")
            ts = [x["timestamp"] for x in its]
            R.check(f"{n} measurements: ordem cronológica", ts == sorted(ts))
            R.check(f"{n} measurements: baseline = resumo", m["baseline_loss_db"] == by_id[fid]["baseline_loss_db"])
            for j, x in enumerate(its[:3] + its[-1:]):
                check_measurement(R, f"{n} measurements[{j}]", x)
            if its:
                R.check(f"{n} measurements: última = last do resumo", its[-1]["timestamp"] == by_id[fid]["last_timestamp"] and its[-1]["total_loss_db"] == by_id[fid]["last"]["total_loss_db"])
            if len(its) >= 3 and m["total"] == len(its):
                l3 = api.get(f"/fibers/{fid}/measurements", {"limit": 3})[1]
                R.check(f"{n} measurements?limit=3 → as 3 mais recentes", l3["items"] == its[-3:] and l3["total"] == m["total"])
            if k < 10 and len(its) >= 5:
                mid = its[len(its) // 2]["timestamp"][:10]
                s_ = api.get(f"/fibers/{fid}/measurements", {"start": mid})[1]
                e_ = api.get(f"/fibers/{fid}/measurements", {"end": mid})[1]
                R.check(f"{n} measurements?start inclusivo", all(x["timestamp"][:10] >= mid for x in s_["items"]) and 0 < s_["total"] <= m["total"])
                R.check(f"{n} measurements?end inclusivo", all(x["timestamp"][:10] <= mid for x in e_["items"]) and 0 < e_["total"] <= m["total"])
        st, r, err, _ = api.get(f"/fibers/{fid}/risk")
        if R.check(f"{n} risk 200", st == 200 and err is None, err or st) and keys_ok(R, f"{n} risk", r, K["risk_detail"]):
            check_risk(R, f"{n} risk", r, horizon)
            keys_ok(R, f"{n} risk.metrics", r["metrics"], K["metrics"])
            R.check(f"{n} risk: fiber_id", r["fiber_id"] == fid)
            R.check(f"{n} risk: as_of = última medição", r["as_of"] == by_id[fid]["last_timestamp"])
            R.check(f"{n} risk = risco do resumo (nível, score, método)", (r["level"], r["score"], r["method"]) == (by_id[fid]["risk"]["level"], by_id[fid]["risk"]["score"], by_id[fid]["risk"]["method"]))
            R.check(f"{n} risk: fail_loss_db > 0", is_num(r["fail_loss_db"]) and r["fail_loss_db"] > 0)
            if k < 5:
                R.check(f"{n} risk: determinístico", api.get(f"/fibers/{fid}/risk")[1] == r)
    for p in ("/fibers/NAO_EXISTE", "/fibers/NAO_EXISTE/measurements", "/fibers/NAO_EXISTE/risk"):
        st, b, *_ = api.get(p)
        R.check(f"{p} → 404 com 'detail'", st == 404 and isinstance(b, dict) and "detail" in b)

    # ---------------- alertas ----------------
    print("5. /alerts")
    st, al, err, _ = api.get("/alerts")
    if R.check("/alerts 200 sem NaN", st == 200 and err is None, err or st) and keys_ok(R, "/alerts", al, K["alert_list"]):
        its = al["items"]
        R.check("/alerts: total = nº de itens", al["total"] == len(its))
        R.check("/alerts: window_days inteiro >= 1", isinstance(al["window_days"], int) and al["window_days"] >= 1)
        R.check("/alerts: uma fibra por alerta", len({x["fiber_id"] for x in its}) == len(its))
        sev = [SEVERITY_ORDER.index(x["severity"]) if x["severity"] in SEVERITY_ORDER else 99 for x in its]
        R.check("/alerts: do mais grave para o menos grave", sev == sorted(sev))
        as_of = datetime.fromisoformat(al["as_of"])
        if meta and meta.get("dataset"):
            R.check("/alerts: as_of = fim do dataset", al["as_of"][:10] == meta["dataset"]["end_date"], soft=True)
        for x in its:
            n = f"/alerts[{x.get('id')}]"
            if not keys_ok(R, n, x, K["alert"]):
                continue
            R.check(f"{n}: kind/severity/event_type válidos", x["kind"] in KINDS and x["severity"] in SEVERITY_ORDER and x["event_type"] in EVENT_TYPES)
            R.check(f"{n}: id = fibra:tipo:data", x["id"].startswith(f"{x['fiber_id']}:{x['kind']}:"))
            R.check(f"{n}: fibra existe", x["fiber_id"] in by_id)
            R.check(f"{n}: message não vazia", isinstance(x["message"], str) and x["message"])
            R.check(f"{n}: risk_score em [0,1]", is_num(x["risk_score"]) and 0 <= x["risk_score"] <= 1)
            ts = datetime.fromisoformat(x["timestamp"])
            R.check(f"{n}: timestamp <= as_of", ts <= as_of)
            if x["kind"] != "tapping":
                R.check(f"{n}: dentro da janela de {al['window_days']} dias", (as_of - ts).days <= al["window_days"], soft=True)
            f = by_id.get(x["fiber_id"])
            if f and f["risk"]:
                lvl = f["risk"]["level"]
                exp = {"failure": "failed", "high_risk": "high", "medium_risk": "medium"}.get(x["kind"])
                if exp:
                    R.check(f"{n}: nível da fibra ({lvl}) coerente com o alerta", lvl == exp, soft=True)
                    R.check(f"{n}: risk_score = score da fibra", abs(x["risk_score"] - f["risk"]["score"]) < 0.01, soft=True)
        kmap = {"failure": "critical", "high_risk": "high", "medium_risk": "medium"}
        R.check("/alerts: kind ↔ severity", all(kmap.get(x["kind"], x["severity"]) == x["severity"] for x in its), soft=True)
        if len(its) >= 3:
            b = api.get("/alerts", {"limit": 3})[1]
            R.check("/alerts?limit=3 → 3 itens, total inalterado", len(b["items"]) == 3 and b["total"] == al["total"] and b["items"] == its[:3], f"{len(b['items'])} itens, total {b['total']}")
        for s in SEVERITY_ORDER:
            b = api.get("/alerts", {"severity": s})[1]
            R.check(f"/alerts?severity={s}", b is not None and all(x["severity"] == s for x in b["items"]) and len(b["items"]) == sum(1 for x in its if x["severity"] == s))
        d1 = api.get("/alerts", {"days": 1})[1]["total"]
        d365 = api.get("/alerts", {"days": 365})[1]["total"]
        R.check("/alerts?days: 1 <= padrão <= 365", d1 <= al["total"] <= d365, f"{d1}/{al['total']}/{d365}")
        for q, nm in [({"limit": 0}, "limit=0"), ({"limit": 501}, "limit=501"), ({"days": 0}, "days=0"),
                      ({"days": 366}, "days=366"), ({"severity": "bogus"}, "severity inválida")]:
            R.check(f"/alerts {nm} → 422", api.get("/alerts", q)[0] == 422)

    # ---------------- CORS ----------------
    print("6. CORS")
    r = api.c.options("/meta", headers={"Origin": a.origin, "Access-Control-Request-Method": "GET"})
    R.check(f"CORS preflight aceita {a.origin}", r.status_code == 200 and r.headers.get("access-control-allow-origin") == a.origin, dict(r.headers))
    r = api.c.get("/meta", headers={"Origin": a.origin})
    R.check("CORS: GET com Origin devolve allow-origin", r.headers.get("access-control-allow-origin") == a.origin)
    r = api.c.options("/meta", headers={"Origin": "http://origem-nao-autorizada.example", "Access-Control-Request-Method": "GET"})
    R.check("CORS: origem não autorizada não é aceite", r.headers.get("access-control-allow-origin") not in ("*", "http://origem-nao-autorizada.example"))

    # ---------------- tempos ----------------
    ts_ = sorted(api.times)
    p95 = ts_[int(len(ts_) * 0.95) - 1] if len(ts_) > 1 else ts_[0]
    R.check("Tempos: p95 < 1 s", p95 < 1.0, f"p95={p95:.3f}s", soft=True)

    # ---------------- exportar mocks ----------------
    if a.export_mocks:
        out = Path(a.export_mocks)
        (out / "fiber").mkdir(parents=True, exist_ok=True)
        dump = lambda p, o: p.write_text(json.dumps(o, ensure_ascii=False, indent=2), encoding="utf-8")
        dump(out / "openapi.json", spec)
        dump(out / "meta.json", meta)
        dump(out / "fibers.json", {"total": total, "counts": counts, "items": items})
        dump(out / "alerts.json", al)
        pick = []
        for lv in ("failed", "high", "medium", "low"):
            pick += [i["fiber_id"] for i in items if i["risk"]["level"] == lv][:2]
        if "F001" in by_id and "F001" not in pick:
            pick.append("F001")
        for fid in pick:
            dump(out / "fiber" / f"{fid}.json", api.get(f"/fibers/{fid}")[1])
            dump(out / "fiber" / f"{fid}.measurements.json", api.get(f"/fibers/{fid}/measurements")[1])
            dump(out / "fiber" / f"{fid}.risk.json", api.get(f"/fibers/{fid}/risk")[1])
        (out / "LEIA-ME.md").write_text(
            "# Mocks gerados pela API real\n\nGerados por `backend/scripts/verify_api.py --export-mocks`. "
            "Dados SIMULADOS.\n\n- `meta.json`, `fibers.json` (lista completa), `alerts.json`, `openapi.json`\n"
            f"- `fiber/<ID>.json`, `.measurements.json`, `.risk.json` para: {', '.join(pick)}\n\n"
            "Para o modo mock do front (`NEXT_PUBLIC_USE_MOCK=true`): cada rota lê o ficheiro correspondente; "
            "para fibras sem ficheiro usar uma das listadas.\n", encoding="utf-8")
        print(f"\nMocks gravados em {out} ({len(pick)} fibras de exemplo).")

    # ---------------- resumo ----------------
    methods = {}
    for i in items:
        if i["risk"]:
            methods[i["risk"]["method"]] = methods.get(i["risk"]["method"], 0) + 1
    print(f"\n=== RESUMO ===\nVerificações OK: {R.ok} | AVISOS: {R.warn} | FALHAS: {R.fail}")
    print(f"Níveis: {counts} | Métodos: {methods} | Alertas: {al['total'] if al else '?'}")
    print(f"Pedidos: {len(api.times)} | mediana {statistics.median(api.times) * 1000:.0f} ms | p95 {p95 * 1000:.0f} ms | máx {max(api.times) * 1000:.0f} ms | 1.º /fibers {cold:.1f} s")
    print("RESULTADO:", "APROVADO" if R.fail == 0 else "REPROVADO")

    if a.report:
        L = [f"# Verificação da API — {datetime.now():%Y-%m-%d %H:%M}\n",
             f"- Base: `{a.base}` | método esperado: `{a.expect_method or 'qualquer'}` | dados: {meta['data_source'] if meta else '?'}",
             f"- **Resultado: {'APROVADO' if R.fail == 0 else 'REPROVADO'}** — OK {R.ok}, avisos {R.warn}, falhas {R.fail}",
             f"- Níveis de risco: `{counts}` | métodos: `{methods}` | alertas activos: {al['total'] if al else '?'}",
             f"- Fibras verificadas em detalhe: {len(chosen)} de {len(ids_all)}",
             f"- Pedidos: {len(api.times)}; mediana {statistics.median(api.times) * 1000:.0f} ms, p95 {p95 * 1000:.0f} ms, máx {max(api.times) * 1000:.0f} ms; 1.º `/fibers` (cálculo do risco): {cold:.1f} s\n"]
        if R.rows:
            L += ["## Falhas e avisos\n", "| Estado | Verificação | Detalhe |", "|---|---|---|"]
            L += [f"| {s} | {n} | {d.replace('|', '/')} |" for s, n, d in R.rows[:200]]
        else:
            L.append("Sem falhas nem avisos.")
        Path(a.report).write_text("\n".join(L) + "\n", encoding="utf-8")
        print(f"Relatório gravado em {a.report}")
    sys.exit(0 if R.fail == 0 else 1)


if __name__ == "__main__":
    main()
