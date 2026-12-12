"""
Comprobaciones de SOLO LECTURA del cierre del Sprint 1. No modifican ninguna salida vigente.

Solo train (d_1..d_fin_train), con aserción de fuga. Salidas en output/eda/comprobaciones/.

  c1  ¿La caída de la semana -1 del estudio de eventos de precio (P3) la explican las fiestas?
  c2  Integridad de la muestra larga (checklist 6, 9, 14, 15, 24)
  c3  Días de tienda cerrada, caídas parciales y departamentos a cero (checklist 34)
  c4  Sensibilidad del lift de outliers al umbral k
  c5a..c5e  Comprobaciones opcionales (ver cada función)
  c6  Tendencia anual con las 30.490 series (registro, E6)

Uso (desde la raíz del repositorio):
    python -m modules.eda.comprobaciones_sprint1 c1 c2 c3 c4
"""

import sys

import numpy as np
import pandas as pd

from modules.config import cargar_config
from modules.datos.carga import dias_tienda_cerrada, leer_ventas_ancho, ventas_por_dia
from modules.datos.clasificacion import leer_clasificacion, mascara_dias_validos
from modules.datos.division import division_desde_interim
from modules.eda.outliers_series import UMBRAL_DESCUENTO, contextos, marcar_outliers, unir_precio
from modules.eda.precio_eventos import N_BOOT, POST, PRE, eventos_precio, ratios
from modules.eda.preguntas_eda import CATS, DIAS, cargar
from modules.memoria import informar_memoria


def _contexto(cfg):
    rutas, division = division_desde_interim(cfg)
    salida = cfg["rutas"]["eda"] / "comprobaciones"
    salida.mkdir(parents=True, exist_ok=True)
    return rutas, division, salida


def _sin_fuga(df, division, col="dia_num"):
    if int(df[col].max()) > division.dia_fin_train:
        raise AssertionError(f"Fuga: {col} posterior a d_{division.dia_fin_train}")


# ------------------------------------------------------------------ c1

def c1(cfg):
    """¿La caída de la semana -1 la explican fiestas (25-dic, 1-ene) o tienda-días cerrados?"""
    rutas, division, salida = _contexto(cfg)
    semilla = cfg["muestra_eda"]["semilla"]
    ev = eventos_precio(cfg, division)
    ev["store_id"] = ev["id"].str.split("_").str[3:5].str.join("_")   # id = ITEM_TIENDA_evaluation
    n_tipo = ev["tipo"].value_counts().to_dict()
    print(f"[c1] eventos: {len(ev):,} {n_tipo}")
    if n_tipo != {"subida": 1864, "bajada": 1592}:
        raise AssertionError(f"La réplica no reproduce 1.592 bajadas y 1.864 subidas: {n_tipo}")

    # (a) debe reproducir p3_eventos_precio.csv (mismo generador y mismo orden de grupos)
    a = ratios(ev, np.random.default_rng(semilla))
    vig = pd.read_csv(cfg["rutas"]["eda"] / "p3_eventos_precio.csv")
    cols = ["ratio_sumas", "ic95_inf", "ic95_sup"]
    m = a.merge(vig, on=["tipo", "grupo", "semana"], suffixes=("", "_vig"), validate="one_to_one")
    igual = len(m) == len(vig) == len(a) and all(np.allclose(m[c].round(4), m[f"{c}_vig"], rtol=0, atol=1e-9) for c in cols)
    print(f"[c1] (a) reproduce p3_eventos_precio.csv (ratio e IC, 4 decimales): {igual}")
    if not igual:
        raise AssertionError("(a) no reproduce p3_eventos_precio.csv")

    # Fechas y fiestas en la ventana t-4..t+4 (semanas consecutivas del calendario)
    cal = pd.read_parquet(cfg["rutas"]["interim"] / "calendar_train.parquet", columns=["date", "dia_num", "wm_yr_wk"])
    _sin_fuga(cal, division)
    semanas = np.sort(cal["wm_yr_wk"].unique())
    pos = pd.Series(np.arange(len(semanas)), index=semanas)
    inicio = cal.groupby("wm_yr_wk")["date"].min()
    cal["festivo"] = ((cal["date"].dt.month == 12) & (cal["date"].dt.day == 25)) | \
                     ((cal["date"].dt.month == 1) & (cal["date"].dt.day == 1))
    cerrado = dias_tienda_cerrada(rutas["ventas"], division.dia_fin_train, cfg["carga"]["filas_por_bloque"])
    semana_de_dia = cal.set_index("dia_num")["wm_yr_wk"]
    sem_festiva = set(cal.loc[cal["festivo"], "wm_yr_wk"])
    sem_navidad = set(cal.loc[(cal["date"].dt.month == 12) & (cal["date"].dt.day == 25), "wm_yr_wk"])
    sem_cerrada = {t: set(semana_de_dia.loc[np.flatnonzero(m_) + 1]) for t, m_ in cerrado.items()}

    p = ev["wm_yr_wk"].map(pos).to_numpy()
    ventana = [set(semanas[max(i - PRE, 0):i + POST + 1]) for i in p]
    ev["inicio_semana0"] = ev["wm_yr_wk"].map(inicio).dt.date
    ev["mes"] = ev["wm_yr_wk"].map(inicio).dt.month
    ev["navidad_en_ventana"] = [bool(w & sem_navidad) for w in ventana]
    ev["festivo_en_ventana"] = [bool(w & sem_festiva) for w in ventana]
    ev["cerrado_en_ventana"] = [bool(w & sem_cerrada.get(t, set())) for w, t in zip(ventana, ev["store_id"])]
    ev["fiesta_o_cierre"] = ev["festivo_en_ventana"] | ev["cerrado_en_ventana"]
    ev[["id", "cat_id", "store_id", "tipo", "wm_yr_wk", "inicio_semana0", "mes", "cambio_precio",
        "navidad_en_ventana", "festivo_en_ventana", "cerrado_en_ventana", "fiesta_o_cierre"]] \
        .round(4).to_csv(salida / "p3_eventos_fechas.csv", index=False)
    por_mes = pd.crosstab(ev["mes"], ev["tipo"]).reindex(range(1, 13), fill_value=0)
    por_mes.to_csv(salida / "p3_eventos_por_mes.csv", index_label="mes")
    pct = ev.groupby("tipo")[["navidad_en_ventana", "festivo_en_ventana", "cerrado_en_ventana", "fiesta_o_cierre"]].mean() * 100

    # (b) sin eventos con fiestas/cierres en la ventana; (c) referencia t-4..t-2
    b = ratios(ev[~ev["fiesta_o_cierre"]], np.random.default_rng(semilla), grupos=False)
    ev["base_t4_t2"] = ev[[f"v{k}" for k in range(-PRE, -1)]].mean(axis=1)
    c = ratios(ev, np.random.default_rng(semilla), base_col="base_t4_t2", grupos=False)
    res = pd.concat([a[a["grupo"] == "TOTAL"].assign(variante="a: todos"),
                     b.assign(variante="b: sin fiestas ni cierres en la ventana"),
                     c.assign(variante="c: referencia t-4..t-2")], ignore_index=True)
    s1 = b[b["semana"] == -1].set_index("tipo")["ratio_sumas"]
    hipotesis = bool((s1 >= 0.95).all())
    res["regla_semana_-1_b"] = ("aceptada: la caída la explican las fiestas" if hipotesis
                                else "no explicada por las fiestas")
    res[["variante", "tipo", "grupo", "semana", "n_eventos", "ratio_sumas", "ic95_inf", "ic95_sup", "regla_semana_-1_b"]] \
        .round(4).to_csv(salida / "p3_eventos_sin_fiestas.csv", index=False)

    print("[c1] eventos por mes de la semana 0:\n" + por_mes.T.to_string())
    print("[c1] % de eventos con fiesta/cierre en t-4..t+4:\n" + pct.round(2).to_string())
    piv = res.pivot_table(index=["variante", "tipo"], columns="semana", values="ratio_sumas").round(3)
    print("[c1] cociente de sumas por semana:\n" + piv.to_string())
    print(f"[c1] semana -1 en (b): {s1.round(4).to_dict()} -> regla (>= 0,95 en ambos): "
          f"{'aceptada' if hipotesis else 'no explicada por las fiestas'}")
    informar_memoria("c1")


# ------------------------------------------------------------------ c2

def c2(cfg):
    """Integridad de la muestra larga y asimetría de las ventas."""
    _, division, salida = _contexto(cfg)
    T = division.dia_fin_train
    largo = pd.read_parquet(cfg["rutas"]["interim"] / "ventas_muestra_largo.parquet")
    clas = pd.read_parquet(cfg["rutas"]["interim"] / "clasificacion_series_train.parquet", columns=["id", "primer_dia"])
    filas = len(largo)
    por_serie = largo.groupby("id", observed=True).size().rename("filas").to_frame()
    por_serie = por_serie.join(clas.set_index("id")["primer_dia"])
    esperado = T - por_serie["primer_dia"] + 1
    resultados = [
        ("filas", filas, ""),
        ("series con filas", int(largo["id"].nunique()), ""),
        ("claves (id, dia_num) duplicadas", int(largo.duplicated(["id", "dia_num"]).sum()), "checklist 6 y 15"),
        ("filas duplicadas completas", int(largo.duplicated().sum()), "checklist 14"),
        ("ventas < 0", int((largo["ventas"] < 0).sum()), ""),
        (f"dia_num > {T}", int((largo["dia_num"] > T).sum()), "fuga"),
        ("series con primer_dia <= 0 (sin precio) y con filas", int((por_serie["primer_dia"] <= 0).sum()), ""),
        ("series con filas != T - primer_dia + 1", int((por_serie["filas"] != esperado).sum()), "D2"),
    ]
    resultados += [(f"nulos en {c}", int(largo[c].isna().sum()), "checklist 9") for c in largo.columns]
    integ = pd.DataFrame(resultados, columns=["comprobacion", "valor", "referencia"])
    integ.to_csv(salida / "muestra_integridad.csv", index=False)
    _sin_fuga(largo, division)

    v = largo["ventas"].astype(float)
    g = v.groupby(largo["id"], observed=True)
    asim_s, kurt_s = g.skew(), g.apply(pd.Series.kurt)
    asim_s.index, kurt_s.index = asim_s.index.astype(str), kurt_s.index.astype(str)
    asim = pd.DataFrame([
        {"nivel": "global (todas las filas)", "asimetria": v.skew(), "curtosis": v.kurt(), "n": len(v),
         "pct_asimetria_abs_gt_2": np.nan},
        {"nivel": "mediana por serie", "asimetria": asim_s.median(), "curtosis": kurt_s.median(), "n": int(asim_s.notna().sum()),
         "pct_asimetria_abs_gt_2": 100 * (asim_s.abs() > 2).mean()},
    ] + [{"nivel": f"mediana por serie, {c}", "asimetria": asim_s[s].median(), "curtosis": kurt_s[s].median(),
          "n": int(asim_s[s].notna().sum()), "pct_asimetria_abs_gt_2": 100 * (asim_s[s].abs() > 2).mean()}
         for c in CATS for s in [asim_s.index.astype(str).str.startswith(c)]])
    asim["marca_asimetria_abs_gt_2"] = asim["asimetria"].abs() > 2
    asim.round(4).to_csv(salida / "muestra_asimetria.csv", index=False)
    print("[c2] integridad:\n" + integ.to_string(index=False))
    print("[c2] asimetría:\n" + asim.round(3).to_string(index=False))
    informar_memoria("c2")


# ------------------------------------------------------------------ c3

def c3(cfg):
    """Tienda-días cerrados, caídas parciales de tienda y departamentos a cero."""
    rutas, division, salida = _contexto(cfg)
    T = division.dia_fin_train
    cal = pd.read_parquet(cfg["rutas"]["interim"] / "calendar_train.parquet",
                          columns=["dia_num", "date", "weekday", "event_name_1"]).set_index("dia_num")
    _sin_fuga(cal.reset_index(), division)
    dept = ventas_por_dia(rutas["ventas"], T, cfg["carga"]["filas_por_bloque"], claves=("store_id", "dept_id"))
    tienda = {}
    for (t, _), s in dept.items():
        tienda[t] = tienda.get(t, 0) + s
    informar_memoria("c3: pasada por bloques")

    def con_cal(df):
        return df.join(cal, on="dia_num")

    # Lista de tienda-días cerrados
    cerr = pd.DataFrame([{"store_id": t, "dia_num": i + 1} for t, s in tienda.items() for i in np.flatnonzero(s == 0)])
    cerr = con_cal(cerr)
    cerr.to_csv(salida / "tiendas_cerradas_lista.csv", index=False)

    # Caídas parciales: total < 50 % de la mediana del mismo día de la semana en ±4 semanas
    # (sin contar como referencia los días cerrados)
    filas = []
    for t, s in tienda.items():
        s = s.astype(float)
        ref_s = np.where(s == 0, np.nan, s)
        for i in range(T):
            if s[i] == 0:
                continue
            vec = [ref_s[i + 7 * j] for j in (-4, -3, -2, -1, 1, 2, 3, 4) if 0 <= i + 7 * j < T]
            mediana = np.nanmedian(vec) if np.isfinite(vec).any() else np.nan
            if mediana > 0 and s[i] < 0.5 * mediana:
                filas.append({"store_id": t, "dia_num": i + 1, "ventas_tienda": int(s[i]),
                              "mediana_referencia": mediana, "ratio": s[i] / mediana,
                              "n_semanas_referencia": int(np.isfinite(vec).sum())})
    caidas = con_cal(pd.DataFrame(filas, columns=["store_id", "dia_num", "ventas_tienda", "mediana_referencia",
                                                  "ratio", "n_semanas_referencia"]))
    caidas.round(4).to_csv(salida / "caidas_parciales.csv", index=False)

    # Departamentos a cero en días en que su tienda vende
    filas = [{"store_id": t, "dept_id": d, "dia_num": i + 1, "ventas_tienda": int(tienda[t][i])}
             for (t, d), s in dept.items() for i in np.flatnonzero((s == 0) & (tienda[t] > 0))]
    dz = con_cal(pd.DataFrame(filas, columns=["store_id", "dept_id", "dia_num", "ventas_tienda"]))
    dz.to_csv(salida / "departamentos_a_cero.csv", index=False)

    print(f"[c3] tienda-días cerrados: {len(cerr)}; eventos: "
          f"{cerr['event_name_1'].astype(object).fillna('(sin evento)').value_counts().to_dict()}")
    print(f"[c3] caídas parciales (< 50 % de la mediana): {len(caidas)}")
    if len(caidas):
        print(caidas.round(3).to_string(index=False))
    print(f"[c3] departamentos a cero con la tienda abierta: {len(dz)}")
    if len(dz):
        print(dz.groupby(["store_id", "dept_id"]).size().to_string())
    informar_memoria("c3")


# ------------------------------------------------------------------ c4

def _lift_con_ic(base, mascaras, rng):
    """Lift por contexto y su IC 95 % bootstrap remuestreando series (conglomerados)."""
    ids = base["id"].cat.remove_unused_categories() if hasattr(base["id"], "cat") else base["id"].astype("category")
    codigo = ids.cat.codes.to_numpy()
    n_s = len(ids.cat.categories)
    es_out = base["outlier"].to_numpy()
    o = np.bincount(codigo, weights=es_out, minlength=n_s)
    n = np.bincount(codigo, minlength=n_s).astype(float)
    idx = rng.integers(0, n_s, size=(N_BOOT, n_s))
    O, N = o[idx].sum(axis=1), n[idx].sum(axis=1)
    filas = []
    for nombre, m in mascaras.items():
        m = m.to_numpy()
        a = np.bincount(codigo, weights=m & es_out, minlength=n_s)
        b = np.bincount(codigo, weights=m, minlength=n_s)
        with np.errstate(divide="ignore", invalid="ignore"):
            lift = (a.sum() / o.sum()) / (b.sum() / n.sum())
            boot = (a[idx].sum(axis=1) / O) / (b[idx].sum(axis=1) / N)
        filas.append({"contexto": nombre, "dias_outlier": int(es_out.sum()), "pct_en_outliers": 100 * a.sum() / o.sum(),
                      "pct_en_base": 100 * b.sum() / n.sum(), "lift": lift,
                      "ic95_inf": np.nanquantile(boot, 0.025), "ic95_sup": np.nanquantile(boot, 0.975)})
    return filas


def c4(cfg, ks=(5, 3.5, 3)):
    """Lift por contexto de los días outlier con distintos k; k = 5 debe reproducir outliers_contexto.csv."""
    _, division, salida = _contexto(cfg)
    minimo = cfg["outliers"]["minimo_dias_con_venta"]
    largo, _, division = cargar(cfg)
    df = unir_precio(largo, cfg, division)
    del largo
    _sin_fuga(df, division)
    informar_memoria("c4: carga")
    vigente = pd.read_csv(cfg["rutas"]["eda"] / "outliers_contexto.csv")
    filas = []
    for k in ks:
        d, _ = marcar_outliers(df, k, minimo)
        base = d[d["evaluada"] & (d["ventas"] > 0)]
        principales, alternativas = contextos(base, cfg)
        for grupo in ["TOTAL"] + CATS:
            sel = np.ones(len(base), dtype=bool) if grupo == "TOTAL" else (base["cat_id"] == grupo).to_numpy()
            rng = np.random.default_rng(cfg["muestra_eda"]["semilla"])
            for f in _lift_con_ic(base[sel], {n_: m[sel] for n_, m in (principales | alternativas).items()}, rng):
                filas.append({"k": k, "grupo": grupo, **f})
        if k == 5:
            ctl = pd.DataFrame([f for f in filas if f["k"] == 5])
            m = ctl.merge(vigente, on=["grupo", "contexto"], suffixes=("", "_vig"), validate="one_to_one")
            ok = len(m) == len(vigente) and all(
                np.allclose(m[c].round(4), m[f"{c}_vig"], rtol=0, atol=1e-9) for c in ["pct_en_outliers", "pct_en_base", "lift"]) \
                and (m["dias_outlier"] == m["dias_outlier_vig"]).all()
            print(f"[c4] control k = 5 reproduce outliers_contexto.csv: {ok}")
            if not ok:
                raise AssertionError("El control con k = 5 no reproduce outliers_contexto.csv")
        informar_memoria(f"c4: k = {k}")
    res = pd.DataFrame(filas)
    desc = res[(res["grupo"] == "TOTAL") & (res["contexto"] == "descuento ≥ 5 %")]
    cumple = bool(((desc["lift"] > 1) & (desc["ic95_inf"] > 1)).all())
    res["regla_descuento"] = "la conclusión no depende de k" if cumple else "la conclusión depende de k"
    res[["k", "grupo", "contexto", "dias_outlier", "pct_en_outliers", "pct_en_base", "lift", "ic95_inf", "ic95_sup",
         "regla_descuento"]].round(4).to_csv(salida / "outliers_contexto_sensibilidad_k.csv", index=False)
    print("[c4] TOTAL:\n" + res[res["grupo"] == "TOTAL"].pivot_table(
        index="contexto", columns="k", values=["lift", "ic95_inf", "ic95_sup"]).round(3).to_string())
    print(f"[c4] regla (descuento: lift > 1 e IC sin 1 en los tres k): {'cumple' if cumple else 'no cumple'}")


# ------------------------------------------------------------------ c5 (opcional)

def c5(cfg, partes="abcde"):
    """Comprobaciones opcionales con una sola carga de la muestra (ver cada bloque)."""
    _, division, salida = _contexto(cfg)
    largo, cal, division = cargar(cfg)
    _sin_fuga(largo, division)
    largo = unir_precio(largo, cfg, division)
    largo["descuento"] = largo["var_precio"] <= UMBRAL_DESCUENTO
    informar_memoria("c5: carga")

    if "a" in partes:
        # p2_eventos.png usa indice_dow (barras_por_categoria(..., "indice_dow", ...) en preguntas_eda.p2)
        nat = largo[(largo["categoria_evento"] == "National") & (largo["event_name_1"].astype(str) != "Christmas")]
        por_anio = pd.concat([
            nat.groupby("year", observed=True).agg(n_filas=("ventas", "size"), n_dias=("dia_num", "nunique"),
                                                   indice_dow=("indice_dow", "mean")).reset_index().assign(grupo="TOTAL")] + [
            nat[nat["cat_id"] == c].groupby("year", observed=True).agg(
                n_filas=("ventas", "size"), n_dias=("dia_num", "nunique"),
                indice_dow=("indice_dow", "mean")).reset_index().assign(grupo=c) for c in CATS])
        eventos = nat.groupby("year", observed=True)["event_name_1"].agg(lambda s: ", ".join(sorted(s.astype(str).unique())))
        por_anio["eventos"] = por_anio["year"].map(eventos)
        por_anio.round(4).to_csv(salida / "p2_national_sin_navidad_por_anio.csv", index=False)
        print("[c5a] National sin Navidad, indice_dow por año (TOTAL):\n"
              + por_anio[por_anio["grupo"] == "TOTAL"].round(3).to_string(index=False))

    if "b" in partes:
        f = largo[largo["cat_id"] == "FOODS"]
        filas = []
        for estado, d in f.groupby("state_id", observed=True):
            fila = {"estado": estado,
                    "pct_filas_descuento_snap": 100 * d.loc[d["snap"] == 1, "descuento"].mean(),
                    "pct_filas_descuento_no_snap": 100 * d.loc[d["snap"] == 0, "descuento"].mean()}
            q = d[d["dia_mes"] <= 15]   # mismo control que E3
            for nombre, sel in (("con_descuento", q["descuento"]), ("sin_descuento", ~q["descuento"])):
                x = q[sel]
                fila[f"efecto_snap_{nombre}"] = (x.loc[x["snap"] == 1, "indice_dow"].mean()
                                                 / x.loc[x["snap"] == 0, "indice_dow"].mean())
                fila[f"n_filas_snap_{nombre}"] = int((x["snap"] == 1).sum())
            filas.append(fila)
        sp = pd.DataFrame(filas)
        sp.round(4).to_csv(salida / "snap_precio_foods.csv", index=False)
        print("[c5b] FOODS, SNAP × descuento (efecto = índice dow SNAP / no SNAP, días 1-15):\n" + sp.round(3).to_string(index=False))

    if "c" in partes:
        filas = []
        for grupo in ["TOTAL"] + CATS:
            d = largo if grupo == "TOTAL" else largo[largo["cat_id"] == grupo]
            t = d.groupby(["descuento", "weekday"], observed=True)["indice"].mean().unstack()[DIAS]
            for desc, r in t.iterrows():
                filas.append({"grupo": grupo, "descuento": bool(desc), **{k: r[k] for k in DIAS},
                              "finde_sobre_lun_vie": r[["Saturday", "Sunday"]].mean() / r[DIAS[:5]].mean()})
        fd = pd.DataFrame(filas)
        fd.round(4).to_csv(salida / "finde_descuento.csv", index=False)
        print("[c5c] índice por día de la semana con y sin descuento ≥ 5 %:\n"
              + fd[["grupo", "descuento", "Saturday", "Sunday", "finde_sobre_lun_vie"]].round(3).to_string(index=False))

    if "d" in partes:
        # P4 hasta E5: media de ventas del periodo / media del grupo (pondera por volumen).
        # P4 desde E5: media del índice normalizado por serie de P2 (`indice`).
        filas = []
        for nivel, clave in (("TOTAL", None), ("categoria", "cat_id"), ("departamento", "dept_id")):
            for periodo in ("weekday", "month"):
                claves = ([clave] if clave else []) + [periodo]
                vol = largo.groupby(claves, observed=True)["ventas"].mean()
                media = largo.groupby(clave, observed=True)["ventas"].mean() if clave else largo["ventas"].mean()
                vol = vol / (media.reindex(vol.index.get_level_values(clave)).to_numpy() if clave else media)
                norm = largo.groupby(claves, observed=True)["indice"].mean()
                t = pd.DataFrame({"p4_volumen": vol, "p2_normalizado": norm}).reset_index()
                t["dif"] = t["p2_normalizado"] - t["p4_volumen"]
                t = t.rename(columns={clave: "grupo", periodo: "periodo"}) if clave else t.rename(columns={periodo: "periodo"})
                if not clave:
                    t.insert(0, "grupo", "TOTAL")
                filas.append(t.assign(nivel=nivel, tipo="semanal" if periodo == "weekday" else "mensual"))
        p4n = pd.concat(filas, ignore_index=True)
        p4n["periodo"] = p4n["periodo"].astype(str)
        p4n[["nivel", "tipo", "grupo", "periodo", "p4_volumen", "p2_normalizado", "dif"]].round(4) \
            .to_csv(salida / "p4_indice_normalizado.csv", index=False)
        res = p4n.groupby(["nivel", "tipo"])["dif"].agg(lambda s: s.abs().max()).rename("dif_abs_max")
        print("[c5d] diferencia máxima |normalizado − volumen|:\n" + res.round(4).to_string())
        for (nivel, tipo), v in res.items():
            print(f"      {nivel}/{tipo}: {'sin diferencia relevante' if v < 0.02 else 'diferencia relevante'}")

    if "e" in partes:
        # Años naturales completos de train con la serie a la venta todo el año
        completos = sorted(y for y, n in cal.groupby("year")["dia_num"].nunique().items() if n >= 365)
        x = largo[largo["year"].isin(completos)]
        filas_anio = x.groupby(["id", "year"], observed=True)["dia_num"].size()
        anios_ok = filas_anio[filas_anio >= 365].reset_index()[["id", "year"]]
        x = x.merge(anios_ok, on=["id", "year"])
        n_anios = anios_ok.groupby("id", observed=True).size()
        validas = n_anios[n_anios >= 2].index
        x = x[x["id"].isin(validas)]
        mes = x.groupby(["id", "month"], observed=True)["ventas"].sum().unstack(fill_value=0)
        total = mes.sum(axis=1)
        top3 = mes.apply(lambda r: np.sort(r.to_numpy())[-3:].sum(), axis=1)
        con = pd.DataFrame({"pct_top3": 100 * top3 / total, "anios_completos": n_anios.reindex(mes.index)}).dropna()
        con["dept_id"] = [i.split("_")[0] + "_" + i.split("_")[1] for i in con.index.astype(str)]
        con.round(4).to_csv(salida / "concentracion_estacional_series.csv", index_label="id")
        def resumen(s):
            return pd.Series({"n_series": len(s), "p10": s.quantile(.1), "p25": s.quantile(.25), "mediana": s.median(),
                              "p75": s.quantile(.75), "p90": s.quantile(.9), "n_gt_50": int((s > 50).sum()),
                              "pct_gt_50": 100 * (s > 50).mean()})
        dist = pd.concat([resumen(con["pct_top3"]).to_frame("TOTAL").T,
                          con.groupby("dept_id")["pct_top3"].apply(resumen).unstack()])
        dist.round(3).to_csv(salida / "concentracion_estacional_departamento.csv", index_label="grupo")
        print(f"[c5e] series con ≥ 2 años completos ({completos}): {len(con):,}; reparto uniforme = 25 %; "
              f"series sin ventas en esos años excluidas: {int((total == 0).sum())}")
        print(dist.round(2).to_string())
    informar_memoria("c5")


# ------------------------------------------------------------------ c6

def c6(cfg):
    """Tendencia anual (E6) con las 30.490 series y las mismas medidas que p4_nivel_por_anio_categoria.csv.

    Control: la misma pasada, solo con las series de la muestra, debe reproducir ese fichero.
    indice_con_cierres es el índice sin excluir los tienda-días cerrados, como en P2 y el resto de P4.
    """
    rutas, division, salida = _contexto(cfg)
    T, interim, filas = division.dia_fin_train, cfg["rutas"]["interim"], cfg["carga"]["filas_por_bloque"]
    cal = pd.read_parquet(interim / "calendar_train.parquet", columns=["dia_num", "year"]).sort_values("dia_num")
    _sin_fuga(cal, division)
    anio = cal["year"].to_numpy()
    dias = cal.groupby("year").size()
    completos = dias.index[dias >= 365]
    inicio_panel = int(cal.loc[cal["year"] == completos[0], "dia_num"].min())
    primer_dia = leer_clasificacion(interim, division, ["id", "primer_dia"]).set_index("id")["primer_dia"]
    muestra = pd.read_parquet(interim / "ventas_muestra_largo.parquet", columns=["id"])["id"].astype(str).unique()
    cerrado = dias_tienda_cerrada(rutas["ventas"], T, filas)

    partes = []
    for bloque in leer_ventas_ancho(rutas["ventas"], T, filas):
        ids = bloque["id"].astype(str)
        ventas = bloque[[f"d_{i}" for i in range(1, T + 1)]].to_numpy(np.float64)
        primer = ids.map(primer_dia).to_numpy()
        primer = np.where(primer < 1, T + 1, primer)   # sin precio en train
        abierto = ~np.vstack([cerrado[str(t)] for t in bloque["store_id"]])
        validos = mascara_dias_validos(primer, abierto)
        en_venta = mascara_dias_validos(primer, np.ones_like(abierto))
        with np.errstate(divide="ignore", invalid="ignore"):
            media = ventas.sum(axis=1) / en_venta.sum(axis=1)
        for a in dias.index:
            j = anio == a
            unidades = ventas[:, j].sum(axis=1)
            partes.append(pd.DataFrame({
                "id": ids.to_numpy(), "cat_id": bloque["cat_id"].astype(str).to_numpy(), "year": a, "primer": primer,
                "con_indice": media > 0, "unidades": unidades, "validos": validos[:, j].sum(axis=1),
                "en_venta": en_venta[:, j].sum(axis=1),
                "suma_indice": np.divide(unidades, media, out=np.zeros(len(ids)), where=media > 0)}))
    series = pd.concat(partes, ignore_index=True)

    def resumir(base: pd.DataFrame) -> pd.DataFrame:
        tablas = []
        for panel, d in (("todas", base), ("fijo", base[base["primer"] <= inicio_panel])):
            for grupo in ["TOTAL"] + CATS:
                x = d if grupo == "TOTAL" else d[d["cat_id"] == grupo]
                g, gi = x.groupby("year"), x[x["con_indice"]].groupby("year")
                tablas.append(pd.DataFrame({
                    "panel": panel, "grupo": grupo, "ventas_medias": g["unidades"].sum() / g["validos"].sum(),
                    "series_activas": x[x["validos"] > 0].groupby("year").size(), "dias": dias,
                    "unidades_diarias": g["unidades"].sum() / dias,
                    "indice": gi["suma_indice"].sum() / gi["validos"].sum(),
                    "indice_con_cierres": gi["suma_indice"].sum() / gi["en_venta"].sum()}).reset_index())
        return pd.concat(tablas, ignore_index=True).assign(anio_completo=lambda d: d["year"].isin(completos))

    claves = ["panel", "grupo", "year"]
    vigente = pd.read_csv(cfg["rutas"]["eda"] / "p4_nivel_por_anio_categoria.csv").set_index(claves)
    control = resumir(series[series["id"].isin(muestra)]).set_index(claves).loc[vigente.index]
    dif = {c: float((control[c] - vigente[c]).abs().max())
           for c in ("ventas_medias", "series_activas", "dias", "unidades_diarias", "indice")}
    print(f"[c6] control con la muestra, diferencia máxima: {dif}")
    if max(dif.values()) > 1e-3:
        raise AssertionError("La muestra no reproduce p4_nivel_por_anio_categoria.csv")

    res = resumir(series)
    res.round(4).to_csv(salida / "tendencia_anual_30490.csv", index=False)
    print(f"[c6] efecto máximo de los días cerrados en el índice anual: 30.490 series "
          f"{(res['indice'] - res['indice_con_cierres']).abs().max():.4f}; muestra "
          f"{(control['indice'] - control['indice_con_cierres']).abs().max():.4f}")
    x = res[res["anio_completo"]].set_index(claves)[["unidades_diarias", "indice", "series_activas"]].unstack()
    for medida in ("unidades_diarias", "indice", "series_activas"):
        cambio = 100 * (x[medida][completos[-1]] / x[medida][completos[0]] - 1)
        print(f"[c6] {medida}, cambio {completos[0]}-{completos[-1]} (%):\n" + cambio.round(1).unstack(0).to_string())
    informar_memoria("c6")


# ------------------------------------------------------------------ main

if __name__ == "__main__":
    cfg = cargar_config()
    for nombre in sys.argv[1:] or ["c1", "c2", "c3", "c4"]:
        globals()[nombre](cfg)
