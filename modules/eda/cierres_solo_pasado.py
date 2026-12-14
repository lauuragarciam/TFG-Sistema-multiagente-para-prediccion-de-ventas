"""Detector de cierres con referencia solo hacia atrás (propuesta para C7).

Un tienda-día es cierre si ventas / mediana de las k semanas anteriores del mismo día
de la semana (sin usar días a cero como referencia) < umbral, o si sus ventas son 0.
Compara con los 51 tienda-días del criterio de ±4 semanas.
Solo train (d_1..d_fin_train). Salidas en output/eda/comprobaciones/ (registro, C7 y C8).

Uso (desde la raíz del repositorio):
    python -m modules.eda.cierres_solo_pasado
"""
import numpy as np
import pandas as pd

from modules.config import cargar_config
from modules.datos.carga import ventas_por_dia
from modules.datos.division import division_desde_interim

cfg = cargar_config()
rutas, division = division_desde_interim(cfg)
T = division.dia_fin_train
tienda = ventas_por_dia(rutas["ventas"], T, cfg["carga"]["filas_por_bloque"])
cal = pd.read_parquet(cfg["rutas"]["interim"] / "calendar_train.parquet",
                      columns=["dia_num", "date", "event_name_1"]).set_index("dia_num")
salida = cfg["rutas"]["eda"] / "comprobaciones"

UMBRAL = 0.01
# Referencia: los 51 del criterio actual (±4 semanas)
cp = pd.read_csv(salida / "caidas_parciales.csv")
tc = pd.read_csv(salida / "tiendas_cerradas_lista.csv")
ref51 = set(zip(tc.store_id, tc.dia_num)) | set(zip(cp[cp.ratio < UMBRAL].store_id, cp[cp.ratio < UMBRAL].dia_num))
assert len(ref51) == 51, len(ref51)

filas, resumen = [], []
for k in (4, 8, 12):
    for minimo in (1, 2):
        marcados = {}
        for t, s in tienda.items():
            s = s.astype(float)
            ref_s = np.where(s == 0, np.nan, s)
            for i in range(T):
                if s[i] == 0:
                    marcados[(t, i + 1)] = (0.0, 0)
                    continue
                vec = np.array([ref_s[i - 7 * j] for j in range(1, k + 1) if i - 7 * j >= 0])
                n = int(np.isfinite(vec).sum()) if len(vec) else 0
                if n < minimo:
                    continue
                r = s[i] / np.nanmedian(vec)
                if r < UMBRAL:
                    marcados[(t, i + 1)] = (r, n)
        m = set(marcados)
        resumen.append({"k_semanas": k, "minimo_referencias": minimo, "marcados": len(m),
                        "comunes_con_51": len(m & ref51), "solo_nuevo": len(m - ref51),
                        "solo_51": len(ref51 - m)})
        for (t, d) in sorted(m ^ ref51):
            r, n = marcados.get((t, d), (np.nan, np.nan))
            filas.append({"k_semanas": k, "minimo_referencias": minimo, "store_id": t, "dia_num": d,
                          "date": cal.loc[d, "date"], "event_name_1": cal.loc[d, "event_name_1"],
                          "ventas_tienda": int(tienda[t][d - 1]), "ratio_solo_pasado": r,
                          "n_referencias": n, "en_51": (t, d) in ref51})

res = pd.DataFrame(resumen)
dif = pd.DataFrame(filas)
res.to_csv(salida / "cierres_solo_pasado_resumen.csv", index=False)
dif.round(4).to_csv(salida / "cierres_solo_pasado_diferencias.csv", index=False)
print(res.to_string(index=False))
print(dif.to_string(index=False))

# Cocientes con k = 8 (propuesta) y caídas parciales sin evento (C8: 0,01 <= cociente < 0,5)
K = 8
rows = []
for t, s in tienda.items():
    s = s.astype(float)
    ref_s = np.where(s == 0, np.nan, s)
    for i in range(T):
        vec = np.array([ref_s[i - 7 * j] for j in range(1, K + 1) if i - 7 * j >= 0])
        n = int(np.isfinite(vec).sum()) if len(vec) else 0
        r = (s[i] / np.nanmedian(vec)) if n > 0 else np.nan
        rows.append((t, i + 1, int(s[i]), r, n))
k8 = pd.DataFrame(rows, columns=["store_id", "dia_num", "ventas_tienda", "ratio", "n_referencias"])
k8 = k8.join(cal, on="dia_num")
k8.round(4).to_csv(salida / "cierres_solo_pasado_k8_cocientes.csv", index=False)
caidas = k8[(k8.ratio >= UMBRAL) & (k8.ratio < 0.5)]
caidas.round(4).to_csv(salida / "cierres_solo_pasado_k8_caidas.csv", index=False)
print(f"k=8: sin ninguna referencia {int((k8.n_referencias == 0).sum())}, con menos de 2 {int((k8.n_referencias < 2).sum())}")
print(f"k=8: max cociente marcado (no cero) {k8[k8.ratio < UMBRAL].ratio.max():.4f}; "
      f"min cociente no marcado {k8[k8.ratio >= UMBRAL].ratio.min():.4f}")
print(f"k=8: caídas < 0,5 {len(caidas)}, sin evento {int(caidas.event_name_1.isna().sum())}")
print(caidas[caidas.event_name_1.isna()].round(4).to_string(index=False))
