# FAERS 2024 · Análise de relatos de eventos adversos de medicamentos

Análise de relatos públicos recebidos pela FDA em 2024, com coleta via API, tratamento em Python, consultas SQLite e visualização no Power BI. O projeto usa **contagens de 1,3 milhão de relatos** para a série mensal e **106 mil registros individuais** para as análises detalhadas. O projeto responde a quatro perguntas de negócio sobre gravidade, evolução ao longo do ano, perfil dos pacientes e reações mais frequentes.

![Página de indicadores do relatório Power BI](docs/imagens/indicadores-2024.png)

**Stack:** Python (requests, pandas) · SQL (SQLite) · Power BI · Jupyter · Git

> **FAERS** (FDA Adverse Event Reporting System) é o sistema da agência regulatória dos EUA que reúne relatos espontâneos de eventos adversos de medicamentos. Os dados vêm da API pública [openFDA](https://open.fda.gov/apis/drug/event/).

## Principais achados

1. **Volume de relatos não é gravidade.** Dupilumabe, tirzepatida e evolocumabe estão entre as substâncias suspeitas mais citadas (6.430, 3.531 e 2.401 relatos na amostra), mas ficaram fora do Top 15 por número de relatos graves.
2. **Os picos mensais parecem vir de relatos não graves.** Os quatro meses de maior volume estão entre os cinco com menor proporção de graves, e os relatos graves oscilaram menos que os não graves ao longo do ano.
3. **Entre adultos, os relatos de homens são mais graves** (18 a 64 anos: 64,1% contra 54,4%), enquanto as mulheres fazem 61,9% dos relatos nessa faixa. Os dados não separam gravidade real de comportamento de notificação.
4. **Muitas das reações mais frequentes não são dano clínico.** Uso fora da indicação aparece entre as três principais reações de 7 das 10 substâncias mais relatadas, falta de eficácia em 5, e o evolocumabe lidera em problemas com o dispositivo de aplicação.

<details>
<summary><b>English summary</b></summary>

**What:** end-to-end analysis of 1.32M adverse-event reports received by the FDA in 2024 (openFDA / FAERS): REST API ingestion and cleaning in Python, a 3-table SQLite model, SQL analysis (JOINs, CTEs, window functions) and a 7-page Power BI report.

**Key findings:** (1) report volume and seriousness are different things: some of the most-reported drugs (dupilumab, tirzepatide, evolocumab) are well below the sample's serious share; (2) monthly serious reports are more stable than non-serious ones (coefficient of variation 5.4% vs 12.6%); (3) among adults, men's reports are more often serious (64.1% vs 54.4% at ages 18-64) while women file about 62% of reports; (4) many top reaction terms describe off-label use, lack of efficacy or device-use problems rather than clinical harm.

**Caveats:** patient-level analyses use a non-random 8% sample (serious share 55.5% vs 53.2% in the full data), and spontaneous reports cannot estimate incidence or causality.
</details>

## Escopo dos dados

| Recorte | Registros | Uso |
| --- | --- | --- |
| Contagens da API para janeiro a dezembro de 2024 | 1.319.106 relatos, dos quais 701.934 graves (53,21%) | Indicadores anuais e evolução mensal |
| Amostra de registros individuais | 105.992 relatos, cerca de 8% do volume anual | Classes, substâncias, idade, sexo e pares |

A amostra foi coletada com limite de até 2.000 registros por semana, sem sorteio. O período é definido pela **data de recebimento pela FDA** (`receivedate`). A gravidade vem do campo `serious` e se refere ao relato inteiro.

**Validação da amostra.** Na amostra, 55,5% dos relatos são graves; na base completa, 53,21%. A diferença (cerca de 2,3 pontos percentuais) mostra que a amostra não é representativa em todos os aspectos. Por isso, totais e a evolução mensal vêm das contagens da base completa, e a amostra é usada para composição e comparações relativas entre grupos, nunca para estimar totais.

## Resultados

### 1. Quais classes e substâncias concentram mais relatos graves?

![Página de substâncias do relatório](docs/imagens/substancias.png)

![Gráfico de barras de relatos graves por classe farmacológica](docs/imagens/classes-farmacologicas.png)

- **Observei.** Na visão por substância, dupilumabe, tirzepatida e evolocumabe lideraram em volume e ficaram fora do Top 15 por número de graves. Na mesma ordem, tiveram 847 de 6.430 relatos graves (13,2%), 163 de 3.531 (4,6%) e 214 de 2.401 (8,9%). Na amostra como um todo, 55,5% dos relatos foram graves. Entre as 15 substâncias com mais relatos graves (mínimo de 200 relatos), 14 têm de 78% a 99% de relatos graves, como carboplatina (99,0%) e ciclofosfamida (97,8%). A lenalidomida é a exceção (56,7%). Entre as classes informadas, lideraram corticosteroides (3.470 relatos graves), bloqueadores de TNF (2.663) e anticorpos citolíticos dirigidos a CD20 (2.372).
- **Sugere.** Volume de relatos e gravidade medem coisas diferentes. Um acompanhamento de segurança deveria mostrar os dois lado a lado, e não só um ranking de volume. Uma explicação possível para o baixo percentual de graves das substâncias mais citadas são relatos de problemas de uso do produto (ver pergunta 4), mas isso não foi testado.
- **Ressalva.** Dos 105.516 relatos com medicamento suspeito na amostra, 45.274 (42,9%) incluíam pelo menos um suspeito sem classe informada, e um relato pode contar em mais de uma classe. Por isso, a análise por substância é a principal e a por classe é complementar. Sem o número de pessoas expostas a cada medicamento, a proporção de graves entre os relatos não estima risco.

### 2. Como o volume de relatos evoluiu em 2024?

![Colunas mensais de relatos graves e não graves e linha do percentual de graves](docs/imagens/evolucao-mensal.png)

- **Observei.** O volume mensal foi de 99.229 (junho) a 126.764 relatos (outubro), uma diferença de cerca de 28%. Outubro teve o maior volume e a menor proporção de graves (49,8%). Os quatro meses de maior volume (fevereiro, maio, julho e outubro) estão entre os cinco com menor proporção de graves. Em relação à média de cada série, os relatos graves variaram menos que os não graves (coeficiente de variação, calculado com desvio-padrão populacional, de 5,4% contra 12,6%).
- **Sugere.** Os picos de volume parecem vir mais de relatos não graves. Acompanhar graves e não graves separadamente dá uma leitura mais estável do fluxo de notificações do que o total.
- **Ressalva.** Esta pergunta usa as contagens da base completa, sem viés de amostra. Os meses indicam quando a FDA recebeu os relatos, o que pode refletir envio em lote. Um único ano permite descrever oscilações e picos, mas não demonstrar sazonalidade.

### 3. Como os relatos variam por faixa etária e sexo?

![Percentual de relatos graves por faixa etária e sexo](docs/imagens/idade-sexo.png)

- **Observei.** Na faixa de 18 a 64 anos, mulheres responderam por 61,9% dos relatos com sexo e faixa etária informados. A proporção de graves foi de 64,1% entre homens e 54,4% entre mulheres. Entre pessoas de 65 anos ou mais, foi de 68,1% e 60,0%. Aos 12 a 17 anos a relação se inverte (meninas 54,8%, meninos 39,4%, com cerca de 1.050 e 1.150 relatos), sem explicação nos dados disponíveis.
- **Sugere.** A maior proporção de graves entre homens adultos pode refletir gravidade real ou o fato de as mulheres notificarem mais casos leves. Os dados não separam as duas explicações, e esta segunda é uma hipótese não testada.
- **Ressalva.** Apenas 65.375 relatos (61,7% da amostra) tinham faixa etária e sexo informados. Os grupos com informação ausente podem se sobrepor. A seleção da amostra e a ausência de dados podem afetar tanto os percentuais quanto as comparações entre grupos. Grupos pequenos, como 0 a 1 ano (306 e 401 relatos), não foram interpretados.

### 4. Quais pares de substância e reação aparecem com mais frequência?

![Tabela de Top 15 pares de substâncias suspeitas e reações](docs/imagens/top-15-pares.png)

Cinco primeiros pares:

| Substância suspeita | Termo registrado | Relatos |
| --- | --- | --- |
| Evolocumabe | Device difficult to use | 1.151 |
| Evolocumabe | Drug dose omission by device | 1.125 |
| Dupilumabe | Pruritus | 1.033 |
| Tirzepatida | Incorrect dose administered | 884 |
| Dupilumabe | Product use in unapproved indication | 570 |

- **Observei.** Três dos quatro primeiros pares incluem dificuldades de administração ou uso do dispositivo. Entre as três reações mais frequentes de cada uma das dez substâncias mais relatadas, termos de uso fora da indicação aprovada apareceram em sete substâncias e `Drug ineffective` em cinco.
- **Sugere.** Antes de ser lido como sinal de segurança, um ranking de reações precisa separar sintomas clínicos, problemas de uso e relatos de falta de eficácia. Essa classificação é um próximo passo natural.
- **Ressalva.** Cada par conta IDs distintos em que a substância suspeita e o termo aparecem juntos, e um relato pode entrar em vários pares. A coocorrência não atribui a reação ao medicamento, e um termo como `Off label use` não representa necessariamente dano.

## Como tratei os dados

| Problema encontrado | Decisão |
| --- | --- |
| JSON aninhado, com várias drogas e reações por relato | Separado em três tabelas (`reports`, `drugs`, `reactions`) ligadas por `report_id` |
| Idade em unidades diferentes (década, ano, mês, semana, dia, hora) | Convertida para anos. Valores fora de 0 a 120 foram tratados como ausentes. Sem idade, usa-se o grupo etário da FDA. Sem nenhum dos dois, "Desconhecida" |
| Sexo ausente ou com código 0 | Agrupado como "Desconhecido" e mantido na base |
| Gravidade ausente (8 relatos) | Removidos |
| Medicamentos com papéis diferentes (suspeito, concomitante, interação) | Os rankings por substância, classe e par usam medicamentos registrados como suspeitos |
| Mesmo medicamento repetido no mesmo relato | Linhas idênticas consolidadas. As contagens usam `COUNT(DISTINCT report_id)` |
| Classe farmacológica ausente em boa parte dos suspeitos | Mantida como "Sem classe informada" para medir a cobertura e excluída do ranking de classes informadas |
| Nomes com variações de caixa e espaços | Normalizados. A substância usa o princípio ativo e, na falta dele, o nome genérico e depois o comercial |

Cada decisão partiu de uma medição de nulos, duplicidades e valores estranhos feita antes da limpeza, e os resultados foram conferidos depois (por exemplo, o total de relatos no SQL e no Python e a proporção de graves da amostra contra a base).

## Relatório Power BI

[Versão em PDF do relatório](dashboard/FAERS-2024.pdf) · Sete capturas estáticas dos painéis.

O [relatório Power BI](dashboard/FAERS%202024.pbix) tem sete páginas. Além dos visuais acima, veja as capturas de [indicadores de 2024](docs/imagens/indicadores-2024.png), [substâncias](docs/imagens/substancias.png) e [tabela geral com filtro por medicamento](docs/imagens/medicamento-reacao.png). A tabela geral pode ser filtrada por substância, e o Top 15 geral fica em página própria.

O percentual anual de graves divide as somas dos dois campos. As colunas `pct_grave` dos CSVs usam a escala de 0 a 100. A medida abaixo devolve uma razão que deve ser formatada como porcentagem:

```
% Relatos Graves = DIVIDE(SUM(mensal[graves]), SUM(mensal[relatos]))
```

## Como reproduzir

Testado no Windows com Python 3.14. Execute os comandos na raiz do repositório.

### 1. Preparar os dados

Peça uma chave gratuita em [open.fda.gov/apis/authentication](https://open.fda.gov/apis/authentication/) e crie um arquivo `.env` na raiz com a linha `FDA_API_KEY=sua_chave`. O arquivo `.env` não é versionado. O banco SQLite e os arquivos brutos são gerados localmente.

```
python -m venv .venv
.\.venv\Scripts\Activate.ps1        # macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python src/collect.py
python src/collect_counts.py
python src/clean.py
python src/transform.py
python src/load_db.py
python src/export_dashboard.py
```

| Script | Função |
| --- | --- |
| `collect.py` | Coleta registros individuais em janelas semanais (até 2.000 por semana). É retomável: semanas já baixadas são puladas |
| `collect_counts.py` | Coleta as contagens diárias da base completa |
| `clean.py` | Separa o JSON em relatos, medicamentos e reações |
| `transform.py` | Padroniza e limpa os campos |
| `load_db.py` | Carrega o banco em `data/faers.db`, cria índices e confere a integridade |
| `export_dashboard.py` | Gera os CSVs agregados para o relatório |

As consultas exploratórias ficam em `sql/` e `notebooks/01_eda.ipynb`. Uma nova coleta pode trazer valores diferentes, porque a API é atualizada e a amostra não é sorteada. As dependências do notebook (`ipykernel`, `matplotlib`, `seaborn`) e do export para Excel (`openpyxl`) estão em `requirements.txt`.

### 2. Gerar a fonte do Power BI

```
python src/export_powerbi.py
```

O script cria `dashboard/data/FAERS2024-Fonte.xlsx` com seis abas. `mensal`, `idade_sexo`, `substancias` e `reacoes_top3` vêm dos CSVs. `classes` e `pares` vêm do SQLite e contam IDs distintos por agrupamento. O Top 15 geral é calculado no Power BI a partir da aba `pares`.

### 3. Abrir ou atualizar o relatório

Abra `dashboard/FAERS 2024.pbix` no Power BI Desktop (Windows). O arquivo já contém os dados importados. Para atualizar com um Excel local, acesse **Transformar dados → Configurações da fonte de dados → Alterar fonte**, aponte para o Excel gerado e atualize os dados. Para criar um relatório a partir da fonte, importe as seis abas por **Obter dados → Pasta de trabalho do Excel**.

## Estrutura do repositório

```
├── dashboard/        Relatório Power BI (.pbix) e dados-fonte agregados
├── data/processed/   Dados processados de pequeno porte
├── docs/imagens/     Capturas do relatório usadas neste README
├── notebooks/        01_eda.ipynb: exploração e gráficos
├── sql/              Consultas das perguntas de negócio
├── src/diagnosticos/  Scripts auxiliares para investigar os dados
├── src/              Scripts do pipeline (coleta → limpeza → banco → exportação)
├── requirements.txt
└── README.md
```

## Limites de interpretação

O FAERS reúne relatos espontâneos e está sujeito a subnotificação, diferenças nas práticas de notificação, dados incompletos e atualizações de relatos. Esta análise é descritiva e não permite estimar incidência, comparar o risco entre tratamentos ou estabelecer causalidade. Consulte as [orientações de uso dos dados da openFDA](https://open.fda.gov/apis/drug/event/#responsible-use-of-the-data).

Limitações específicas deste projeto:

- A amostra individual não é aleatória e tem viés conhecido (ver "Validação da amostra").
- Não foi feita deduplicação entre relatos diferentes do mesmo caso (a FDA sinaliza esses casos nos campos `duplicate` e `reportduplicate`).
- Há muitos dados demográficos ausentes: 18% dos relatos da amostra sem sexo e 36% sem faixa etária.
- Sem dados de exposição (quantas pessoas usam cada medicamento), nenhuma proporção aqui é uma taxa de risco.

Este é um projeto de portfólio com dados públicos, sem vínculo com a FDA ou com qualquer empresa. Os resultados não devem orientar decisões clínicas ou regulatórias.

## Próximos passos

- **Melhorar a amostragem:** usar seleção aleatória, quando possível, e comparar a cobertura por mês, gravidade, origem e perfil demográfico. Cotas por gravidade alinhariam essa proporção sem corrigir outras fontes de viés.
- **Classificar as reações** em clínicas, problemas de uso e falta de eficácia, para medir quanto do ranking é dano clínico.
- **Medidas de desproporcionalidade** usadas em farmacovigilância (PRR e ROR), que comparam a proporção de um termo entre conjuntos de notificações e ajudam a priorizar sinais para investigação. Sem dados de exposição, essas medidas não estimam risco.
- **Investigar as perguntas em aberto:** a inversão por sexo aos 12 a 17 anos e a diferença entre semaglutida (98,1% de graves) e tirzepatida, que são da mesma classe.
- **Mais anos de dados**, para avaliar sazonalidade.
- **Automatizar o pipeline** em um único comando e adicionar testes de qualidade dos dados.

## Autoria

**Valdier Lacaze da Cruz Junior** · [LinkedIn](https://www.linkedin.com/in/valdier-lacaze-4161b1270/) · valdierlacaze@gmail.com