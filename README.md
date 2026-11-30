# FAERS 2024 · Análise de relatos de eventos adversos

Projeto de análise de dados para explorar **quais medicamentos aparecem em relatos classificados como graves, como as notificações variam ao longo do ano e quais pares de substância e reação são mais frequentes**. O projeto usa dados públicos da [API openFDA de eventos adversos](https://open.fda.gov/apis/drug/event/), Python para preparar os dados, SQLite para consultá-los e Power BI para apresentar os resultados.

## Escopo dos dados

| Recorte | Registros | Uso |
| --- | ---: | --- |
| Contagens da API para janeiro a dezembro de 2024 | 1.319.106 relatos, dos quais 701.934 graves (53,21%) | Indicadores anuais e evolução mensal |
| Amostra de registros individuais | 105.992 relatos, cerca de 8% do volume anual | Classes, substâncias, idade, sexo e pares |

A amostra foi coletada com limite de até 2.000 registros por semana, sem sorteio. O período é definido pela **data de recebimento pela FDA** (`receivedate`). A gravidade vem do campo `serious` e se refere ao relato inteiro.

## Resultados

### 1. Quais classes concentram mais relatos graves?

![Gráfico de barras de relatos graves por classe farmacológica](docs/imagens/classes-farmacologicas.png)

- **Observei.** Entre as classes informadas, lideraram corticosteroides (3.470 relatos graves), bloqueadores de TNF (2.663) e anticorpos citolíticos dirigidos a CD20 (2.372). Na visão por substância, dupilumabe, tirzepatida e evolocumabe lideraram em volume e ficaram fora do Top 15 por número de graves.
- **Sugere.** A leitura muda conforme o indicador. Vale comparar o volume de notificações com o número e a proporção de relatos graves.
- **Ressalva.** Dos 105.516 relatos com medicamento suspeito na amostra, 45.274 (42,9%) incluíam pelo menos um suspeito sem classe informada. Um relato pode contar em mais de uma classe. Sem o número de pessoas expostas a cada medicamento, a proporção de graves entre os relatos não estima risco.

### 2. Como o volume de relatos evoluiu em 2024?

![Colunas mensais de relatos graves e não graves e linha do percentual de graves](docs/imagens/evolucao-mensal.png)

- **Observei.** Outubro concentrou o maior volume (126.764 relatos) e teve a menor proporção de graves (49,8%). Em relação à média de cada série, o volume mensal de graves variou menos do que o de não graves (coeficientes de variação de 5,4% e 12,6%).
- **Sugere.** Acompanhar as duas séries ajuda a entender os picos no volume total e a variação na composição das notificações.
- **Ressalva.** Os meses indicam quando a FDA recebeu os relatos. Um único ano permite descrever oscilações e picos, mas não demonstrar sazonalidade.

### 3. Como os relatos variam por faixa etária e sexo?

![Percentual de relatos graves por faixa etária e sexo](docs/imagens/idade-sexo.png)

- **Observei.** Na faixa de 18 a 64 anos, mulheres responderam por 61,9% dos relatos com sexo e faixa etária informados. A proporção de graves nessa faixa foi de 64,1% entre homens e de 54,4% entre mulheres.
- **Sugere.** O perfil das notificações difere entre os grupos. Diferenças de exposição, de gravidade ou de comportamento de notificação são explicações possíveis.
- **Ressalva.** Apenas 65.375 relatos (61,7% da amostra) tinham faixa etária e sexo informados. Os grupos com informação ausente podem se sobrepor.

### 4. Quais pares de substância e reação aparecem com mais frequência?

![Tabela de Top 15 pares de substâncias suspeitas e reações](docs/imagens/top-15-pares.png)

| Substância suspeita | Termo registrado | Relatos |
| --- | --- | ---: |
| Evolocumabe | Device difficult to use | 1.151 |
| Evolocumabe | Drug dose omission by device | 1.125 |
| Dupilumabe | Pruritus | 1.033 |
| Tirzepatida | Incorrect dose administered | 884 |
| Dupilumabe | Product use in unapproved indication | 570 |

- **Observei.** Três dos quatro primeiros pares incluem dificuldades de administração ou uso do dispositivo. Entre as três reações mais frequentes de cada uma das dez substâncias mais relatadas, termos de uso fora da indicação aprovada apareceram em sete substâncias e `Drug ineffective` em cinco.
- **Sugere.** A interpretação melhora quando distinguimos sintomas, problemas de uso e relatos de falta de eficácia. O relatório permite filtrar a tabela geral por substância e mantém o Top 15 geral em uma página própria.
- **Ressalva.** Cada par conta IDs distintos em que a substância suspeita e o termo aparecem juntos. Um relato pode entrar em vários pares. A coocorrência não atribui a reação ao medicamento, e um termo como `Off label use` não representa necessariamente dano.

## Relatório Power BI

O [relatório Power BI](dashboard/FAERS%202024.pbix) tem sete páginas. Além dos visuais acima, veja as capturas de [indicadores de 2024](docs/imagens/indicadores-2024.png), [substâncias](docs/imagens/substancias.png) e [tabela geral com filtro por medicamento](docs/imagens/medicamento-reacao.png).

O percentual anual de graves divide as somas dos dois campos. As colunas `pct_grave` dos CSVs usam a escala de 0 a 100. A medida abaixo devolve uma razão que deve ser formatada como porcentagem:

```dax
% Relatos Graves = DIVIDE(SUM(mensal[graves]), SUM(mensal[relatos]))
```

## Como reproduzir

### 1. Preparar os dados

Execute os comandos na raiz do repositório. Crie um arquivo `.env` com `FDA_API_KEY` para rodar a coleta. O banco SQLite e os arquivos brutos são gerados localmente.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python src/collect.py
python src/collect_counts.py
python src/clean.py
python src/transform.py
python src/load_db.py
python src/export_dashboard.py
```

O fluxo é **openFDA → Python → SQLite → CSV e Excel → Power BI**. A API fornece as contagens por dia e os registros detalhados. Os scripts separam relatos, medicamentos e reações, padronizam os campos e carregam o banco em `data/faers.db`. As consultas exploratórias ficam em `sql/` e `notebooks/01_eda.ipynb`. Uma nova coleta pode trazer valores diferentes porque a API é atualizada.

Para executar o notebook, instale também `jupyter`, `matplotlib` e `seaborn` no ambiente.

### 2. Gerar a fonte do Power BI

```powershell
python -m pip install openpyxl
python src/export_powerbi.py
```

O script cria `dashboard/data/FAERS2024-Fonte.xlsx` com seis abas. `mensal`, `idade_sexo`, `substancias` e `reacoes_top3` vêm dos CSVs. `classes` e `pares` vêm do SQLite e contam IDs distintos por agrupamento. O Top 15 geral é calculado no Power BI a partir da aba `pares`.

### 3. Abrir ou atualizar o relatório

Abra `dashboard/FAERS 2024.pbix` no Power BI Desktop. O arquivo já contém os dados importados. Para atualizar com um Excel local, acesse **Transformar dados → Configurações da fonte de dados → Alterar fonte**, aponte para o Excel gerado e atualize os dados. Caso esteja criando um relatório a partir da fonte, importe as seis abas por **Obter dados → Pasta de trabalho do Excel**.

## Limites de interpretação

O FAERS reúne relatos espontâneos e está sujeito a subnotificação, diferenças nas práticas de notificação, dados incompletos e atualizações de relatos. Esta análise é descritiva e não permite estimar incidência, comparar o risco entre tratamentos ou estabelecer causalidade. Consulte as [orientações de uso dos dados da openFDA](https://open.fda.gov/apis/drug/event/#responsible-use-of-the-data).
