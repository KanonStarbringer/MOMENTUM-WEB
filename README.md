# 🔮 App Método Momentum

Aplicativo web (Streamlit) para **prospecção de cenários futuros** com o **Método Momentum**, proposto por Gomes e Costa (2013) na Universidade Federal Fluminense (UFF). O app conduz o usuário do início ao fim de um estudo prospectivo — da definição da questão de futuro até o relatório final em PDF.

## Funcionalidades

- **8 etapas guiadas** pelo menu lateral:
  1. **Definição do estudo** — questão orientadora, horizonte temporal e escopo;
  2. **Levantamento de fatores** (brainstorming) nas dimensões **PESTAL** — com **template em Excel** para baixar, preencher em equipe e subir de volta;
  3. **Matriz de impactos cruzados** — preenchimento **manual** ou por **simulação de Monte Carlo** (modelo hierárquico: intensidade latente por célula + sorteios binomiais, com 10/100/1000 simulações);
  4. **Incertezas críticas** — plano de **motricidade × dependência** interativo, com classificação automática dos fatores em quadrantes (motrizes, de ligação, resultantes, autônomos);
  5. **Hipóteses** de futuro para cada incerteza crítica;
  6. **Construção de cenários** combinando hipóteses (mais provável, otimista, pessimista, alternativos);
  7. **Narrativas** dos cenários;
  8. **Relatório em PDF** para download, incluindo o gráfico dos quadrantes.
- **Salvar/carregar projeto** em JSON (menu lateral) — o trabalho não fica salvo no navegador;
- Página de **Referências** com gerador de citação (BibTeX e ABNT) e artigos que aplicam o método.

## Como executar localmente

```bash
git clone <url-deste-repositorio>
cd <pasta-do-repositorio>
pip install -r requirements.txt
streamlit run app.py
```

Requer Python 3.10+. Dependências: `streamlit`, `pandas`, `plotly`, `fpdf2`, `openpyxl`, `matplotlib`, `numpy`.

## Deploy no Streamlit Community Cloud

1. Suba este repositório no GitHub;
2. Em [share.streamlit.io](https://share.streamlit.io), conecte a conta ao GitHub e crie um novo app apontando para `app.py`;
3. O `requirements.txt` é detectado automaticamente.

## Estrutura do repositório

| Arquivo | Descrição |
|---|---|
| `app.py` | Aplicativo Streamlit (todas as páginas e a geração do PDF) |
| `requirements.txt` | Dependências |
| `test_app.py` | Checagens automatizadas (PDF, quadrantes, template, simulação) — rode com `python test_app.py` |
| `símbolo UFF.png` | Logotipo exibido na página inicial e no menu lateral (opcional — o app funciona sem ele) |
| `Estudo_Brasil_2226_Momentum*.md` | Estudos de exemplo prontos para inserir no app |

## O Método Momentum

O Momentum integra conceitos dos principais métodos de cenários da literatura (Godet, Schwartz, Schoemaker, Grumbach) e apoia a decisão estratégica pela construção estruturada de visões de futuro plausíveis. O núcleo analítico é a **matriz de impactos cruzados**: dos somatórios de linha (motricidade) e coluna (dependência) emergem as **incertezas críticas**, cujas hipóteses combinadas geram os cenários. O método original estrutura-se em 13 passos; este app os organiza em 8 etapas operacionais.

**Referência original:** GOMES, C. F. S.; COSTA, H. G. Relatórios de Pesquisa em Engenharia de Produção, Universidade Federal Fluminense, Niterói, 2013.

Aplicações publicadas do método estão listadas na página **📚 Referências** do próprio app.

## Como citar o app

**BibTeX**

```bibtex
@misc{pires2026momentum,
  author       = {Pires, Tullio and others},
  title        = {App M\'etodo Momentum: aplicativo web para prospec\c{c}\~ao de cen\'arios futuros},
  year         = {2026},
  howpublished = {Streamlit},
  organization = {Universidade Federal Fluminense},
  note         = {Implementa o M\'etodo Momentum (GOMES; COSTA, 2013)}
}
```

**ABNT (NBR 6023)**

> PIRES, T. et al. **App Método Momentum**: aplicativo web para prospecção de cenários futuros. Niterói: Universidade Federal Fluminense, 2026. Software (Streamlit). Implementa o Método Momentum (GOMES; COSTA, 2013).

Para citar um **estudo gerado com o app**, use a página **📚 Referências** do próprio aplicativo — ela monta a citação em BibTeX e ABNT já preenchida com o título do seu estudo.
