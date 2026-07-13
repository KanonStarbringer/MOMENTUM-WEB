# App Streamlit do Método Momentum de prospecção de cenários futuros.
# Estrutura em 8 etapas, baseada na literatura do método (matriz de impactos
# cruzados, incertezas críticas, hipóteses e construção de cenários).
import io
import json
from datetime import date
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
from fpdf import FPDF

matplotlib.use("Agg")  # renderização sem janela, para gerar o PNG do relatório
import matplotlib.pyplot as plt  # noqa: E402

CATEGORIAS = ["Político", "Econômico", "Sociocultural", "Tecnológico", "Ambiental", "Legal"]

# Paleta categórica validada (CVD-safe, ordem fixa)
CORES_QUADRANTES = {
    "Ligação (crítica)": "#2a78d6",
    "Motriz": "#1baf7a",
    "Resultante": "#eda100",
    "Autônoma": "#008300",
}

LOGO = Path(__file__).with_name("símbolo UFF.png")

PAGINA_INICIO = "🏠 Início"
PAGINA_REFERENCIAS = "📚 Referências"

ETAPAS = [
    "1. Definição do estudo",
    "2. Levantamento de fatores",
    "3. Matriz de impactos cruzados",
    "4. Incertezas críticas",
    "5. Hipóteses",
    "6. Construção de cenários",
    "7. Narrativas dos cenários",
    "8. Síntese e relatório",
]


# ---------------------------------------------------------------- estado ----
def init_state():
    ss = st.session_state
    ss.setdefault("estudo", {"titulo": "", "questao": "", "horizonte": "", "escopo": ""})
    ss.setdefault("fatores", pd.DataFrame(columns=["Fator", "Categoria", "Descrição"]))
    ss.setdefault("matriz", pd.DataFrame())
    ss.setdefault("incertezas", [])
    ss.setdefault("hipoteses", {})   # incerteza -> [hipóteses]
    ss.setdefault("cenarios", [])    # {nome, tipo, escolhas: {incerteza: hipótese}, narrativa}
    ss.setdefault("implicacoes", "")


def exportar_estado() -> str:
    ss = st.session_state
    return json.dumps(
        {
            "estudo": ss.estudo,
            "fatores": ss.fatores.to_dict(orient="records"),
            "matriz": ss.matriz.to_dict(),
            "incertezas": ss.incertezas,
            "hipoteses": ss.hipoteses,
            "cenarios": ss.cenarios,
            "implicacoes": ss.implicacoes,
        },
        ensure_ascii=False,
        indent=2,
    )


def importar_estado(texto: str):
    dados = json.loads(texto)
    ss = st.session_state
    ss.estudo = dados.get("estudo", ss.estudo)
    ss.fatores = pd.DataFrame(dados.get("fatores", []), columns=["Fator", "Categoria", "Descrição"])
    ss.matriz = pd.DataFrame(dados.get("matriz", {}))
    ss.incertezas = dados.get("incertezas", [])
    ss.hipoteses = dados.get("hipoteses", {})
    ss.cenarios = dados.get("cenarios", [])
    ss.implicacoes = dados.get("implicacoes", "")
    for k in ("editor_fatores", "editor_matriz"):  # descarta edições antigas dos editores
        ss.pop(k, None)


# --------------------------------------------------------- template xlsx ----
def template_xlsx() -> bytes:
    buf = io.BytesIO()
    with pd.ExcelWriter(buf) as w:
        pd.DataFrame(columns=["Fator", "Categoria", "Descrição"]).to_excel(
            w, sheet_name="Fatores", index=False
        )
        pd.DataFrame({"Categorias válidas": CATEGORIAS}).to_excel(
            w, sheet_name="Categorias", index=False
        )
    return buf.getvalue()


def importar_fatores_xlsx(arquivo) -> str | None:
    """Carrega o template preenchido; retorna mensagem de erro ou None se ok."""
    df = pd.read_excel(arquivo, sheet_name=0)
    df.columns = [str(c).strip() for c in df.columns]
    if "Fator" not in df.columns:
        return "O arquivo precisa ter a coluna 'Fator' — use o template."
    for c in ("Categoria", "Descrição"):
        if c not in df.columns:
            df[c] = ""
    df = df[["Fator", "Categoria", "Descrição"]].dropna(subset=["Fator"])
    df["Fator"] = df["Fator"].astype(str).str.strip()
    df = df[df["Fator"] != ""]
    df["Categoria"] = df["Categoria"].where(df["Categoria"].isin(CATEGORIAS))
    st.session_state.fatores = df.reset_index(drop=True)
    st.session_state.pop("editor_fatores", None)  # descarta edições antigas do editor
    return None


# ----------------------------------------------------------------- páginas --
def pagina_inicio():
    col_logo, col_texto = st.columns([1, 4])
    if LOGO.exists():
        col_logo.image(str(LOGO), width=130)
    col_texto.title("App Método Momentum")
    col_texto.markdown("**Prospecção de cenários futuros** · Universidade Federal Fluminense")

    st.markdown(
        """
### O que é este app?

Este aplicativo implementa o **Método Momentum** de prospecção de cenários futuros,
proposto por **Gomes e Costa (2013)** na Universidade Federal Fluminense (UFF).
O Momentum integra conceitos dos principais métodos de cenários da literatura
(Godet, Schwartz, Schoemaker, Grumbach) e apoia a **decisão estratégica** por meio
da construção estruturada de visões de futuro plausíveis.

### Para que ele serve?

Para conduzir, do início ao fim, um **estudo prospectivo**: partir de uma questão
sobre o futuro ("como estará X no ano Y?"), mapear os fatores que influenciam essa
questão, identificar — via **matriz de impactos cruzados** — quais deles são as
**incertezas críticas**, combinar hipóteses de futuro e produzir **cenários**
(mais provável, otimista, pessimista e alternativos), com um **relatório final em PDF**.

### Como usar

1. Navegue pelas **8 etapas** no menu lateral, na ordem;
2. Na Etapa 2, você pode baixar um **template em Excel** para levantar os fatores com sua equipe e subi-lo de volta;
3. Ao final, gere o **relatório em PDF** na Etapa 8;
4. Use **Salvar/carregar projeto** (menu lateral) para exportar seu estudo em JSON e continuar depois — o trabalho não fica salvo no navegador.
"""
    )
    st.caption(
        "O método original de Gomes e Costa estrutura-se em 13 passos; "
        "este app os organiza em 8 etapas operacionais."
    )


def pagina_referencias():
    st.header("📚 Referências")

    st.subheader("Como citar o seu estudo")
    autor = st.text_input("Autor(es) — formato: SOBRENOME, Nome", "SOBRENOME, Nome")
    titulo_estudo = st.session_state.estudo["titulo"] or "Estudo prospectivo com o Método Momentum"
    ano = date.today().year

    st.markdown("**BibTeX**")
    st.code(
        f"""@misc{{momentum{ano},
  author       = {{{autor}}},
  title        = {{{titulo_estudo}}},
  year         = {{{ano}}},
  howpublished = {{App M\\'etodo Momentum (Streamlit), Universidade Federal Fluminense}},
  note         = {{Cen\\'arios prospectivos elaborados com o M\\'etodo Momentum (GOMES; COSTA, 2013)}}
}}""",
        language="bibtex",
    )
    st.markdown("**ABNT (NBR 6023)**")
    st.code(
        f"{autor}. {titulo_estudo}. {ano}. Estudo de cenários prospectivos elaborado "
        "com o Método Momentum (GOMES; COSTA, 2013), por meio do App Método Momentum "
        "(Streamlit). Universidade Federal Fluminense, Niterói.",
        language=None,
    )

    st.subheader("Referência original do método")
    st.markdown(
        "- GOMES, C. F. S.; COSTA, H. G. **Proposta do método Momentum de prospecção de "
        "cenários**. Relatórios de Pesquisa em Engenharia de Produção, Universidade Federal "
        "Fluminense, Niterói, 2013. *(confira o título exato do relatório na sua biblioteca)*"
    )

    st.subheader("Artigos que utilizam o Método Momentum")
    st.markdown(
        """
- *Construction of Prospective Scenarios through the MOMENTUM Method: a case study on
  Federal Highways in Brazil*. **Procedia Computer Science**, 2022.
  [sciencedirect.com](https://www.sciencedirect.com/science/article/pii/S1877050922018609)
- *Prospective scenarios applied in course portfolio management: an approach in light of
  the Momentum and ELECTRE-MOr methods*. **Procedia Computer Science**, 2022.
  [sciencedirect.com](https://www.sciencedirect.com/science/article/pii/S1877050922000072)
- *An Approach of the Momentum Method for Prospective Scenarios of Brazilian Tourism
  Post-Covid-19*, 2023.
  [researchgate.net](https://www.researchgate.net/publication/371783137_An_Approach_of_the_Momentum_Method_for_Prospective_Scenarios_of_Brazilian_Tourism_Post-Covid-19)
- *Aplicação do Método Momentum em Cenários Prospectivos: análise em uma companhia
  geradora de energia elétrica para implantação de compliance*, 2022.
  [researchgate.net](https://www.researchgate.net/publication/360966364_Aplicacao_do_Metodo_Momentum_em_Cenarios_Prospectivos_analise_em_uma_companhia_geradora_de_energia_eletrica_para_implantacao_de_compliance)
- *Método Momentum e matriz de impactos cruzados* (apresentação, Casa da Pesquisa
  Operacional, 2020).
  [researchgate.net](https://www.researchgate.net/publication/345986200_Metodo_momentum_e_matriz_de_impactos_cruzados)
"""
    )


# ------------------------------------------------------------------ etapas --
def etapa_definicao():
    st.header("Etapa 1 — Definição do estudo")
    st.markdown(
        "Delimite o objeto do estudo prospectivo: o que se quer entender sobre o futuro, "
        "em qual horizonte de tempo e dentro de qual escopo."
    )
    e = st.session_state.estudo
    e["titulo"] = st.text_input("Título do estudo", e["titulo"])
    e["questao"] = st.text_area("Questão orientadora (ex.: 'Como estará X em 2035?')", e["questao"])
    col1, col2 = st.columns(2)
    e["horizonte"] = col1.text_input("Horizonte temporal (ex.: 2035)", e["horizonte"])
    e["escopo"] = col2.text_input("Escopo / abrangência", e["escopo"])


def etapa_fatores():
    st.header("Etapa 2 — Levantamento de fatores (brainstorming)")
    st.markdown(
        "Liste os fatores de mudança que influenciam o objeto do estudo, "
        "classificando-os nas dimensões **PESTAL** (Político, Econômico, Sociocultural, "
        "Tecnológico, Ambiental e Legal). Você pode preencher a tabela direto abaixo "
        "ou baixar o template em Excel, preencher e subir de volta."
    )

    col1, col2 = st.columns(2)
    col1.download_button(
        "📥 Baixar template (xlsx)",
        data=template_xlsx(),
        file_name="template_fatores.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
    arquivo = col2.file_uploader("📤 Subir template preenchido", type=["xlsx"], key="upload_fatores")
    if arquivo and col2.button("Usar esta tabela"):
        erro = importar_fatores_xlsx(arquivo)
        if erro:
            st.error(erro)
        else:
            st.success(
                f"{len(st.session_state.fatores)} fator(es) importado(s). "
                "A matriz de impactos cruzados da Etapa 3 já foi montada com eles."
            )

    st.session_state.fatores = st.data_editor(
        st.session_state.fatores,
        num_rows="dynamic",
        use_container_width=True,
        column_config={
            "Fator": st.column_config.TextColumn("Fator", required=True),
            "Categoria": st.column_config.SelectboxColumn("Categoria", options=CATEGORIAS),
            "Descrição": st.column_config.TextColumn("Descrição"),
        },
        key="editor_fatores",
    )
    n = st.session_state.fatores["Fator"].dropna().nunique()
    st.caption(f"{n} fator(es) cadastrado(s). Recomenda-se entre 8 e 20 fatores.")


def lista_fatores() -> list[str]:
    f = st.session_state.fatores["Fator"].dropna()
    return [x for x in f.astype(str).str.strip().unique() if x]


def sincronizar_matriz(fatores: list[str]) -> pd.DataFrame:
    """Ajusta a matriz aos fatores atuais preservando valores já preenchidos."""
    antiga = st.session_state.matriz
    nova = pd.DataFrame(0, index=fatores, columns=fatores, dtype=int)
    comuns = [f for f in fatores if f in antiga.index and f in antiga.columns]
    if comuns:
        nova.loc[comuns, comuns] = antiga.loc[comuns, comuns].astype(int)
    return nova


def simular_matriz(fatores: list[str], n: int, rng=None) -> pd.DataFrame:
    """Monte Carlo hierárquico: cada célula tem intensidade latente própria μ ~ U(0,3)
    e os n sorteios são Binomial(3, μ/3). A média converge para o μ da célula — e não
    para o 1,5 global, o que evita a regressão ao centro quando n cresce."""
    rng = rng or np.random.default_rng()
    k = len(fatores)
    mu = rng.uniform(0, 3, size=(k, k))
    amostras = rng.binomial(3, mu / 3, size=(n, k, k))
    media = np.ceil(amostras.mean(axis=0)).astype(int)
    np.fill_diagonal(media, 0)  # antes do DataFrame: no pandas 3.x, .values é somente leitura
    return pd.DataFrame(media, index=fatores, columns=fatores)


def etapa_matriz():
    st.header("Etapa 3 — Matriz de impactos cruzados")
    fatores = lista_fatores()
    if len(fatores) < 2:
        st.warning("Cadastre ao menos 2 fatores na Etapa 2.")
        return
    st.markdown(
        "Avalie o impacto de cada fator (linha) sobre os demais (coluna): "
        "**0** = nenhum, **1** = fraco, **2** = médio, **3** = forte. A diagonal permanece 0."
    )

    modo = st.radio(
        "Preenchimento da matriz", ["Manual", "Simulação de Monte Carlo"], horizontal=True
    )
    if modo == "Simulação de Monte Carlo":
        col1, col2 = st.columns([1, 3])
        n = col1.selectbox("Número de simulações", [10, 100, 1000])
        if col1.button("🎲 Simular"):
            st.session_state.matriz = simular_matriz(fatores, n)
            st.session_state.pop("editor_matriz", None)  # descarta edições antigas do editor
            st.success(f"Matriz preenchida com o teto da média de {n} simulações por célula.")
        col2.caption(
            "Modelo hierárquico: cada célula sorteia uma intensidade latente μ ~ U(0,3) e as "
            "N simulações sorteiam notas Binomial(3, μ/3); a célula recebe ⌈média⌉. Com N "
            "pequeno prevalece o ruído amostral; com N grande a matriz converge para a "
            "estrutura latente ⌈μ⌉ de cada célula — sem regressão ao centro. Ajuste células "
            "no editor abaixo, se quiser."
        )

    matriz = sincronizar_matriz(fatores)
    editada = st.data_editor(
        matriz,
        use_container_width=True,
        column_config={
            f: st.column_config.NumberColumn(f, min_value=0, max_value=3, step=1) for f in fatores
        },
        key="editor_matriz",
    )
    editada = editada.fillna(0).astype(int).clip(0, 3)
    for f in fatores:  # diagonal sempre nula
        editada.loc[f, f] = 0
    st.session_state.matriz = editada


def classificar(mot, dep, m_mot, m_dep) -> str:
    if mot >= m_mot and dep >= m_dep:
        return "Ligação (crítica)"
    if mot >= m_mot:
        return "Motriz"
    if dep >= m_dep:
        return "Resultante"
    return "Autônoma"


def analisar_matriz():
    """Motricidade × dependência dos fatores; None se a matriz não estiver pronta."""
    m = st.session_state.matriz
    fatores = lista_fatores()
    if m.empty or len(fatores) < 2 or not all(f in m.index and f in m.columns for f in fatores):
        return None
    m = m.loc[fatores, fatores]
    analise = pd.DataFrame(
        {"Fator": fatores, "Motricidade": m.sum(axis=1).values, "Dependência": m.sum(axis=0).values}
    )
    m_mot, m_dep = analise["Motricidade"].mean(), analise["Dependência"].mean()
    analise["Quadrante"] = [
        classificar(r.Motricidade, r.Dependência, m_mot, m_dep) for r in analise.itertuples()
    ]
    return analise, m_mot, m_dep


def grafico_quadrantes_png(analise, m_mot, m_dep) -> bytes:
    """Versão estática (matplotlib) do plano de quadrantes, para o relatório em PDF."""
    fig, ax = plt.subplots(figsize=(8, 5.5), dpi=150)
    for quad, cor in CORES_QUADRANTES.items():
        sub = analise[analise["Quadrante"] == quad]
        if not sub.empty:
            ax.scatter(sub["Dependência"], sub["Motricidade"], c=cor, s=60, label=quad, zorder=3)
    for r in analise.itertuples():
        ax.annotate(
            r.Fator, (r.Dependência, r.Motricidade),
            textcoords="offset points", xytext=(0, 8), ha="center", fontsize=8,
        )
    ax.axvline(m_dep, ls=":", c="#898781")
    ax.axhline(m_mot, ls=":", c="#898781")
    ax.set_xlabel("Dependência")
    ax.set_ylabel("Motricidade")
    ax.legend(fontsize=8, loc="best")
    fig.tight_layout()
    buf = io.BytesIO()
    fig.savefig(buf, format="png")
    plt.close(fig)
    return buf.getvalue()


def etapa_incertezas():
    st.header("Etapa 4 — Motricidade × dependência e incertezas críticas")
    resultado = analisar_matriz()
    if resultado is None:
        st.warning("Preencha a matriz de impactos cruzados na Etapa 3.")
        return
    analise, m_mot, m_dep = resultado
    fatores = lista_fatores()

    fig = px.scatter(
        analise,
        x="Dependência",
        y="Motricidade",
        color="Quadrante",
        text="Fator",
        color_discrete_map=CORES_QUADRANTES,
        category_orders={"Quadrante": list(CORES_QUADRANTES)},
    )
    fig.update_traces(textposition="top center", marker=dict(size=12))
    fig.add_vline(x=m_dep, line_dash="dot", line_color="#898781")
    fig.add_hline(y=m_mot, line_dash="dot", line_color="#898781")
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(analise, use_container_width=True, hide_index=True)

    criticas = analise.loc[analise["Quadrante"] == "Ligação (crítica)", "Fator"].tolist()
    st.session_state.incertezas = st.multiselect(
        "Incertezas críticas selecionadas (sugestão: fatores do quadrante de ligação)",
        options=fatores,
        default=st.session_state.incertezas or criticas,
    )


def etapa_hipoteses():
    st.header("Etapa 5 — Hipóteses das incertezas críticas")
    if not st.session_state.incertezas:
        st.warning("Selecione as incertezas críticas na Etapa 4.")
        return
    st.markdown("Para cada incerteza crítica, escreva **uma hipótese de futuro por linha** (2 a 3 hipóteses).")
    for inc in st.session_state.incertezas:
        atual = "\n".join(st.session_state.hipoteses.get(inc, []))
        texto = st.text_area(f"Hipóteses para: **{inc}**", atual, key=f"hip_{inc}")
        st.session_state.hipoteses[inc] = [l.strip() for l in texto.splitlines() if l.strip()]


def etapa_cenarios():
    st.header("Etapa 6 — Construção de cenários")
    incs = st.session_state.incertezas
    hips = st.session_state.hipoteses
    if not incs or not all(hips.get(i) for i in incs):
        st.warning("Defina hipóteses para todas as incertezas críticas na Etapa 5.")
        return
    st.markdown("Monte cada cenário combinando **uma hipótese por incerteza crítica**.")

    with st.form("novo_cenario", clear_on_submit=True):
        nome = st.text_input("Nome do cenário")
        tipo = st.selectbox("Tipo", ["Mais provável", "Otimista", "Pessimista", "Alternativo"])
        escolhas = {inc: st.selectbox(inc, hips[inc], key=f"esc_{inc}") for inc in incs}
        if st.form_submit_button("Adicionar cenário") and nome.strip():
            st.session_state.cenarios.append(
                {"nome": nome.strip(), "tipo": tipo, "escolhas": escolhas, "narrativa": ""}
            )

    for i, c in enumerate(st.session_state.cenarios):
        with st.expander(f"{c['nome']} ({c['tipo']})"):
            st.table(pd.DataFrame(c["escolhas"].items(), columns=["Incerteza crítica", "Hipótese"]))
            if st.button("Remover", key=f"rm_{i}"):
                st.session_state.cenarios.pop(i)
                st.rerun()


def etapa_narrativas():
    st.header("Etapa 7 — Narrativas dos cenários")
    if not st.session_state.cenarios:
        st.warning("Construa ao menos um cenário na Etapa 6.")
        return
    st.markdown("Descreva cada cenário como uma história coerente do futuro, articulando as hipóteses escolhidas.")
    for i, c in enumerate(st.session_state.cenarios):
        c["narrativa"] = st.text_area(
            f"Narrativa — {c['nome']} ({c['tipo']})", c["narrativa"], key=f"nar_{i}", height=150
        )


# ------------------------------------------------------------------- PDF ----
# As fontes nativas do PDF cobrem só Latin-1; pontuação tipográfica vira "?".
# ponytail: mapa de substituição resolve pt-BR; para outros alfabetos, trocar por fonte TTF unicode.
_SUBSTITUICOES = str.maketrans(
    {"—": "-", "–": "-", "“": '"', "”": '"', "‘": "'", "’": "'", "…": "...", "•": "-"}
)


def _latin(s: str) -> str:
    return str(s).translate(_SUBSTITUICOES).encode("latin-1", "replace").decode("latin-1")


def build_pdf(estudo, fatores_df, incertezas, hipoteses, cenarios, implicacoes, grafico_png=None) -> bytes:
    pdf = FPDF()
    pdf.set_auto_page_break(True, margin=15)
    pdf.add_page()

    def mc(t, h):
        pdf.multi_cell(0, h, _latin(t), new_x="LMARGIN", new_y="NEXT")

    def titulo(t, size=14):
        pdf.set_font("helvetica", "B", size)
        mc(t, 8)
        pdf.ln(2)

    def paragrafo(t):
        pdf.set_font("helvetica", "", 11)
        mc(t, 6)
        pdf.ln(2)

    titulo("Relatório de Cenários Prospectivos — Método Momentum", 16)
    paragrafo(f"Gerado em {date.today().strftime('%d/%m/%Y')}")
    titulo("1. Definição do estudo")
    paragrafo(f"Título: {estudo['titulo']}")
    paragrafo(f"Questão orientadora: {estudo['questao']}")
    paragrafo(f"Horizonte temporal: {estudo['horizonte']}  |  Escopo: {estudo['escopo']}")

    titulo("2. Fatores levantados")
    for r in fatores_df.dropna(subset=["Fator"]).itertuples():
        cat = f" [{r.Categoria}]" if pd.notna(r.Categoria) else ""
        desc = f" — {r.Descrição}" if pd.notna(r.Descrição) and str(r.Descrição).strip() else ""
        paragrafo(f"• {r.Fator}{cat}{desc}")

    if grafico_png:
        titulo("3. Plano motricidade × dependência")
        pdf.image(io.BytesIO(grafico_png), w=pdf.epw)
        pdf.ln(4)

    titulo("4. Incertezas críticas e hipóteses")
    for inc in incertezas:
        pdf.set_font("helvetica", "B", 11)
        mc(inc, 6)
        for h in hipoteses.get(inc, []):
            paragrafo(f"   - {h}")

    titulo("5. Cenários")
    for c in cenarios:
        pdf.set_font("helvetica", "B", 12)
        mc(f"{c['nome']} ({c['tipo']})", 7)
        for inc, h in c["escolhas"].items():
            paragrafo(f"   {inc}: {h}")
        if c.get("narrativa"):
            paragrafo(f"Narrativa: {c['narrativa']}")
        pdf.ln(2)

    if implicacoes.strip():
        titulo("6. Implicações estratégicas")
        paragrafo(implicacoes)

    return bytes(pdf.output())


def etapa_relatorio():
    st.header("Etapa 8 — Síntese e relatório em PDF")
    ss = st.session_state
    st.session_state.implicacoes = st.text_area(
        "Implicações estratégicas / recomendações (síntese final)", ss.implicacoes, height=150
    )
    st.subheader("Resumo")
    st.markdown(
        f"- **Estudo:** {ss.estudo['titulo'] or '—'}\n"
        f"- **Fatores:** {len(lista_fatores())}\n"
        f"- **Incertezas críticas:** {len(ss.incertezas)}\n"
        f"- **Cenários:** {len(ss.cenarios)}"
    )
    if not ss.cenarios:
        st.info("Construa cenários nas etapas anteriores para gerar o relatório.")
        return
    resultado = analisar_matriz()
    grafico = grafico_quadrantes_png(*resultado) if resultado else None
    pdf_bytes = build_pdf(
        ss.estudo, ss.fatores, ss.incertezas, ss.hipoteses, ss.cenarios, ss.implicacoes, grafico
    )
    st.download_button(
        "📄 Baixar relatório em PDF",
        data=pdf_bytes,
        file_name="relatorio_cenarios_momentum.pdf",
        mime="application/pdf",
    )


# ------------------------------------------------------------------- main ---
def main():
    st.set_page_config(page_title="Método Momentum", page_icon="🔮", layout="wide")
    init_state()

    if LOGO.exists():
        st.sidebar.image(str(LOGO), width=100)
    st.sidebar.title("🔮 Método Momentum")
    st.sidebar.caption("Prospecção de cenários futuros")
    pagina = st.sidebar.radio("Navegação", [PAGINA_INICIO, *ETAPAS, PAGINA_REFERENCIAS])

    with st.sidebar.expander("💾 Salvar / carregar projeto"):
        st.download_button(
            "Exportar projeto (JSON)",
            data=exportar_estado(),
            file_name="projeto_momentum.json",
            mime="application/json",
        )
        arquivo = st.file_uploader("Importar projeto (JSON)", type="json")
        if arquivo and st.button("Carregar"):
            importar_estado(arquivo.read().decode("utf-8"))
            st.rerun()

    {
        PAGINA_INICIO: pagina_inicio,
        ETAPAS[0]: etapa_definicao,
        ETAPAS[1]: etapa_fatores,
        ETAPAS[2]: etapa_matriz,
        ETAPAS[3]: etapa_incertezas,
        ETAPAS[4]: etapa_hipoteses,
        ETAPAS[5]: etapa_cenarios,
        ETAPAS[6]: etapa_narrativas,
        ETAPAS[7]: etapa_relatorio,
        PAGINA_REFERENCIAS: pagina_referencias,
    }[pagina]()


if st.runtime.exists():  # só executa a UI sob `streamlit run`
    main()
