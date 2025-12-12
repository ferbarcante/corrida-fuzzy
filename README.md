# 🏎️ Carro Autônomo com Lógica Fuzzy e Algoritmos Genéticos

Este projeto implementa uma simulação de carros de corrida autônomos que "aprendem" a dirigir em uma pista utilizando **Lógica Fuzzy** para tomada de decisão e **Algoritmos Genéticos** para otimização das regras de direção.

O projeto foi desenvolvido em Python utilizando `Pygame` para a simulação física/visual, `scikit-fuzzy` para o controlador lógico e `PyGAD` para a evolução genética.
## Autores 
- Maria Fernanda Pereira Barçante 
- Larissa da Silva Santana
- Maria Clara Mendes
## 📋 Funcionalidades

* **Sensores Raycasting:** O carro possui 5 sensores que medem a distância das paredes em ângulos de -60°, -30°, 0°, +30° e +60°.
* **Controlador Fuzzy:** Utiliza variáveis linguísticas (Muito Perto, Perto, Médio, Longe, Muito Longe) para interpretar os sensores.
* **Evolução Genética:** O código utiliza Algoritmos Genéticos para evoluir uma população de carros, selecionando as melhores regras de direção a cada geração.
* **Mutação Dinâmica (Recozimento Simulado):** A taxa de mutação diminui conforme as gerações avançam, permitindo exploração inicial e refinamento final.
* **Prevenção de Loops:** Lógica interna para detectar e eliminar carros que ficam girando no próprio eixo ("zerinho").

## 🛠️ Pré-requisitos

Para executar este projeto, você precisará do **Python 3.8+** e das seguintes bibliotecas instaladas:

```bash
pip install pygame pygad scikit-fuzzy numpy
```
 ## 🚀 Como Executar

1. Clone este repositório ou baixe os arquivos.
2. Navegue até a pasta do projeto no terminal.
3. Execute o script principal:

```bash
python pista.py
```
