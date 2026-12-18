#!/usr/bin/env python3
"""AquaGrid Analytics — Pipeline Executivo de Saneamento & Perdas Hídricas.

Auditoria quantitativa de 500 Distritos de Medição e Controle (DMCs) baseada
nos padrões do SNIS (IN049), IWA Water Balance e Novo Marco Legal do
Saneamento (Lei 14.026/2020 — Meta 2033 <= 25% de perdas na distribuição).
"""

from __future__ import annotations

import io
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.express as px
import seaborn as sns

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
elif isinstance(getattr(sys.stdout, "buffer", None), io.BufferedWriter):
    sys.stdout = io.TextIOWrapper(
        sys.stdout.buffer, encoding="utf-8", errors="replace"
    )

META_MARCO_LEGAL_NRW_PCT: float = 25.0
LIMIAR_CRITICO_NRW_PCT: float = 40.0
LIMIAR_SOBREPRESSAO_MCA: float = 40.0
LIMIAR_PRESSAO_OTIMA_MCA: float = 32.0
LIMIAR_HIDROMETRO_OBSOLETO_ANOS: float = 7.0
LIMIAR_HIDROMETRO_NOVO_ANOS: float = 4.0

OUTPUT_DIR: Path = Path("relatorios_saneamento_aquagrid")
DATASET_CSV: Path = Path("dataset_saneamento_perdas_hidricas.csv")
SEABORN_PALETTE: List[str] = [
    "#06B6D4",
    "#0284C7",
    "#F59E0B",
    "#EF4444",
    "#10B981",
]


@dataclass(frozen=True)
class PolicySimulationConfig:
    """Parâmetros financeiros e alavancas do simulador What-If AquaGrid."""

    ativar_vrp_telemetria_iot: bool = True
    ativar_troca_hidrometros_antifraude: bool = True
    ativar_renovacao_rede_pead: bool = True
    custo_vrp_iot_por_dmc_rs: float = 320_000.0
    custo_hidrometro_por_dmc_rs: float = 260_000.0
    custo_renovacao_pead_por_dmc_rs: float = 410_000.0


def classificar_tier_nrw(nrw_pct: float) -> str:
    """Classifica o Índice de Perdas na Distribuição (IN049 / NRW)."""
    if nrw_pct > LIMIAR_CRITICO_NRW_PCT:
        return "Crítico Marco Legal (> 40% NRW)"
    if nrw_pct > META_MARCO_LEGAL_NRW_PCT:
        return "Alerta Regulatório (25% - 40% NRW)"
    return "Meta Marco Legal 2033 (<= 25% NRW)"


def classificar_tiers_nrw(nrw_values: pd.Series | np.ndarray) -> np.ndarray:
    """Classificação vetorizada do Índice de Perdas na Distribuição (NRW)."""
    vals = np.asarray(nrw_values, dtype=float)
    return np.select(
        [vals > LIMIAR_CRITICO_NRW_PCT, vals > META_MARCO_LEGAL_NRW_PCT],
        [
            "Crítico Marco Legal (> 40% NRW)",
            "Alerta Regulatório (25% - 40% NRW)",
        ],
        default="Meta Marco Legal 2033 (<= 25% NRW)",
    )


def classificar_tier_pressao(pressao_mca: float) -> str:
    """Classifica o estresse hidráulico da rede (regra FAVAD/IWA)."""
    if pressao_mca > LIMIAR_SOBREPRESSAO_MCA:
        return "Sobrepressão Crítica (> 40 m.c.a.)"
    if pressao_mca > LIMIAR_PRESSAO_OTIMA_MCA:
        return "Pressão Elevada (32 - 40 m.c.a.)"
    return "Pressão Ótima (<= 32 m.c.a.)"


def classificar_tiers_pressao(
    pressoes_mca: pd.Series | np.ndarray,
) -> np.ndarray:
    """Classificação vetorizada do estresse hidráulico (m.c.a.)."""
    vals = np.asarray(pressoes_mca, dtype=float)
    return np.select(
        [vals > LIMIAR_SOBREPRESSAO_MCA, vals > LIMIAR_PRESSAO_OTIMA_MCA],
        [
            "Sobrepressão Crítica (> 40 m.c.a.)",
            "Pressão Elevada (32 - 40 m.c.a.)",
        ],
        default="Pressão Ótima (<= 32 m.c.a.)",
    )


def classificar_tier_hidrometro(idade_anos: float) -> str:
    """Classifica a obsolescência do parque de hidrômetros."""
    if idade_anos > LIMIAR_HIDROMETRO_OBSOLETO_ANOS:
        return "Parque Obsoleto (> 7 anos)"
    if idade_anos > LIMIAR_HIDROMETRO_NOVO_ANOS:
        return "Desgaste Moderado (4 - 7 anos)"
    return "Parque Renovado (<= 4 anos)"


def classificar_tiers_hidrometro(
    idades_anos: pd.Series | np.ndarray,
) -> np.ndarray:
    """Classificação vetorizada da idade média de hidrômetros."""
    vals = np.asarray(idades_anos, dtype=float)
    return np.select(
        [
            vals > LIMIAR_HIDROMETRO_OBSOLETO_ANOS,
            vals > LIMIAR_HIDROMETRO_NOVO_ANOS,
        ],
        ["Parque Obsoleto (> 7 anos)", "Desgaste Moderado (4 - 7 anos)"],
        default="Parque Renovado (<= 4 anos)",
    )


def _normalize_bool_column(series: pd.Series) -> pd.Series:
    """Converte coluna booleana ou int (0/1) ou texto em dtype bool seguro."""
    if pd.api.types.is_object_dtype(series) or pd.api.types.is_string_dtype(
        series
    ):
        return (
            series.astype(str)
            .str.strip()
            .str.lower()
            .isin(["true", "1", "sim"])
        )
    return series.astype(bool)


def carregar_dados(csv_path: Optional[Path] = None) -> pd.DataFrame:
    """Carrega o CSV oficial do AquaGrid e aplica regras vetorizadas SNIS."""
    df = pd.read_csv(csv_path or DATASET_CSV)
    df["possui_telemetria_vrp_iot"] = _normalize_bool_column(
        df["possui_telemetria_vrp_iot"]
    )
    df["tier_perdas_nrw"] = classificar_tiers_nrw(df["indice_perdas_totais_pct"])
    df["tier_pressao"] = classificar_tiers_pressao(df["pressao_media_mca"])
    df["tier_hidrometro"] = classificar_tiers_hidrometro(
        df["idade_media_hidrometros_anos"]
    )
    return df


def media_ponderada(
    df: pd.DataFrame,
    col: str,
    peso: str = "volume_produzido_anual_m3",
) -> float:
    """Calcula média ponderada pelo volume produzido (padrão SNIS)."""
    total_peso = float(df[peso].sum())
    if total_peso <= 0.0:
        return 0.0
    return float((df[col] * df[peso]).sum() / total_peso)


def calcular_kpis_executivos(df: pd.DataFrame) -> Dict[str, float]:
    """Calcula KPIs consolidados e provas causais do portfólio AquaGrid."""
    iot_mask = _normalize_bool_column(df["possui_telemetria_vrp_iot"])
    com_iot = df.loc[iot_mask]
    sem_iot = df.loc[~iot_mask]
    sobrepressao = df.loc[df["pressao_media_mca"] > LIMIAR_SOBREPRESSAO_MCA]
    pressao_otima = df.loc[
        df["pressao_media_mca"] <= LIMIAR_PRESSAO_OTIMA_MCA
    ]
    obsoletos = df.loc[
        df["idade_media_hidrometros_anos"] > LIMIAR_HIDROMETRO_OBSOLETO_ANOS
    ]
    renovados = df.loc[
        df["idade_media_hidrometros_anos"] <= LIMIAR_HIDROMETRO_NOVO_ANOS
    ]
    vol_total = float(df["volume_produzido_anual_m3"].sum())

    return {
        "total_dmcs": float(len(df)),
        "ligacoes_ativas": float(df["ligacoes_ativas"].sum()),
        "extensao_rede_km": float(df["extensao_rede_km"].sum()),
        "volume_produzido_m3": vol_total,
        "receita_faturada_rs": float(df["receita_faturada_anual_rs"].sum()),
        "nrw_medio_pct": round(
            media_ponderada(df, "indice_perdas_totais_pct"), 1
        ),
        "perdas_reais_pct": round(
            media_ponderada(df, "perdas_reais_fisicas_pct"), 1
        ),
        "perdas_aparentes_pct": round(
            media_ponderada(df, "perdas_aparentes_comerciais_pct"), 1
        ),
        "pressao_media_mca": round(
            media_ponderada(df, "pressao_media_mca"), 1
        ),
        "idade_hidrometro_anos": round(
            media_ponderada(df, "idade_media_hidrometros_anos"), 1
        ),
        "cobertura_iot_vrp_pct": round(
            float(com_iot["volume_produzido_anual_m3"].sum())
            / max(1.0, vol_total)
            * 100.0,
            1,
        ),
        "dreno_total_rs": float(df["dreno_hidrico_total_anual_rs"].sum()),
        "custo_perdas_reais_rs": float(df["custo_perdas_reais_anual_rs"].sum()),
        "perda_aparente_rs": float(
            df["receita_perdida_aparente_anual_rs"].sum()
        ),
        "nrw_com_iot_pct": round(
            media_ponderada(com_iot, "indice_perdas_totais_pct"), 1
        ),
        "nrw_sem_iot_pct": round(
            media_ponderada(sem_iot, "indice_perdas_totais_pct"), 1
        ),
        "pressao_com_iot_mca": round(
            media_ponderada(com_iot, "pressao_media_mca"), 1
        ),
        "pressao_sem_iot_mca": round(
            media_ponderada(sem_iot, "pressao_media_mca"), 1
        ),
        "rupturas_sobrepressao_km": round(
            media_ponderada(
                sobrepressao, "rupturas_por_km_ano", peso="extensao_rede_km"
            ),
            2,
        ),
        "rupturas_otima_km": round(
            media_ponderada(
                pressao_otima, "rupturas_por_km_ano", peso="extensao_rede_km"
            ),
            2,
        ),
        "aparentes_obsoleto_pct": round(
            media_ponderada(obsoletos, "perdas_aparentes_comerciais_pct"), 1
        ),
        "aparentes_renovado_pct": round(
            media_ponderada(renovados, "perdas_aparentes_comerciais_pct"), 1
        ),
    }


def simular_plano_marco_legal(
    df: pd.DataFrame,
    cfg: Optional[PolicySimulationConfig] = None,
) -> Dict[str, float]:
    """Simula de forma vetorizada as 3 alavancas de redução de perdas."""
    policy = cfg or PolicySimulationConfig()

    reais_orig = df["perdas_reais_fisicas_pct"].to_numpy(dtype=float)
    ap_orig = df["perdas_aparentes_comerciais_pct"].to_numpy(dtype=float)
    nrw_orig = df["indice_perdas_totais_pct"].to_numpy(dtype=float)
    press_orig = df["pressao_media_mca"].to_numpy(dtype=float)
    idade = df["idade_media_hidrometros_anos"].to_numpy(dtype=float)
    rupturas = df["rupturas_por_km_ano"].to_numpy(dtype=float)
    custo_reais_rest = df["custo_perdas_reais_anual_rs"].to_numpy(dtype=float)
    perda_ap_rest = df["receita_perdida_aparente_anual_rs"].to_numpy(
        dtype=float
    )
    pesos = df["volume_produzido_anual_m3"].to_numpy(dtype=float)
    iot_bool = _normalize_bool_column(df["possui_telemetria_vrp_iot"]).to_numpy()

    reais_proj = reais_orig.copy()
    ap_proj = ap_orig.copy()
    press_proj = press_orig.copy()

    capex_total = 0.0
    impactados_mask = np.zeros(len(df), dtype=bool)
    eco_vrp = 0.0
    eco_hidro = 0.0
    eco_pead = 0.0

    # Alavanca 1: VRP + Telemetria IoT
    if policy.ativar_vrp_telemetria_iot:
        e1 = (~iot_bool) & ((press_proj >= 35.0) | (reais_proj >= 19.0))
        f1 = np.where(press_proj > LIMIAR_SOBREPRESSAO_MCA, 0.42, 0.34)
        e1_r = np.where(e1, custo_reais_rest * f1, 0.0)
        e1_a = np.where(e1, perda_ap_rest * 0.12, 0.0)
        eco_vrp = float((e1_r + e1_a).sum())
        custo_reais_rest = custo_reais_rest - e1_r
        perda_ap_rest = perda_ap_rest - e1_a
        capex_total += float(e1.sum()) * policy.custo_vrp_iot_por_dmc_rs
        reais_proj = np.where(e1, np.maximum(7.5, reais_proj * (1.0 - f1)), reais_proj)
        ap_proj = np.where(e1, np.maximum(4.5, ap_proj * 0.90), ap_proj)
        queda_p = np.where(press_orig > 40.0, 11.5, 6.8)
        press_proj = np.where(
            e1, np.maximum(25.0, press_proj - queda_p), press_proj
        )
        impactados_mask |= e1

    # Alavanca 2: Troca de Hidrômetros + Antifraude IA
    if policy.ativar_troca_hidrometros_antifraude:
        e2 = (idade >= 6.5) | (ap_orig >= 11.0)
        f2 = np.where(idade > 7.0, 0.56, 0.44)
        e2_a = np.where(e2, perda_ap_rest * f2, 0.0)
        eco_hidro = float(e2_a.sum())
        perda_ap_rest = perda_ap_rest - e2_a
        capex_total += float(e2.sum()) * policy.custo_hidrometro_por_dmc_rs
        ap_proj = np.where(e2, np.maximum(3.8, ap_proj * (1.0 - f2)), ap_proj)
        impactados_mask |= e2

    # Alavanca 3: Renovação de Rede PEAD
    if policy.ativar_renovacao_rede_pead:
        e3 = (rupturas >= 1.7) | (reais_orig >= 24.0)
        f3 = np.where(rupturas >= 2.4, 0.38, 0.30)
        e3_r = np.where(e3, custo_reais_rest * f3, 0.0)
        eco_pead = float(e3_r.sum())
        custo_reais_rest = custo_reais_rest - e3_r
        capex_total += float(e3.sum()) * policy.custo_renovacao_pead_por_dmc_rs
        reais_proj = np.where(
            e3, np.maximum(6.8, reais_proj * (1.0 - f3)), reais_proj
        )
        impactados_mask |= e3

    nrw_proj = np.minimum(nrw_orig, reais_proj + ap_proj)
    vol_recuperado = float(
        (pesos * (np.maximum(0.0, nrw_orig - nrw_proj) / 100.0)).sum()
    )
    vol_total = max(1.0, float(pesos.sum()))
    eco_total = eco_vrp + eco_hidro + eco_pead

    return {
        "nrw_projetado_pct": round(float((nrw_proj * pesos).sum() / vol_total), 1),
        "pressao_projetada_mca": round(
            float((press_proj * pesos).sum() / vol_total), 1
        ),
        "volume_recuperado_m3": round(vol_recuperado),
        "economia_vrp_iot_rs": round(eco_vrp),
        "economia_hidrometros_rs": round(eco_hidro),
        "economia_pead_rs": round(eco_pead),
        "economia_total_rs": round(eco_total),
        "capex_ano1_rs": round(capex_total),
        "ganho_liquido_ano1_rs": round(eco_total - capex_total),
        "payback_meses": (
            round((capex_total / eco_total) * 12.0, 1) if eco_total > 0 else 0.0
        ),
        "roi_multiplo": (
            round(eco_total / capex_total, 2) if capex_total > 0 else 0.0
        ),
        "dmcs_impactados": float(impactados_mask.sum()),
    }


def responder_pergunta_1(df: pd.DataFrame) -> pd.DataFrame:
    """Pergunta 1: Quais perfis de rede concentram maior dreno e NRW?"""
    work = df.copy()
    work["w_nrw"] = (
        work["indice_perdas_totais_pct"] * work["volume_produzido_anual_m3"]
    )
    resumo = work.groupby("perfil_rede", as_index=False).agg(
        dmcs=("id_dmc", "count"),
        volume_m3=("volume_produzido_anual_m3", "sum"),
        w_nrw=("w_nrw", "sum"),
        dreno_rs=("dreno_hidrico_total_anual_rs", "sum"),
    )
    resumo["dreno_m"] = (resumo["dreno_rs"] / 1e6).round(2)
    resumo["nrw_medio_pct"] = (resumo["w_nrw"] / resumo["volume_m3"]).round(1)
    return (
        resumo[["perfil_rede", "dmcs", "volume_m3", "nrw_medio_pct", "dreno_m"]]
        .sort_values("dreno_m", ascending=False)
        .reset_index(drop=True)
    )


def responder_pergunta_2(df: pd.DataFrame) -> pd.DataFrame:
    """Pergunta 2: Impacto da sobrepressão nas rupturas e perdas reais."""
    work = df.copy()
    work["w_rup"] = work["rupturas_por_km_ano"] * work["extensao_rede_km"]
    work["w_reais"] = (
        work["perdas_reais_fisicas_pct"] * work["volume_produzido_anual_m3"]
    )
    resumo = work.groupby("tier_pressao", as_index=False).agg(
        dmcs=("id_dmc", "count"),
        extensao_km=("extensao_rede_km", "sum"),
        volume_m3=("volume_produzido_anual_m3", "sum"),
        w_rup=("w_rup", "sum"),
        w_reais=("w_reais", "sum"),
    )
    resumo["rupturas_por_km_ano"] = (
        resumo["w_rup"] / resumo["extensao_km"]
    ).round(2)
    resumo["perdas_reais_pct"] = (
        resumo["w_reais"] / resumo["volume_m3"]
    ).round(1)
    return (
        resumo[
            [
                "tier_pressao",
                "dmcs",
                "extensao_km",
                "rupturas_por_km_ano",
                "perdas_reais_pct",
            ]
        ]
        .sort_values("rupturas_por_km_ano", ascending=False)
        .reset_index(drop=True)
    )


def responder_pergunta_3(
    df: pd.DataFrame,
    cfg: Optional[PolicySimulationConfig] = None,
) -> Dict[str, float]:
    """Pergunta 3: ROI, payback e novo NRW do Plano Marco Legal 2033."""
    return simular_plano_marco_legal(df, cfg=cfg)


def answer_business_questions(
    df: pd.DataFrame,
    cfg: Optional[PolicySimulationConfig] = None,
) -> Dict[str, Any]:
    """Consolida as respostas analíticas para a Diretoria de Operações."""
    return {
        "pergunta_1_perfis_rede": responder_pergunta_1(df),
        "pergunta_2_ruptura_pressao": responder_pergunta_2(df),
        "pergunta_3_plano_marco_legal": responder_pergunta_3(df, cfg=cfg),
    }


def gerar_visualizacoes(
    df: pd.DataFrame,
    output_dir: Optional[Path] = None,
) -> Tuple[Path, Path, Path]:
    """Exporta 2 gráficos Seaborn (300 DPI) e 1 scatter interativo Plotly."""
    target_dir = output_dir or OUTPUT_DIR
    target_dir.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", context="notebook")

    # Gráfico 1: Dreno Hídrico Anual e NRW Médio por Perfil de Rede
    resumo = responder_pergunta_1(df)
    fig1, ax1 = plt.subplots(figsize=(11.5, 5.5))
    sns.barplot(
        data=resumo,
        x="dreno_m",
        y="perfil_rede",
        hue="perfil_rede",
        palette=SEABORN_PALETTE,
        legend=False,
        ax=ax1,
    )
    ax1.set_xlim(0, float(resumo["dreno_m"].max()) * 1.42)
    for idx, row in resumo.iterrows():
        ax1.text(
            float(row["dreno_m"]) + 4.0,
            idx,
            f"R$ {row['dreno_m']:.1f}M  ({row['nrw_medio_pct']:.1f}% NRW)",
            va="center",
            fontsize=9.5,
            fontweight="bold",
            color="#1e293b",
        )
    ax1.set_title(
        "AquaGrid Q1 — Dreno Financeiro Anual por Perfil de Rede (R$ Milhões)",
        fontsize=12.5,
        fontweight="bold",
        pad=14,
    )
    ax1.set_xlabel("Dreno Hídrico Evitável (R$ Milhões/ano)", fontsize=11)
    ax1.set_ylabel("")
    plt.tight_layout()
    path_q1 = target_dir / "q1_dreno_hidrico_por_perfil.png"
    fig1.savefig(path_q1, dpi=300)
    plt.close(fig1)

    # Gráfico 2: Pressão Média vs. Perdas Reais com e sem Telemetria IoT + VRP
    plot_df = df.copy()
    plot_df["status_telemetria"] = np.where(
        _normalize_bool_column(plot_df["possui_telemetria_vrp_iot"]),
        "Com Telemetria IoT + VRP",
        "Sem Telemetria (Manual)",
    )
    fig2, ax2 = plt.subplots(figsize=(10.5, 5.8))
    sns.scatterplot(
        data=plot_df,
        x="pressao_media_mca",
        y="perdas_reais_fisicas_pct",
        hue="status_telemetria",
        hue_order=["Sem Telemetria (Manual)", "Com Telemetria IoT + VRP"],
        palette={
            "Sem Telemetria (Manual)": "#EF4444",
            "Com Telemetria IoT + VRP": "#10B981",
        },
        alpha=0.80,
        s=65,
        ax=ax2,
    )
    ax2.axvline(
        LIMIAR_SOBREPRESSAO_MCA,
        color="#F59E0B",
        linestyle="--",
        linewidth=1.8,
        label="Sobrepressão Crítica (40 m.c.a.)",
    )
    ax2.set_title(
        "AquaGrid Q2 — Pressão na Rede (m.c.a.) vs. Perdas Reais Físicas (%)",
        fontsize=12.5,
        fontweight="bold",
        pad=14,
    )
    ax2.set_xlabel("Pressão Média na Rede (m.c.a.)", fontsize=11)
    ax2.set_ylabel("Perdas Reais / Físicas (%)", fontsize=11)
    ax2.legend(title="Cobertura Telemetria VRP", loc="upper left")
    plt.tight_layout()
    path_q2 = target_dir / "q2_pressao_vs_perdas_reais_iot.png"
    fig2.savefig(path_q2, dpi=300)
    plt.close(fig2)

    # Gráfico 3: Matriz Interativa Plotly Dark de Risco Hídrico (500 DMCs)
    fig_plotly = px.scatter(
        plot_df,
        x="pressao_media_mca",
        y="indice_perdas_totais_pct",
        size="dreno_hidrico_total_anual_rs",
        color="concessao_regional",
        hover_name="id_dmc",
        hover_data=[
            "perfil_rede",
            "idade_media_hidrometros_anos",
            "rupturas_por_km_ano",
            "status_telemetria",
            "dreno_hidrico_total_anual_rs",
        ],
        title=(
            "AquaGrid — Mapa Interativo de Risco Hídrico "
            "(500 DMCs | Meta Marco Legal 25%)"
        ),
        labels={
            "pressao_media_mca": "Pressão Média na Rede (m.c.a.)",
            "indice_perdas_totais_pct": "Índice de Perdas NRW (%)",
            "concessao_regional": "Concessão Regional",
        },
        template="plotly_dark",
    )
    fig_plotly.add_hline(
        y=META_MARCO_LEGAL_NRW_PCT,
        line_dash="dash",
        line_color="#10B981",
        annotation_text="Meta Marco Legal 2033 (25% NRW)",
    )
    fig_plotly.add_vline(
        x=LIMIAR_SOBREPRESSAO_MCA,
        line_dash="dot",
        line_color="#F59E0B",
        annotation_text="Sobrepressão (40 m.c.a.)",
    )
    path_plotly = target_dir / "q3_matriz_interativa_dmcs_aquagrid.html"
    fig_plotly.write_html(str(path_plotly), include_plotlyjs="cdn")
    return path_q1, path_q2, path_plotly


def main() -> None:
    """Executa o pipeline AquaGrid ponta a ponta."""
    df = carregar_dados()
    kpis = calcular_kpis_executivos(df)
    sim = simular_plano_marco_legal(df, PolicySimulationConfig())
    gerar_visualizacoes(df, OUTPUT_DIR)

    print("=" * 78)
    print("AQUAGRID ANALYTICS — SANEAMENTO & MARCO LEGAL (LEI 14.026/2020)")
    print("=" * 78)
    print(
        f"DMCs: {int(kpis['total_dmcs'])} | Ligações: "
        f"{int(kpis['ligacoes_ativas']):,} | Rede: "
        f"{kpis['extensao_rede_km']:,.1f} km"
    )
    print(
        f"NRW Médio: {kpis['nrw_medio_pct']:.1f}% -> Projetado: "
        f"{sim['nrw_projetado_pct']:.1f}% | Vol. Recuperado: "
        f"{sim['volume_recuperado_m3'] / 1e6:.1f}M m³/ano"
    )
    print(
        f"Dreno Atual: R$ {kpis['dreno_total_rs'] / 1e6:.2f}M/ano | "
        f"Economia Plano: R$ {sim['economia_total_rs'] / 1e6:.2f}M | "
        f"CAPEX: R$ {sim['capex_ano1_rs'] / 1e6:.2f}M | "
        f"Payback: {sim['payback_meses']:.1f}m | ROI: {sim['roi_multiplo']}x"
    )
    print(f"Relatórios visuais salvos em: {OUTPUT_DIR.resolve()}")


if __name__ == "__main__":
    main()
