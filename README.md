# 💧 AquaGrid Analytics — Saneamento Básico, Combate a Perdas Hídricas (IN049) & Meta do Marco Legal 2033

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-Vectorized-150458?style=for-the-badge&logo=pandas&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-1.26%2B-013243?style=for-the-badge&logo=numpy&logoColor=white)
![Seaborn](https://img.shields.io/badge/Seaborn-300%20DPI%20Charts-4C72B0?style=for-the-badge)
![Plotly](https://img.shields.io/badge/Plotly-Interactive%20NRW%20Map-3F4F75?style=for-the-badge&logo=plotly&logoColor=white)
![Pytest](https://img.shields.io/badge/Pytest-10%2F10%20Passed-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)
[![CI Pipeline](https://github.com/wendellbarbosacosta-cmyk/aquagrid-water-sanitation-projeto/actions/workflows/ci.yml/badge.svg)](https://github.com/wendellbarbosacosta-cmyk/aquagrid-water-sanitation-projeto/actions/workflows/ci.yml)
![Regulação](https://img.shields.io/badge/SNIS%20%7C%20ANA-Lei%2014.026%2F2020-06B6D4?style=for-the-badge)
![PEP 8](https://img.shields.io/badge/Code%20Style-PEP%208-10B981?style=for-the-badge)

> **Projeto Executivo de Data Analytics no setor de Saneamento Básico & Distribuição de Água.** Auditoria quantitativa de **500 Distritos de Medição e Controle (DMCs)** — abrangendo **3.753.531 ligações ativas**, **40.103,2 km de rede**, **882,9 milhões de m³/ano produzidos** e **R$ 3,42 bilhões/ano** em receita faturada — diagnosticando um **Índice de Perdas (IN049 / NRW) de 44,1%**, um **dreno financeiro evitável de R$ 889,28M/ano** e estruturando um plano de modernização para atingir **20,9% de perdas** (cumprindo a meta de <= 25% do Novo Marco Legal do Saneamento) com **payback de 8,5 meses** e **ROI de 1,40x no Ano 1**.

---

## 📌 1. Contexto do Problema de Negócio

Com o **Novo Marco Legal do Saneamento (Lei nº 14.026/2020)** e as metas regulatórias da **ANA / SNIS**, concessionárias de água precisam reduzir o **Índice de Perdas na Distribuição (IN049 / NRW)** para **<= 25% até 2033**. Na rede auditada pelo **AquaGrid**, **389,3 milhões de m³/ano** de água tratada são perdidos (**44,1%**), drenando **R$ 889,28 milhões/ano**:
- **Perdas Reais / Físicas (27,8% | R$ 422,11M/ano — 47,5%):** vazamentos ocultos em redes de ferro fundido e rompimentos por sobrepressão (> 40 m.c.a.).
- **Perdas Aparentes / Comerciais (16,6% | R$ 467,17M/ano — 52,5%):** submedição crônica em hidrômetros obsoletos (> 7 anos) e fraudes comerciais.

---

## 🎯 2. KPIs Principais Analisados (SNIS / IWA)

| KPI Executivo | Baseline (500 DMCs) | Meta Marco Legal / IWA | Diagnóstico |
| :--- | :---: | :---: | :--- |
| **Índice de Perdas na Distribuição (IN049 / NRW)** | **44,1%** | **<= 25,0%** | 296 DMCs em estado Crítico (> 40% NRW) |
| **Dreno Financeiro Anual Evitável** | **R$ 889,28M/ano** | Corte >= 50% | R$ 422,11M Reais + R$ 467,17M Aparentes |
| **Pressão Média na Rede (m.c.a.)** | **42,0 m.c.a.** | **<= 32,0 m.c.a.** | 303 DMCs em Sobrepressão (> 40 m.c.a.) |
| **Idade Média dos Hidrômetros** | **7,2 anos** | **<= 5,0 anos** | 288 DMCs com Parque Obsoleto (> 7 anos) |
| **Cobertura Telemetria IoT + VRP Ativa** | **32,1%** (167 DMCs) | **>= 75,0%** | Principal alavanca de redução de pressão e NRW |

---

## 📊 3. Principais Insights Visuais & Storytelling (Q1–Q3)

- **Q1 (Concentração de Perdas):** **Rede Antiga Ferro Fundido (> 40 anos)** (R$ 302,04M | 51,5% NRW) e **Expansão Periférica & Alta Pressão** (R$ 279,59M | 54,2% NRW) concentram **65,4% (R$ 581,62M)** de todo o prejuízo. Geograficamente, **RM do Rio (RJ)** (R$ 256,63M | 52,7% NRW) e **Nordeste Litoral** (R$ 238,98M | 48,4% NRW) somam 55,7% do dreno frente ao benchmark **Sul Metropolitano** (31,6% NRW).
- **Q2 (Ruptura Física & Prova Causal IoT + VRP):** DMCs em sobrepressão (> 40 m.c.a.) sofrem **4,05 rupturas/km/ano** e **35,1%** de perdas reais contra **0,70 rupturas/km/ano** e **10,6%** em pressão ótima (**5,8x mais rupturas**). Hidrômetros > 7 anos registram **20,5%** de perdas aparentes contra **6,4%** nos renovados (**3,2x mais submedição**). DMCs com **IoT + VRP** atingem **25,5% de NRW** e **30,0 m.c.a.** contra **52,9%** e **47,7 m.c.a.** nos manuais (**-27,4 p.p.**).
- **Q3 (Plano Marco Legal 2033 — ROI 1,40x | Payback 8,5m):** Combinar VRP+IoT (R$ 187,87M/ano), Troca de Hidrômetros + Antifraude IA (R$ 204,42M/ano) e Renovação PEAD (R$ 78,70M/ano) impacta **396 DMCs**, reduz o NRW para **20,9% (-23,2 p.p.)**, recupera **204,6M m³/ano**, economiza **R$ 470,98M/ano** sobre CAPEX de **R$ 335,48M** e gera **+R$ 135,50M líquidos no Ano 1**.

---

## 4. Relatórios Visuais Gerados pelo Pipeline

### Dreno Hídrico Anual & NRW Médio por Perfil de Rede
![Dreno Hídrico por Perfil de Rede](./relatorios_saneamento_aquagrid/q1_dreno_hidrico_por_perfil.png)

### Pressão Média na Rede (m.c.a.) vs. Perdas Reais Físicas (%)
![Pressão vs Perdas Reais IoT](./relatorios_saneamento_aquagrid/q2_pressao_vs_perdas_reais_iot.png)

> 📊 **Mapa Interativo de Risco Hídrico:** Abra [`q3_matriz_interativa_dmcs_aquagrid.html`](./relatorios_saneamento_aquagrid/q3_matriz_interativa_dmcs_aquagrid.html) no navegador para explorar o gráfico Plotly Dark (*Pressão Média m.c.a. × Índice NRW % × Dreno R$* nos 500 DMCs).

---

## ⚙️ 5. Como Executar Localmente

```bash
# 1. Clonar o repositório dedicado
git clone https://github.com/wendellbarbosacosta-cmyk/aquagrid-water-sanitation-projeto.git
cd aquagrid-water-sanitation-projeto

# 2. Instalar dependências
pip install -r requirements.txt

# 3. Executar a suíte completa de testes unitários (10 testes SNIS/ANA)
pytest -v

# 4. Executar o pipeline analítico (gráficos 300 DPI + mapa interativo HTML)
python pipeline_water_sanitation_analytics.py
```

---

## 🚀 6. Próximos Passos (Fase 2 do Projeto)

1. **Vazão Mínima Noturna em Tempo Real (Minimum Night Flow + Isolation Forest):** Telemetria MQTT/LoRaWAN entre 02h e 04h para detecção automática de vazamentos ocultos em < 4 horas.
2. **Gêmeo Digital Hidráulico (EPANET / WNTR + ML):** Otimização dinâmica de setpoints de VRPs por faixa horária e redução do custo energético de bombeamento em horário de ponta.
3. **Score Preditivo de Fraude Comercial (XGBoost):** Cruzamento de histórico de leitura mensal e quedas anômalas para roteirização inteligente de equipes de fiscalização.
4. **Painel Regulatório SNIS/ANA & Covenants ESG:** Trilha mensal auditável de IN049, kWh/m³ e emissões evitadas para captação de Green Bonds / Debêntures Incentivadas.

---

## Autor

**Wendell Barbosa Costa**  
Data Analyst  
GitHub: [@wendellbarbosacosta-cmyk](https://github.com/wendellbarbosacosta-cmyk)

---

## Auditoria e Certificação Técnica (18/12/2026)

- **Correção Crítica de Dtypes (Bug `KeyError`):** A coluna `possui_telemetria_vrp_iot` é armazenada como inteiro (`0/1`) no CSV calibrado; implementada normalização booleana segura (`_normalize_bool_column`) evitando falha de indexação em `df[df["possui_telemetria_vrp_iot"]]`.
- **Vetorização Integral (NumPy / Pandas):** Substituição completa de `.apply(...)` por classificadores vetorizados (`np.select`) e refatoração integral do simulador `simular_plano_marco_legal` (`itertuples` ➔ arrays e máscaras NumPy), preservando controle individual via `@dataclass(frozen=True)` (`PolicySimulationConfig`).
- **Qualidade, Visual & CI/CD:** Adição de backend headless `matplotlib.use("Agg")`, proteção UTF-8 em `stdout`, gráficos Seaborn 300 DPI com rótulos de dreno e NRW ponderado, **10 testes unitários** aprovados em **Pytest** e workflow automatizado no **GitHub Actions**.
