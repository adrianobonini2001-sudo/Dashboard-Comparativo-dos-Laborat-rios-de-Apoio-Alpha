import pandas as pd
import streamlit as st
import plotly.graph_objects as go
import re

st.set_page_config(
    page_title="Dashboard Laboratórios",
    layout="wide"
)

# =========================
# CSS PREMIUM
# =========================
st.markdown("""
<style>
.main {
    background-color: transparent;
}

.bloco {
    background: rgba(255, 255, 255, 0.06);
    border: 1px solid rgba(255, 255, 255, 0.10);
    border-radius: 20px;
    padding: 22px;
    box-shadow: 0 4px 14px rgba(0, 0, 0, 0.10);
    margin-bottom: 14px;
    backdrop-filter: blur(6px);
}

.bloco-claro {
    background: rgba(255, 255, 255, 0.04);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 18px;
    padding: 18px;
    box-shadow: 0 2px 10px rgba(0, 0, 0, 0.08);
    margin-bottom: 10px;
    backdrop-filter: blur(4px);
}

.bloco-leitura {
    background: rgba(255, 255, 255, 0.04);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 18px;
    padding: 14px;
    box-shadow: 0 2px 10px rgba(0, 0, 0, 0.08);
    margin-top: 6px;
    backdrop-filter: blur(4px);
}

.titulo-bloco {
    font-size: 20px;
    font-weight: 700;
    margin-bottom: 10px;
}

.subtitulo-bloco {
    font-size: 16px;
    font-weight: 600;
    margin-bottom: 6px;
}

.texto-bloco {
    font-size: 15px;
    line-height: 1.7;
}

.kpi-mini {
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 16px;
    padding: 14px;
    text-align: center;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
    backdrop-filter: blur(4px);
}

.kpi-numero {
    font-size: 24px;
    font-weight: 800;
}

.kpi-label {
    font-size: 14px;
    margin-top: 4px;
    opacity: 0.85;
}

.separador {
    margin-top: 12px;
    margin-bottom: 12px;
}

.semaforo {
    border-radius: 18px;
    padding: 16px;
    margin-top: 10px;
    margin-bottom: 12px;
    font-weight: 700;
    font-size: 18px;
    text-align: center;
    border: 1px solid rgba(255,255,255,0.08);
    box-shadow: 0 2px 10px rgba(0, 0, 0, 0.08);
}

.semaforo-verde {
    background: rgba(46, 204, 113, 0.14);
}

.semaforo-amarelo {
    background: rgba(241, 196, 15, 0.14);
}

.semaforo-vermelho {
    background: rgba(231, 76, 60, 0.14);
}

.regua-wrap {
    margin-top: 10px;
    margin-bottom: 12px;
}

.regua {
    width: 100%;
    height: 16px;
    border-radius: 999px;
    overflow: hidden;
    display: flex;
    border: 1px solid rgba(255,255,255,0.10);
}

.regua-verde {
    background: rgba(46, 204, 113, 0.75);
    width: 33.33%;
}

.regua-amarelo {
    background: rgba(241, 196, 15, 0.75);
    width: 33.33%;
}

.regua-vermelho {
    background: rgba(231, 76, 60, 0.75);
    width: 33.34%;
}

.ponteiro-area {
    position: relative;
    width: 100%;
    height: 34px;
}

.ponteiro {
    width: 14px;
    height: 14px;
    border-radius: 50%;
    background: white;
    border: 2px solid rgba(0,0,0,0.25);
    position: absolute;
    top: 18px;
}

.ponteiro-valor {
    position: absolute;
    top: -2px;
    transform: translateX(-50%);
    font-size: 13px;
    font-weight: 700;
    white-space: nowrap;
}

.regua-legenda {
    display: flex;
    justify-content: space-between;
    font-size: 13px;
    margin-top: 2px;
    opacity: 0.9;
}
</style>
""", unsafe_allow_html=True)

st.title("🏥 Dashboard Laboratórios")
st.caption("Resumo geral e análise detalhada por laboratório")

# =========================
# FUNÇÕES
# =========================
def padronizar_texto(valor):
    if pd.isna(valor):
        return ""
    valor = str(valor).strip()
    valor = re.sub(r"\s+", " ", valor)
    return valor


def classificar_status(pct_atrasados, pct_recoletas):
    if pct_atrasados <= 5 and pct_recoletas <= 3:
        return "🟢 Ideal", "semaforo semaforo-verde"
    elif pct_atrasados <= 10 and pct_recoletas <= 6:
        return "🟡 Atenção", "semaforo semaforo-amarelo"
    else:
        return "🔴 Crítico", "semaforo semaforo-vermelho"


def valor_regua(pct_atrasados, pct_recoletas):
    return max(pct_atrasados, pct_recoletas)


# =========================
# UPLOAD
# =========================
arquivo = st.file_uploader("Envie o arquivo Excel", type=["xlsx"])

if arquivo:
    try:
        df = pd.read_excel(arquivo)

        # =========================
        # PADRONIZAÇÃO DE COLUNAS
        # =========================
        df.columns = df.columns.str.strip()
        df.columns = (
            df.columns
            .str.replace(" ", "_", regex=False)
            .str.replace("-", "_", regex=False)
            .str.title()
        )

        colunas = [
            "Laboratorio",
            "Periodo",
            "Exames_Enviados",
            "Exames_Atrasados",
            "Exames_Adiantados",
            "Recoletas"
        ]

        for c in colunas:
            if c not in df.columns:
                st.error(f"Coluna faltando: {c}")
                st.write("Colunas encontradas:", df.columns.tolist())
                st.stop()

        # =========================
        # LIMPEZA DOS DADOS
        # =========================
        df["Laboratorio"] = df["Laboratorio"].apply(padronizar_texto)
        df["Periodo"] = df["Periodo"].apply(padronizar_texto)

        df = df[df["Periodo"].str.lower() != "todos"].copy()

        for c in colunas[2:]:
            df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0)

        df = df[(df["Laboratorio"] != "") & (df["Periodo"] != "")].copy()

        if df.empty:
            st.warning("A planilha foi carregada, mas está sem dados válidos.")
            st.stop()

        # =========================
        # RESUMO GERAL
        # =========================
        st.markdown('<div class="bloco">', unsafe_allow_html=True)
        st.markdown('<div class="titulo-bloco">📊 Resumo Geral</div>', unsafe_allow_html=True)

        total_enviados = int(df["Exames_Enviados"].sum())
        total_atrasados = int(df["Exames_Atrasados"].sum())
        total_adiantados = int(df["Exames_Adiantados"].sum())
        total_recoletas = int(df["Recoletas"].sum())

        g1, g2, g3, g4 = st.columns(4)
        g1.markdown(f"""
        <div class="kpi-mini">
            <div class="kpi-numero">{total_enviados}</div>
            <div class="kpi-label">Exames Enviados</div>
        </div>
        """, unsafe_allow_html=True)
        g2.markdown(f"""
        <div class="kpi-mini">
            <div class="kpi-numero">{total_atrasados}</div>
            <div class="kpi-label">Exames Atrasados</div>
        </div>
        """, unsafe_allow_html=True)
        g3.markdown(f"""
        <div class="kpi-mini">
            <div class="kpi-numero">{total_adiantados}</div>
            <div class="kpi-label">Exames Adiantados</div>
        </div>
        """, unsafe_allow_html=True)
        g4.markdown(f"""
        <div class="kpi-mini">
            <div class="kpi-numero">{total_recoletas}</div>
            <div class="kpi-label">Recoletas</div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)

        # =========================
        # VISÃO POR LABORATÓRIO
        # =========================
        st.markdown('<div class="bloco">', unsafe_allow_html=True)
        st.markdown('<div class="titulo-bloco">🏢 Visão por Laboratório</div>', unsafe_allow_html=True)

        resumo = (
            df.groupby("Laboratorio", as_index=False)[
                ["Exames_Enviados", "Exames_Atrasados", "Exames_Adiantados", "Recoletas"]
            ]
            .sum()
        )

        cols = st.columns(len(resumo))

        for i, row in resumo.reset_index(drop=True).iterrows():
            enviados = int(row["Exames_Enviados"])
            atrasados = int(row["Exames_Atrasados"])
            adiantados = int(row["Exames_Adiantados"])
            recoletas = int(row["Recoletas"])

            pct_atrasados = (atrasados / enviados * 100) if enviados > 0 else 0
            pct_adiantados = (adiantados / enviados * 100) if enviados > 0 else 0
            pct_recoletas = (recoletas / enviados * 100) if enviados > 0 else 0

            with cols[i]:
                st.markdown(f"""
                <div class="bloco-claro">
                    <div class="titulo-bloco">🏥 {row['Laboratorio']}</div>
                    <div class="texto-bloco"><b>Enviados:</b> {enviados}</div>
                    <div class="texto-bloco"><b>Atrasados:</b> {atrasados}</div>
                    <div class="texto-bloco"><b>Adiantados:</b> {adiantados}</div>
                    <div class="texto-bloco"><b>Recoletas:</b> {recoletas}</div>
                    <div class="separador"></div>
                    <div class="texto-bloco"><b>% Atrasados:</b> {pct_atrasados:.1f}%</div>
                    <div class="texto-bloco"><b>% Adiantados:</b> {pct_adiantados:.1f}%</div>
                    <div class="texto-bloco"><b>% Recoletas:</b> {pct_recoletas:.1f}%</div>
                </div>
                """, unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)

        # =========================
        # DETALHAMENTO
        # =========================
        st.markdown('<div class="bloco">', unsafe_allow_html=True)
        st.markdown('<div class="titulo-bloco">🔎 Análise Detalhada</div>', unsafe_allow_html=True)

        laboratorios = ["Selecione"] + sorted(df["Laboratorio"].unique().tolist())
        laboratorio_sel = st.selectbox("Selecione o laboratório para detalhar", laboratorios)

        if laboratorio_sel != "Selecione":
            dados_lab_total = df[df["Laboratorio"] == laboratorio_sel].copy()

            periodos = ["Completo"] + sorted(dados_lab_total["Periodo"].unique().tolist())
            periodo_sel = st.selectbox("Selecione o período", periodos)

            if periodo_sel != "Completo":
                dados_lab = dados_lab_total[dados_lab_total["Periodo"] == periodo_sel].copy()
            else:
                dados_lab = dados_lab_total.copy()

            if dados_lab.empty:
                st.warning("Sem dados para esse laboratório/período.")
                st.stop()

            enviados = int(dados_lab["Exames_Enviados"].sum())
            atrasados = int(dados_lab["Exames_Atrasados"].sum())
            adiantados = int(dados_lab["Exames_Adiantados"].sum())
            recoletas = int(dados_lab["Recoletas"].sum())

            pct_atrasados = (atrasados / enviados * 100) if enviados > 0 else 0
            pct_adiantados = (adiantados / enviados * 100) if enviados > 0 else 0
            pct_recoletas = (recoletas / enviados * 100) if enviados > 0 else 0

            status_lab, classe_status = classificar_status(pct_atrasados, pct_recoletas)
            indice_risco = valor_regua(pct_atrasados, pct_recoletas)
            indice_risco = max(0, min(indice_risco, 15))
            posicao = (indice_risco / 15) * 100

            st.markdown(f"""
            <div class="bloco-claro">
                <div class="titulo-bloco">📌 Painel — {laboratorio_sel}</div>
                <div class="texto-bloco"><b>Período:</b> {periodo_sel}</div>
                <div class="texto-bloco"><b>Total enviado:</b> {enviados}</div>
                <div class="texto-bloco"><b>Ocorrências críticas:</b> {atrasados + recoletas}</div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown(f"""
            <div class="{classe_status}">
                Situação do laboratório: {status_lab}
            </div>
            """, unsafe_allow_html=True)

            st.markdown(f"""
            <div class="bloco-claro regua-wrap">
                <div class="titulo-bloco">Desempenho</div>
                <div class="regua"></div>
                <div class="regua">
                    <div class="regua-verde"></div>
                    <div class="regua-amarelo"></div>
                    <div class="regua-vermelho"></div>
                </div>
                <div class="ponteiro-area">
                    <div class="ponteiro-valor" style="left: {posicao}%">{indice_risco:.1f}%</div>
                    <div class="ponteiro" style="left: calc({posicao}% - 7px);"></div>
                </div>
                <div class="regua-legenda">
                    <span>Ideal</span>
                    <span>Atenção</span>
                    <span>Crítico</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown('<div class="subtitulo-bloco">Indicadores Principais</div>', unsafe_allow_html=True)
            k1, k2, k3, k4 = st.columns(4)
            k1.markdown(f"""
            <div class="kpi-mini">
                <div class="kpi-numero">{enviados}</div>
                <div class="kpi-label">Exames Enviados</div>
            </div>
            """, unsafe_allow_html=True)
            k2.markdown(f"""
            <div class="kpi-mini">
                <div class="kpi-numero">{atrasados}</div>
                <div class="kpi-label">Exames Atrasados</div>
            </div>
            """, unsafe_allow_html=True)
            k3.markdown(f"""
            <div class="kpi-mini">
                <div class="kpi-numero">{adiantados}</div>
                <div class="kpi-label">Exames Adiantados</div>
            </div>
            """, unsafe_allow_html=True)
            k4.markdown(f"""
            <div class="kpi-mini">
                <div class="kpi-numero">{recoletas}</div>
                <div class="kpi-label">Recoletas</div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown('<div class="subtitulo-bloco">Distribuição</div>', unsafe_allow_html=True)
            col_graf, col_info = st.columns([1.25, 1])

            with col_graf:
                fig = go.Figure(data=[go.Pie(
                    labels=[
                        "Exames Adiantados",
                        "Exames Atrasados",
                        "Recoletas"
                    ],
                    values=[adiantados, atrasados, recoletas],
                    hole=0.72,
                    marker=dict(
                        colors=["#2ecc71", "#e74c3c", "#9b59b6"]
                    ),
                    textinfo="none",
                    sort=False
                )])

                fig.update_layout(
                    annotations=[dict(
                        text=f"{enviados}",
                        x=0.5, y=0.5,
                        font_size=34,
                        showarrow=False
                    )],
                    title=f"Distribuição - {laboratorio_sel}",
                    height=430,
                    legend=dict(
                        orientation="h",
                        yanchor="bottom",
                        y=-0.18,
                        xanchor="center",
                        x=0.5
                    ),
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)"
                )

                st.plotly_chart(fig, use_container_width=True)

            with col_info:
                st.markdown("""
                <div class="bloco-claro">
                    <div class="titulo-bloco">Percentuais</div>
                </div>
                """, unsafe_allow_html=True)

                p1, p2, p3 = st.columns(3)
                p1.markdown(f"""
                <div class="kpi-mini">
                    <div class="kpi-numero">{pct_atrasados:.1f}%</div>
                    <div class="kpi-label">% Atrasados</div>
                </div>
                """, unsafe_allow_html=True)
                p2.markdown(f"""
                <div class="kpi-mini">
                    <div class="kpi-numero">{pct_adiantados:.1f}%</div>
                    <div class="kpi-label">% Adiantados</div>
                </div>
                """, unsafe_allow_html=True)
                p3.markdown(f"""
                <div class="kpi-mini">
                    <div class="kpi-numero">{pct_recoletas:.1f}%</div>
                    <div class="kpi-label">% Recoletas</div>
                </div>
                """, unsafe_allow_html=True)

                st.markdown(f"""
                <div class="bloco-leitura">
                    <div class="titulo-bloco">Leitura</div>
                    <div class="texto-bloco"><b>Laboratório:</b> {laboratorio_sel}</div>
                    <div class="texto-bloco"><b>Período:</b> {periodo_sel}</div>
                    <div class="texto-bloco"><b>Total enviado:</b> {enviados}</div>
                    <div class="texto-bloco"><b>Ocorrências críticas:</b> {atrasados + recoletas}</div>
                </div>
                """, unsafe_allow_html=True)

            st.markdown('<div class="subtitulo-bloco">Base detalhada do laboratório</div>', unsafe_allow_html=True)
            tabela = dados_lab[[
                "Laboratorio",
                "Periodo",
                "Exames_Enviados",
                "Exames_Atrasados",
                "Exames_Adiantados",
                "Recoletas"
            ]].copy()

            st.dataframe(tabela, use_container_width=True, hide_index=True)

        else:
            st.info("Selecione um laboratório para abrir a análise detalhada.")

        st.markdown('</div>', unsafe_allow_html=True)

    except Exception as e:
        st.error("Ocorreu um erro ao processar a planilha.")
        st.code(str(e))

else:
    st.info("Envie um arquivo Excel para começar.")
