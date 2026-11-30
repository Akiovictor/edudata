
"""
EduData 2.0 - Auditoria numerica das analises estatisticas.

Valida:
- ANOVA de Welch;
- Games-Howell e intervalos de confianca;
- Friedman e W de Kendall;
- Correcao de Holm.

Executar:
    python -m src.validar_estatistica

A auditoria utiliza o banco DuckDB em modo somente leitura.
"""

import itertools

import duckdb
import numpy as np

from scipy.stats import (
    f_oneway,
    tukey_hsd,
    rankdata,
    chi2
)

from .gerar_dados import ROOT
from .estatistica import welch


RTOL = 1e-9
ATOL = 1e-12
ALPHA = 0.05


def comparar(obtido, esperado):
    """Compara resultados dentro das tolerancias definidas."""

    return np.allclose(
        obtido,
        esperado,
        rtol=RTOL,
        atol=ATOL
    )


def selecionar_linha(tabela, filtros):
    """Localiza um resultado e verifica sua unicidade."""

    mascara = np.ones(len(tabela), dtype=bool)

    for coluna, valor in filtros.items():
        mascara &= tabela[coluna].eq(valor).to_numpy()

    resultado = tabela.loc[mascara]

    if len(resultado) != 1:
        raise ValueError(
            f"Esperado um registro para {filtros}; "
            f"encontrados: {len(resultado)}"
        )

    return resultado.iloc[0]


def validar_welch(df, tabela):
    """Valida Welch utilizando a implementacao nativa do SciPy."""

    resultados = []

    for chave, dados in df.groupby(
        ["ano", "trimestre", "serie", "disciplina"]
    ):
        grupos = [
            v.nota.dropna().to_numpy()
            for _, v in dados.groupby("oferta")
            if v.nota.notna().sum() >= 2
        ]

        if len(grupos) < 2:
            continue

        ref = f_oneway(
            *grupos,
            equal_var=False
        )

        F, p, df2 = welch(grupos)

        ano, tri, serie, disc = chave

        linha = selecionar_linha(
            tabela,
            {
                "ano": ano,
                "trimestre": tri,
                "serie": serie,
                "disciplina": disc
            }
        )

        esperado = np.array([
            ref.statistic,
            ref.pvalue
        ])

        obtido = np.array([
            linha.F,
            linha.p
        ])

        erros = np.abs(obtido - esperado)

        aprovado = (
            comparar(obtido, esperado)
            and comparar([F, p], esperado)
            and comparar(linha.df2, df2)
            and linha.grupos == len(grupos)
        )

        resultados.append([
            *erros,
            aprovado
        ])

    return np.array(resultados)


def validar_games_howell(df, tabela):
    """Valida comparacoes e intervalos de confianca."""

    resultados = []

    for chave, dados in df.groupby(
        ["ano", "trimestre", "serie", "disciplina"]
    ):
        grupos = {
            g: v.nota.dropna().to_numpy()
            for g, v in dados.groupby("oferta")
            if v.nota.notna().sum() >= 2
        }

        if len(grupos) < 2:
            continue

        nomes = list(grupos.keys())

        ref = tukey_hsd(
            *grupos.values(),
            equal_var=False
        )

        ic = ref.confidence_interval(
            confidence_level=0.95
        )

        ano, tri, serie, disc = chave

        for i, j in itertools.combinations(
            range(len(nomes)), 2
        ):
            linha = selecionar_linha(
                tabela,
                {
                    "ano": ano,
                    "trimestre": tri,
                    "serie": serie,
                    "disciplina": disc,
                    "grupo_a": nomes[i],
                    "grupo_b": nomes[j]
                }
            )

            obtido = np.array([
                linha.diferenca,
                linha.p_games_howell,
                linha.ic_inf,
                linha.ic_sup
            ])

            esperado = np.array([
                ref.statistic[i, j],
                ref.pvalue[i, j],
                ic.low[i, j],
                ic.high[i, j]
            ])

            erros = np.abs(obtido - esperado)

            aprovado = (
                comparar(obtido, esperado)
                and linha.n_a == len(grupos[nomes[i]])
                and linha.n_b == len(grupos[nomes[j]])
                and linha.significativo_exploratorio
                    == (ref.pvalue[i, j] < ALPHA)
            )

            resultados.append([
                *erros,
                aprovado
            ])

    return np.array(resultados)


def validar_friedman(df, tabela):
    """Valida Friedman por uma implementacao alternativa."""

    resultados = []

    for chave, dados in df.groupby(
        ["ano", "serie", "disciplina", "oferta"]
    ):
        pareados = dados.pivot(
            index="id_aluno",
            columns="trimestre",
            values="nota"
        ).reindex(
            columns=[1, 2, 3]
        ).dropna()

        if len(pareados) < 3:
            continue

        valores = pareados.to_numpy()

        n, k = valores.shape

        postos = rankdata(
            valores,
            axis=1,
            method="average"
        )

        soma_postos = postos.sum(axis=0)

        Q = (
            12 * np.sum(soma_postos ** 2)
            / (n * k * (k + 1))
            - 3 * n * (k + 1)
        )

        empates = 0

        for observacao in valores:
            _, contagens = np.unique(
                observacao,
                return_counts=True
            )

            empates += np.sum(
                contagens ** 3 - contagens
            )

        correcao = (
            1 - empates / (n * k * (k ** 2 - 1))
        )

        if correcao <= 0:
            Q = np.nan
        else:
            Q = Q / correcao

        p = chi2.sf(Q, k - 1)

        W = Q / (n * (k - 1))

        ano, serie, disc, oferta = chave

        linha = selecionar_linha(
            tabela,
            {
                "ano": ano,
                "serie": serie,
                "disciplina": disc,
                "oferta": oferta
            }
        )

        obtido = np.array([
            linha.chi2,
            linha.p,
            linha.kendall_w
        ])

        esperado = np.array([
            Q,
            p,
            W
        ])

        erros = np.abs(obtido - esperado)

        aprovado = (
            comparar(obtido, esperado)
            and linha.n_pares == n
            and 0 <= W <= 1
        )

        resultados.append([
            *erros,
            aprovado
        ])

    return np.array(resultados)


def validar_holm(tabela):
    """Valida o ajuste de Holm por implementacao alternativa."""

    ordenados = tabela.dropna(
        subset=["p"]
    ).sort_values("p")

    valores = ordenados.p.to_numpy()

    m = len(valores)

    referencia = np.array([
        min(
            1.0,
            max(
                (m - j) * valores[j]
                for j in range(i + 1)
            )
        )
        for i in range(m)
    ])

    obtido = ordenados.p_holm.to_numpy()

    erros = np.abs(
        obtido - referencia
    )

    aprovados = (
        np.isclose(
            obtido,
            referencia,
            rtol=RTOL,
            atol=ATOL
        )
        &
        (
            ordenados.significativo.to_numpy()
            == (referencia < ALPHA)
        )
        &
        (obtido >= valores)
        &
        (obtido <= 1)
    )

    return np.column_stack([
        erros,
        aprovados
    ])


def apresentar(nome, resultados, parametros):
    """Apresenta os resultados de uma etapa da auditoria."""

    total = len(resultados)

    if total == 0:
        raise ValueError(
            f"Nenhum resultado encontrado: {nome}"
        )

    aprovados = int(
        resultados[:, -1].sum()
    )

    reprovados = total - aprovados

    print("\n" + "=" * 60)
    print(nome)
    print("=" * 60)

    print("Verificacoes:", total)
    print("Aprovadas:", aprovados)
    print("Reprovadas:", reprovados)

    for i, parametro in enumerate(parametros):
        erro = np.max(resultados[:, i])

        print(
            f"Maior erro - {parametro}: "
            f"{erro:.16e}"
        )

    return total, aprovados


def main():
    banco = ROOT / "data" / "edudata.duckdb"

    if not banco.exists():
        raise FileNotFoundError(
            "Banco nao encontrado. Execute primeiro "
            "o pipeline, dbt build e src.estatistica."
        )

    with duckdb.connect(
        str(banco),
        read_only=True
    ) as con:

        df = con.execute(
            "SELECT * FROM main.stg_notas"
        ).df()

        gold_welch = con.execute(
            "SELECT * FROM main.gold_welch"
        ).df()

        gold_gh = con.execute(
            "SELECT * FROM main.gold_games_howell"
        ).df()

        gold_fr = con.execute(
            "SELECT * FROM main.gold_friedman"
        ).df()

    print("=" * 60)
    print("EDUDATA 2.0")
    print("AUDITORIA NUMERICA DAS ANALISES ESTATISTICAS")
    print("=" * 60)

    print(f"Tolerancia relativa: {RTOL}")
    print(f"Tolerancia absoluta: {ATOL}")
    print(f"Nivel de significancia: {ALPHA}")

    etapas = []

    r_welch = validar_welch(
        df,
        gold_welch
    )

    etapas.append(
        apresentar(
            "ANOVA DE WELCH",
            r_welch,
            ["Estatistica F", "P-valor"]
        )
    )

    r_gh = validar_games_howell(
        df,
        gold_gh
    )

    etapas.append(
        apresentar(
            "GAMES-HOWELL",
            r_gh,
            [
                "Diferenca entre medias",
                "P-valor",
                "IC inferior",
                "IC superior"
            ]
        )
    )

    r_fr = validar_friedman(
        df,
        gold_fr
    )

    etapas.append(
        apresentar(
            "FRIEDMAN E W DE KENDALL",
            r_fr,
            [
                "Qui-quadrado",
                "P-valor",
                "W de Kendall"
            ]
        )
    )

    r_hw = validar_holm(
        gold_welch
    )

    etapas.append(
        apresentar(
            "HOLM - WELCH",
            r_hw,
            ["P-valor ajustado"]
        )
    )

    r_hf = validar_holm(
        gold_fr
    )

    etapas.append(
        apresentar(
            "HOLM - FRIEDMAN",
            r_hf,
            ["P-valor ajustado"]
        )
    )

    total = sum(
        etapa[0]
        for etapa in etapas
    )

    aprovados = sum(
        etapa[1]
        for etapa in etapas
    )

    reprovados = total - aprovados

    cobertura_ok = (
        len(r_welch) == len(gold_welch) == 63
        and len(r_gh) == len(gold_gh) == 462
        and len(r_fr) == len(gold_fr) == 91
        and len(r_hw) == 63
        and len(r_hf) == 91
    )

    print("\n" + "=" * 60)
    print("RESULTADO CONSOLIDADO")
    print("=" * 60)

    print("Total de verificacoes:", total)
    print("Total aprovado:", aprovados)
    print("Total reprovado:", reprovados)

    print(
        "Taxa de aprovacao:",
        f"{100 * aprovados / total:.2f}%"
    )

    print(
        "Cobertura esperada:",
        "APROVADA" if cobertura_ok else "REPROVADA"
    )

    if reprovados == 0 and cobertura_ok:
        print("\nAUDITORIA APROVADA")
    else:
        print("\nAUDITORIA REPROVADA")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
