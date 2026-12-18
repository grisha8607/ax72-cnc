import gzip, base64, json, csv


def enc(s):
    return base64.b64encode(s).decode()


rows = list(csv.DictReader(open("data/bom.csv")))
for r in rows:
    n = r["id"]
    r.update(
        x={"G1": -48, "G2": 24}.get(n, 0),
        z={"H01": 0, "H02": 177, "G1": 73, "G2": 73, "P1": 26, "P2": 26}.get(
            n, 122 if n.endswith("U") else 24
        ),
        label={
            "H01": "Корпус",
            "H02": "Крышка",
            "G1": "Вал-шестерня · 24",
            "G2": "Вал-колесо · 48",
        }.get(n, "Подшипник • габарит" if n[0] == "R" else "Штифт"),
        bytes=enc(open("mesh/" + n + ".stl", "rb").read()),
    )
open("AX72.html", "w").write(
    '''<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width, initial-scale=1"><title>AX72 / CAD review</title>
<style>*{box-sizing:border-box}body{margin:0;background:#111e28;color:#f5f4ec;font:14px system-ui;display:grid;grid-template-columns:280px 1fr;height:100dvh}aside{background:#192d3a;padding:20px;overflow:auto}h1{font-size:35px;margin:6px 0}small{color:#7bdfcc;letter-spacing:2px}p{color:#c2d5dd}button{padding:10px;border:1px solid #536671;background:#233947;color:white;border-radius:8px;cursor:pointer}button:hover,.sel{background:#96ebce;color:#163139}#parts button{width:100%;text-align:left;margin:2px 0}main{min-width:0;display:grid;grid-template-rows:auto 1fr auto}nav,footer{padding:14px;display:flex;align-items:center;gap:6px;flex-wrap:wrap}#scene{min-height:0;overflow:hidden;background:radial-gradient(#294459,#111e28)}input{accent-color:#86ddc9;flex:1}canvas{touch-action:none}#info{width:100%;margin-bottom:6px}@media(max-width:780px){body{grid-template-columns:100%;grid-template-rows:75dvh 25dvh}main{grid-row:1}aside{padding:10px}button{padding:7px;font-size:12px}nav,footer{padding:8px}h1{font-size:20px}}</style>
<aside><small>MECHANICAL DESIGN</small><h1>AX72 / R1</h1><p>Двухвальный редуктор · 2:1<br>Демонстрационная сборка</p><div id=parts></div><p>Выберите деталь для осмотра. Повторный клик возвращает сборку. Вращение иллюстрирует передаточное отношение без расчёта сил.</p></aside>
<main><nav><button id=explode>Разборка</button><button id=assembled>В сборе</button><button id=inside>Без крышки</button><button id=rotate>Вращать</button><button id=reset>Сброс</button></nav><div id=scene></div><footer><div id=info>Загрузка · требуется WebGL 2</div>Разнос<input id=range type=range min=0 max=100><b id=pct></b></footer></main>
<script>window.payload="'''
    + enc(gzip.compress(json.dumps(rows).encode()))
    + '";</script><script>'
    + open("compiled.js").read()
    + "</script><!--"
    + open("THREE-LICENSE.txt").read()
    + "-->"
)
