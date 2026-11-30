# Roteiro de Apresentação — Dashboard Interativo NY Airbnb 2024

**Duração estimada**: 4 minutos  
**Link ao vivo (GitHub Pages)**: https://devgabrielsborges.github.io/new-york-airbnb/  
**Protótipo no Figma**: https://www.figma.com/design/r1eMQ8sSypQJX76NtSYHjp  
**Arquitetura no Excalidraw**: https://excalidraw.com/#json=iYhR-K45qBW7EEa2GnYcc,JwilyAmm8rBXumtw8BiVKg

---

## Cena 1 — Abertura e Contexto (0:00 – 0:35)

**[Na tela]**: Página inicial do dashboard aberta no navegador (visão *dual-pane*: filtros no topo, KPIs e gráficos à esquerda, mapa à direita).

**Fala**:
> "Olá! Neste vídeo vou apresentar o dashboard interativo que construímos para analisar o mercado de hospedagens de Nova York usando o dataset **New York Open Data 2024**, com mais de 20 mil imóveis listados.
>
> O objetivo do projeto foi unir rigor estatístico, **excelência gráfica segundo os princípios de Edward Tufte** e uma experiência interativa fluida inspirada no *Design System* do Airbnb — prototipada primeiro no **Figma**, desenvolvida em **Python com Plotly Dash** e publicada de forma estática no **GitHub Pages**."

---

## Cena 2 — Organização, Design System e Limpeza de Dados (0:35 – 1:15)

**[Na tela]**: Mostrar os KPIs no topo (`Imóveis listados`, `Preço mediano: $125`, `Estadia longa (30+d)`, `Nota média`) e passar o mouse pelos cinco filtros no cabeçalho.

**Fala**:
> "Na barra superior temos cinco filtros globais: **Distrito**, **Tipo de imóvel**, **Faixa de preço por noite** (até $999, percentil 99, em escala linear), **Estadia mínima** e **Faixa de nota** de 0 a 5 estrelas.
>
> Na etapa de preparação dos dados, removemos registros inválidos com preço menor ou igual a zero e coordenadas fora dos limites de Nova York. Como os preços são fortemente assimétricos à direita, trabalhamos na faixa de até $999 e destacamos a **mediana ($125)** e o **intervalo interquartil ($80 a $199)** em vez da média, que é distorcida por extremos de luxo."

---

## Cena 3 — Princípios de Edward Tufte e os 6 Gráficos Analíticos (1:15 – 2:45)

**[Na tela]**: Rolar o painel esquerdo mostrando cada uma das 6 figuras enquanto comenta:

**Fala**:
> "Todos os seis gráficos seguem os princípios de **Tufte**: maximização da razão *data-to-ink*, fundo transparente, ausência de grades ou bordas decorativas, preservação da linha de base zero em comparações de magnitude, rótulos diretos e paletas acessíveis para daltônicos como a escala **Cividis**.
>
> 1. **Figura 1 (Distribuição dos preços por noite)**: combina um boxplot superior com um histograma linear de base zero e anotação direta da mediana e do intervalo interquartil.
> 2. **Figura 2 (Preço típico por distrito)**: usa um *Cleveland Dot Plot* ordenado — a melhor codificação perceptual segundo Cleveland e McGill. O ponto vermelho marca a mediana e a barra cinza mostra a faixa central de 25% a 75%, destacando Manhattan no topo.
> 3. **Figura 3 (Imóvel inteiro vs. Quarto privativo)**: um gráfico *Dumbbell* que revela a diferença de preço entre tipos de acomodação dentro de cada um dos cinco distritos.
> 4. **Figura 4 (Estadias curtas vs. longas — 30+ noites)**: barras horizontais 100% empilhadas com base zero que evidenciam o impacto da **Lei Local 18** de Nova York — mais de metade da oferta exige mínimo de 30 noites para operar sem registro de curto prazo.
> 5. **Figura 5 (Disponibilidade anual)**: compara quantos dias por ano os imóveis ficam disponíveis entre estadias curtas e longas, com mediana anotada diretamente e um tooltip unificado limpo no *hover*.
> 6. **Figura 6 (Os 12 bairros com mais anúncios)**: um gráfico *Lollipop* ordenado trazendo a leitura micro-espacial, com quantidade de imóveis e diária mediana em escala **Cividis**."

---

## Cena 4 — Mapa Interativo e Cross-Filtering em Tempo Real (2:45 – 3:40)

**[Na tela]**: Interagir com o mapa à direita: dar zoom em Manhattan/Brooklyn, passar o mouse em pontos grandes e pequenos, e aplicar filtro por distrito (`Brooklyn`), tipo (`Imóvel inteiro`) e faixa de nota (`4.5` a `5.0`).

**Fala**:
> "À direita, o mapa usa o estilo minimalista **Carto Positron** em tons neutros para que os dados tenham contraste imediato.
>
> Os pontos codificam duas dimensões independentes: a **cor** representa o preço da diária na escala Cividis, e o **tamanho** é proporcional ao volume de avaliações do imóvel. Ao passar o mouse, vemos título, distrito e bairro, tipo, nota, diária, mínimo de noites, avaliações e disponibilidade anual.
>
> Quando ajustamos qualquer filtro — como selecionar **Brooklyn**, **Imóvel inteiro** e **nota entre 4.5 e 5.0** — o mapa, os KPIs e todos os seis gráficos se atualizam instantaneamente no navegador, em menos de 100 milissegundos."

---

## Cena 5 — Arquitetura, Reprodutibilidade e Encerramento (3:40 – 4:15)

**[Na tela]**: Mostrar brevemente o diagrama de arquitetura no Excalidraw ou o repositório no GitHub.

**Fala**:
> "Por baixo do capô, o projeto segue arquitetura limpa em Python (`src/new_york_airbnb/`), com testes automatizados via `pytest`, tipagem estrita com `mypy` e validação contínua com `ruff`, `black`, `isort` e `vulture`. Para rodar no **GitHub Pages** sem servidor backend, exportamos um bundle estático com filtros executando em JavaScript *client-side* sobre um JSON colunar compacto, com deploy automático via **GitHub Actions**.
>
> O código-fonte e o dashboard ao vivo estão disponíveis no GitHub. Obrigado por assistir!"
