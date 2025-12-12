# 🏎️ Carro Autônomo com Lógica Fuzzy e Algoritmos Genéticos

Este projeto implementa uma simulação de carros de corrida autônomos que "aprendem" a dirigir em uma pista utilizando Lógica Fuzzy para tomada de decisão e Algoritmos Genéticos para otimização das regras de direção.

O projeto foi desenvolvido em Python utilizando Pygame para a simulação física/visual, scikit-fuzzy para o controlador lógico e PyGAD para a evolução genética.
📋 Funcionalidades

    Sensores Raycasting: O carro possui 5 sensores que medem a distância das paredes em ângulos de -60°, -30°, 0°, +30° e +60°.

    Controlador Fuzzy: Utiliza variáveis linguísticas (Muito Perto, Perto, Médio, Longe, Muito Longe) para interpretar os sensores.

    Evolução Genética: O código utiliza Algoritmos Genéticos para evoluir uma população de carros, selecionando as melhores regras de direção a cada geração.

    Mutação Dinâmica (Recozimento Simulado): A taxa de mutação diminui conforme as gerações avançam, permitindo exploração inicial e refinamento final.

    Prevenção de Loops: Lógica interna para detectar e eliminar carros que ficam girando no próprio eixo ("zerinho").

🛠️ Pré-requisitos

Para executar este projeto, você precisará do Python 3.8+ e das seguintes bibliotecas instaladas:
Bash

pip install pygame pygad scikit-fuzzy numpy

    Nota: Se estiver usando Linux/Ubuntu, certifique-se de estar no ambiente virtual correto ou use pip3.

🚀 Como Executar

    Clone este repositório ou baixe os arquivos.

    Navegue até a pasta do projeto no terminal.

    Execute o script principal:

Bash

python pista.py

A simulação abrirá uma janela do Pygame mostrando a evolução dos carros em tempo real.
🧠 Como Funciona (Teoria)
1. O Sistema Fuzzy

O carro não usa "ifs" tradicionais (ex: se parede < 10, vire direita). Ele usa lógica difusa:

    Entrada: 5 sensores, cada um classificado em 5 níveis de pertinência (Muito Perto a Muito Longe).

    Processamento: O grau de pertinência ativa regras que determinam o ângulo de rotação.

    Saída: Um valor suave de direção entre -45° (esquerda) e +45° (direita).

2. O Genoma

Cada carro possui um "DNA" (lista de números inteiros). Este DNA define qual ação tomar para cada combinação possível de estados dos sensores.

    O Algoritmo Genético não controla o carro diretamente; ele escolhe as regras que o controlador Fuzzy vai usar.

3. Fitness (Aptidão)

A inteligência dos carros é medida por uma função de recompensa (Fitness):

    + Pontos: Por distância percorrida na direção correta (radianos em volta do centro).

    Bônus: Recompensa enorme se completar 2 voltas (incentivo à velocidade).

    Punição: Eliminação imediata se bater ou andar na contramão.

⚙️ Configurações

Você pode ajustar os parâmetros da simulação editando a classe Config no início do arquivo pista.py:

    FPS: Defina como 0 para treinamento rápido ou 60 para assistir em velocidade normal.

    TAMANHO_POPULACAO: Quantidade de carros por geração.

    MUTACAO_INICIAL: Taxa inicial de variação genética (padrão 25%).

📂 Estrutura do Projeto

    pista.py: Código fonte principal contendo todas as classes (Carro, ControladorFuzzy, Simulacao).

    README.md: Documentação do projeto.

👥 Autores

    Fernanda

    [Nome do Colega 2]

    [Nome do Colega 3]