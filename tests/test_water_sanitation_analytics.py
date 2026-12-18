"""Suíte de testes unitários e validação SNIS/ANA AquaGrid Analytics."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from pipeline_water_sanitation_analytics import (
    DATASET_CSV,
    PolicySimulationConfig,
    answer_business_questions,
    calcular_kpis_executivos,
    carregar_dados,
    classificar_tier_hidrometro,
    classificar_tier_nrw,
    classificar_tier_pressao,
    classificar_tiers_hidrometro,
    classificar_tiers_nrw,
    classificar_tiers_pressao,
    gerar_visualizacoes,
    responder_pergunta_1,
    responder_pergunta_2,
    simular_plano_marco_legal,
)


def test_config_defaults_and_immutability() -> None:
    """Garante imutabilidade e parâmetros padrão de CAPEX do AquaGrid."""
    cfg = PolicySimulationConfig()
    assert cfg.custo_vrp_iot_por_dmc_rs == 320_000.0
    assert cfg.custo_hidrometro_por_dmc_rs == 260_000.0
    assert cfg.custo_renovacao_pead_por_dmc_rs == 410_000.0
    with pytest.raises(AttributeError):
        cfg.custo_vrp_iot_por_dmc_rs = 100_000.0  # type: ignore[misc]


def test_scalar_and_vectorized_classifiers() -> None:
    """Verifica paridade total entre classificadores escalares e vetorizados."""
    nrws = [18.0, 25.0, 25.1, 40.0, 40.1, 62.0]
    pressoes = [22.0, 32.0, 32.1, 40.0, 40.1, 52.0]
    idades = [2.0, 4.0, 4.1, 7.0, 7.1, 10.5]

    assert [classificar_tier_nrw(v) for v in nrws] == list(
        classificar_tiers_nrw(np.array(nrws))
    )
    assert [classificar_tier_pressao(v) for v in pressoes] == list(
        classificar_tiers_pressao(np.array(pressoes))
    )
    assert [classificar_tier_hidrometro(v) for v in idades] == list(
        classificar_tiers_hidrometro(np.array(idades))
    )


def test_carregar_dados_normalizes_int_bool_and_schema() -> None:
    """Valida normalização booleana de 0/1 sem crash e schema de 21 colunas."""
    assert DATASET_CSV.exists()
    df = carregar_dados(DATASET_CSV)

    assert df.shape == (500, 21)
    assert df.isna().sum().sum() == 0
    assert pd.api.types.is_bool_dtype(df["possui_telemetria_vrp_iot"])
    assert int(df["possui_telemetria_vrp_iot"].sum()) == 167
    assert int((~df["possui_telemetria_vrp_iot"]).sum()) == 333


def test_calibrated_csv_financial_identities() -> None:
    """Valida consistência financeira e limites operacionais do dataset."""
    df = carregar_dados(DATASET_CSV)
    dreno_diff = (
        df["dreno_hidrico_total_anual_rs"]
        - (
            df["custo_perdas_reais_anual_rs"]
            + df["receita_perdida_aparente_anual_rs"]
        )
    ).abs().max()

    assert dreno_diff == 0
    assert df["indice_perdas_totais_pct"].min() >= 11.0
    assert df["indice_perdas_totais_pct"].max() <= 66.0


def test_calcular_kpis_executivos_snis_weighted() -> None:
    """Valida KPIs ponderados SNIS e provas causais IoT, Pressão e Parque."""
    df = carregar_dados(DATASET_CSV)
    kpis = calcular_kpis_executivos(df)

    assert int(kpis["ligacoes_ativas"]) == 3_753_531
    assert kpis["nrw_medio_pct"] == 44.1
    assert kpis["perdas_reais_pct"] == 27.8
    assert kpis["perdas_aparentes_pct"] == 16.6
    assert kpis["pressao_media_mca"] == 42.0
    assert kpis["idade_hidrometro_anos"] == 7.2
    assert kpis["cobertura_iot_vrp_pct"] == 32.1
    assert round(kpis["dreno_total_rs"] / 1e6, 2) == 889.28
    assert kpis["nrw_com_iot_pct"] == 25.5
    assert kpis["nrw_sem_iot_pct"] == 52.9
    assert kpis["rupturas_sobrepressao_km"] == 4.05
    assert kpis["rupturas_otima_km"] == 0.70
    assert kpis["aparentes_obsoleto_pct"] == 20.5
    assert kpis["aparentes_renovado_pct"] == 6.4


def test_simular_plano_marco_legal_vectorized_full() -> None:
    """Valida ROI, payback, volume recuperado e novo NRW (< 25%)."""
    df = carregar_dados(DATASET_CSV)
    sim = simular_plano_marco_legal(df, PolicySimulationConfig())

    assert int(sim["dmcs_impactados"]) == 396
    assert round(sim["economia_vrp_iot_rs"] / 1e6, 2) == 187.87
    assert round(sim["economia_hidrometros_rs"] / 1e6, 2) == 204.42
    assert round(sim["economia_pead_rs"] / 1e6, 2) == 78.70
    assert round(sim["economia_total_rs"] / 1e6, 2) == 470.98
    assert round(sim["capex_ano1_rs"] / 1e6, 2) == 335.48
    assert round(sim["ganho_liquido_ano1_rs"] / 1e6, 2) == 135.50
    assert sim["payback_meses"] == 8.5
    assert sim["roi_multiplo"] == 1.40
    assert sim["nrw_projetado_pct"] == 20.9
    assert sim["pressao_projetada_mca"] == 34.6
    assert round(sim["volume_recuperado_m3"] / 1e6, 1) == 204.6


def test_simular_plano_respects_policy_toggles() -> None:
    """Garante que desativar todas as alavancas zera CAPEX e economia."""
    df = carregar_dados(DATASET_CSV)
    off_cfg = PolicySimulationConfig(
        ativar_vrp_telemetria_iot=False,
        ativar_troca_hidrometros_antifraude=False,
        ativar_renovacao_rede_pead=False,
    )
    sim = simular_plano_marco_legal(df, off_cfg)

    assert sim["dmcs_impactados"] == 0.0
    assert sim["economia_total_rs"] == 0.0
    assert sim["capex_ano1_rs"] == 0.0
    assert sim["roi_multiplo"] == 0.0


def test_question_1_perfil_rede_concentration() -> None:
    """Confirma liderança de Rede Antiga Ferro Fundido e Expansão no dreno."""
    df = carregar_dados(DATASET_CSV)
    q1 = responder_pergunta_1(df)

    assert q1.loc[0, "perfil_rede"] == "Rede Antiga Ferro Fundido (> 40 anos)"
    assert q1.loc[0, "dreno_m"] == 302.04
    assert q1.loc[0, "nrw_medio_pct"] == 51.5
    assert q1.loc[1, "perfil_rede"] == "Expansão Periférica & Alta Pressão"
    assert q1.loc[1, "dreno_m"] == 279.59
    assert q1.loc[1, "nrw_medio_pct"] == 54.2


def test_question_2_pressure_and_business_questions_structure() -> None:
    """Valida rupturas por pressão e estrutura consolidada de Q1-Q3."""
    df = carregar_dados(DATASET_CSV)
    q2 = responder_pergunta_2(df)
    answers = answer_business_questions(df)

    sobrep = q2.loc[
        q2["tier_pressao"] == "Sobrepressão Crítica (> 40 m.c.a.)"
    ].iloc[0]
    otima = q2.loc[
        q2["tier_pressao"] == "Pressão Ótima (<= 32 m.c.a.)"
    ].iloc[0]
    assert sobrep["rupturas_por_km_ano"] == 4.05
    assert otima["rupturas_por_km_ano"] == 0.70
    assert set(answers.keys()) == {
        "pergunta_1_perfis_rede",
        "pergunta_2_ruptura_pressao",
        "pergunta_3_plano_marco_legal",
    }


def test_gerar_visualizacoes_creates_artifacts(tmp_path: Path) -> None:
    """Valida exportação dos 2 gráficos 300 DPI e do painel Plotly HTML."""
    df = carregar_dados(DATASET_CSV)
    path_q1, path_q2, path_html = gerar_visualizacoes(df, output_dir=tmp_path)

    for artifact in (path_q1, path_q2, path_html):
        assert artifact.exists()
        assert artifact.stat().st_size > 10_000
