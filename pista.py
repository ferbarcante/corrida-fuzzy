import pygame
import math
import numpy as np
import skfuzzy as fuzz
import pygad
import datetime

# ==========================================
# 1. CONFIGURAÇÕES E CONSTANTES
# ==========================================
class Config:
    # Dimensões e Visual
    LARGURA_TELA = 1000
    ALTURA_TELA = 700
    FPS = 0  # 0 = Máxima velocidade para treinamento
    ESCALA_CARRO = 1.2
    
    # Parâmetros da Simulação
    ALCANCE_SENSOR = 120
    FRAMES_MAXIMOS = 1800  # Tempo de vida de uma geração
    LARGURA_PISTA = 110
    
    # Algoritmo Genético
    TAMANHO_POPULACAO = 25  # Ajustado conforme seu relato
    PAIS_PARA_CRUZAMENTO = 6
    ELITISMO = 2
    GERACOES = 1000
    
    # Mutação Dinâmica (Recozimento)
    MUTACAO_INICIAL = 25.0
    MUTACAO_MINIMA = 1.0
    FATOR_RESFRIAMENTO = 0.99
    
    # Definição Fuzzy
    UNIVERSO = np.arange(0, 101, 1)
    OPCOES_DIRECAO = [-45, -25, 0, 25, 45] # Muito Esq, Esq, Centro, Dir, Muito Dir

# Cores (RGB)
COR_FUNDO = (20, 20, 20)
COR_PISTA = (200, 200, 200)
COR_CARRO = (0, 150, 255)
COR_SENSOR_ATIVO = (0, 255, 0)
COR_SENSOR_PERTO = (255, 50, 50)

# Pista (Pontos de Controle)
PONTOS_PISTA = [
    (150, 150), (500, 80), (850, 150),
    (920, 350), (850, 550), (500, 620),
    (150, 550), (200, 350)
]

# ==========================================
# 2. LÓGICA FUZZY
# ==========================================
class ControladorFuzzy:
    def __init__(self):
        # Antecedentes (Entrada dos Sensores: 0 a 100 cm)
        # MP: Muito Perto, P: Perto, M: Médio, L: Longe, ML: Muito Longe
        self.mp = fuzz.trimf(Config.UNIVERSO, [0, 0, 25])
        self.p  = fuzz.trimf(Config.UNIVERSO, [0, 25, 50])
        self.m  = fuzz.trimf(Config.UNIVERSO, [25, 50, 75])
        self.l  = fuzz.trimf(Config.UNIVERSO, [50, 75, 100])
        self.ml = fuzz.trimf(Config.UNIVERSO, [75, 100, 100])

    def calcular_pertinencia(self, distancia):
        """Retorna o grau de pertinência para cada conjunto Fuzzy."""
        val = np.clip(distancia, 0, 100)
        return [
            fuzz.interp_membership(Config.UNIVERSO, self.mp, val),
            fuzz.interp_membership(Config.UNIVERSO, self.p, val),
            fuzz.interp_membership(Config.UNIVERSO, self.m, val),
            fuzz.interp_membership(Config.UNIVERSO, self.l, val),
            fuzz.interp_membership(Config.UNIVERSO, self.ml, val)
        ]

# Instância global para evitar recálculo
sistema_fuzzy = ControladorFuzzy()

# ==========================================
# 3. ENTIDADE: CARRO
# ==========================================
class CarroInteligente:
    def __init__(self, genoma):
        self.genoma = genoma
        self.posicao = pygame.math.Vector2(PONTOS_PISTA[0])
        self.angulo = -10 # Ângulo inicial
        self.velocidade = 7
        
        # Estados
        self.vivo = True
        self.finalizou = False
        self.colidiu = False
        
        # Métricas de Fitness
        self.tempo_vida = 0
        self.distancia_percorrida = 0
        self.total_radianos = 0.0
        self.ultimo_angulo_centro = self._calcular_angulo_centro()
        
        # Sensores
        self.leituras_sensores = [] # Valores 0-100
        self.pontos_colisao_sensor = [] # Para desenho
        
        # Controle Anti-Looping (Anti-Zerinho)
        self.acumulador_giro = 0
        self.distancia_ultimo_giro = 0

        # Sprite simples
        tamanho = 20 * Config.ESCALA_CARRO
        self.image = pygame.Surface((tamanho, tamanho), pygame.SRCALPHA)
        pygame.draw.polygon(self.image, COR_CARRO, 
                          [(tamanho, tamanho/2), (0, 0), (0, tamanho)])
        self.rect = self.image.get_rect(center=(self.posicao.x, self.posicao.y))

    def _calcular_angulo_centro(self):
        centro = pygame.math.Vector2(Config.LARGURA_TELA // 2, Config.ALTURA_TELA // 2)
        dx = self.posicao.x - centro.x
        dy = self.posicao.y - centro.y
        return math.atan2(dy, dx)

    def ler_sensores(self, mascara_pista):
        self.leituras_sensores = []
        self.pontos_colisao_sensor = []
        # 5 Sensores: -60, -30, 0, +30, +60 graus
        angulos_sensores = [-60, -30, 0, 30, 60]
        
        for ang_relativo in angulos_sensores:
            comprimento = 0
            rad = math.radians(360 - (self.angulo + ang_relativo))
            x, y = self.posicao
            
            # Raycasting
            while comprimento < Config.ALCANCE_SENSOR:
                comprimento += 4 # Passo do raio
                nx = int(x + math.cos(rad) * comprimento)
                ny = int(y + math.sin(rad) * comprimento)
                
                # Verifica limites da tela ou colisão com preto (fora da pista)
                if not (0 <= nx < Config.LARGURA_TELA and 0 <= ny < Config.ALTURA_TELA):
                    break
                try:
                    if mascara_pista.get_at((nx, ny)) == COR_FUNDO:
                        break
                except IndexError:
                    break
            
            ponto_final = (nx, ny)
            distancia_normalizada = min(100, (comprimento / Config.ALCANCE_SENSOR) * 100)
            
            self.leituras_sensores.append(distancia_normalizada)
            self.pontos_colisao_sensor.append(ponto_final)

    def tomar_decisao(self):
        """
        Aplica as regras Fuzzy baseadas no Genoma.
        O Genoma mapeia qual regra deve ser ativada.
        """
        forca_rotacao = 0
        total_ativacao = 0
        
        # Matriz de pertinência [sensor][nivel_fuzzy]
        matriz_pertinencia = [sistema_fuzzy.calcular_pertinencia(val) for val in self.leituras_sensores]
        
        gene_idx = 0
        # Para cada sensor (5) e cada nível fuzzy (5) = 25 genes
        for s_idx in range(5):
            for nivel_idx in range(5):
                ativacao = matriz_pertinencia[s_idx][nivel_idx]
                
                # Regra mínima de ativação (Cutoff)
                if ativacao > 0.1:
                    # O gene diz qual ângulo tomar (-45 a +45) dado este estado
                    indice_acao = int(self.genoma[gene_idx]) % len(Config.OPCOES_DIRECAO)
                    angulo_acao = Config.OPCOES_DIRECAO[indice_acao]
                    
                    forca_rotacao += angulo_acao * ativacao
                    total_ativacao += ativacao
                
                gene_idx += 1
                if gene_idx >= len(self.genoma): gene_idx = 0 # Segurança
        
        # Defuzzificação (Média Ponderada)
        if total_ativacao > 0:
            return forca_rotacao / total_ativacao
        return 0

    def verificar_progresso(self):
        rad_atual = self._calcular_angulo_centro()
        diff = rad_atual - self.ultimo_angulo_centro
        
        # Correção da descontinuidade -PI/+PI
        if diff < -math.pi: diff += 2 * math.pi
        elif diff > math.pi: diff -= 2 * math.pi
        
        self.total_radianos += diff
        self.ultimo_angulo_centro = rad_atual
        
        # Punição se andar na contramão
        if self.total_radianos < -0.2:
            self.vivo = False
            self.colidiu = True
            self.total_radianos = -10 # Punição severa
        
        # Objetivo: 2 Voltas completas (aprox 12.5 radianos)
        if self.total_radianos >= 12.6:
            self.finalizou = True
            self.vivo = False

    def update(self, mascara_pista):
        if not self.vivo: return
        self.tempo_vida += 1
        
        self.ler_sensores(mascara_pista)
        
        # Colisão Imediata
        if any(d < 4 for d in self.leituras_sensores):
            self.vivo = False
            self.colidiu = True
            return

        steering = self.tomar_decisao()
        self.angulo += steering
        
        # Verificação Anti-Spinning (Evitar carros rodando no próprio eixo)
        self.acumulador_giro += steering
        if abs(self.acumulador_giro) >= 360:
            delta_dist = self.distancia_percorrida - self.distancia_ultimo_giro
            if delta_dist < 300: # Se girou 360 mas não andou muito -> Matar
                self.vivo = False
                self.colidiu = True
                self.total_radianos -= 2
            self.acumulador_giro = 0
            self.distancia_ultimo_giro = self.distancia_percorrida

        self.verificar_progresso()
        if self.finalizou: return

        # Movimento Físico
        rad_mov = math.radians(360 - self.angulo)
        self.posicao.x += math.cos(rad_mov) * self.velocidade
        self.posicao.y += math.sin(rad_mov) * self.velocidade
        self.distancia_percorrida += self.velocidade
        
        self.rect.center = (int(self.posicao.x), int(self.posicao.y))

    def draw(self, surface):
        # Rotacionar imagem
        img_rot = pygame.transform.rotate(self.image, -self.angulo)
        rect_rot = img_rot.get_rect(center=self.posicao)
        
        if self.vivo:
            surface.blit(img_rot, rect_rot.topleft)
            # Desenhar Sensores
            for pt in self.pontos_colisao_sensor:
                pygame.draw.line(surface, COR_SENSOR_ATIVO, self.posicao, pt, 1)

# ==========================================
# 4. AMBIENTE E SIMULAÇÃO
# ==========================================
def criar_pista():
    s = pygame.Surface((Config.LARGURA_TELA, Config.ALTURA_TELA))
    s.fill(COR_FUNDO)
    # Desenha traçado
    pygame.draw.lines(s, COR_PISTA, True, PONTOS_PISTA, Config.LARGURA_PISTA)
    # Suaviza curvas
    for p in PONTOS_PISTA:
        pygame.draw.circle(s, COR_PISTA, p, Config.LARGURA_PISTA // 2)
    return s

def fitness_func(ga_instance, solution, solution_idx):
    # Função dummy exigida pelo PyGAD, o cálculo real é feito na simulação
    return 0 

class GerenciadorSimulacao:
    def __init__(self):
        pygame.init()
        self.tela = pygame.display.set_mode((Config.LARGURA_TELA, Config.ALTURA_TELA))
        pygame.display.set_caption("IA Fuzzy - Algoritmo Genético")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("Verdana", 14)
        
        self.pista_surface = criar_pista()
        # Criar máscara para detecção de colisão pixel-perfect
        self.pista_mask = pygame.mask.from_surface(self.pista_surface)
        
        self.melhor_fitness_global = 0

    def executar_geracao(self, ga_instance):
        populacao = ga_instance.population
        carros = [CarroInteligente(genoma) for genoma in populacao]
        
        rodando = True
        frame = 0
        
        while rodando:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    exit()
            
            # Lógica
            carros_ativos = 0
            vencedores = 0
            
            # Necessário passar a superfície para verificar cor na função ler_sensores
            # Otimização: Passar a superfície da pista apenas
            for carro in carros:
                carro.update(self.pista_surface)
                if carro.vivo: carros_ativos += 1
                if carro.finalizou: vencedores += 1
            
            # Renderização
            self.tela.blit(self.pista_surface, (0, 0))
            for carro in carros:
                if carro.vivo or carro.finalizou:
                    carro.draw(self.tela)
            
            # HUD
            info = [
                f"Geração: {ga_instance.generations_completed}",
                f"Vivos: {carros_ativos} / {Config.TAMANHO_POPULACAO}",
                f"Vencedores: {vencedores}",
                f"Taxa Mutação: {ga_instance.mutation_percent_genes:.2f}%",
                f"FPS: {int(self.clock.get_fps())}"
            ]
            
            for i, texto in enumerate(info):
                lbl = self.font.render(texto, True, (255, 255, 255))
                self.tela.blit(lbl, (10, 10 + i * 20))
            
            pygame.display.flip()
            self.clock.tick(Config.FPS)
            
            frame += 1
            
            # Critério de Parada da Geração
            if carros_ativos == 0 or frame >= Config.FRAMES_MAXIMOS:
                rodando = False

        # Cálculo de Fitness ao final da rodada
        scores = []
        for c in carros:
            if c.finalizou:
                # Bônus por terminar rápido
                fit = 5000 + (Config.FRAMES_MAXIMOS - c.tempo_vida)
            else:
                # Recompensa por distância angular
                fit = c.total_radianos * 100
                if fit < 0: fit = 0
            scores.append(fit)
            
        return scores, vencedores

# ==========================================
# 5. LOOP PRINCIPAL (MAIN)
# ==========================================
def main():
    sim = GerenciadorSimulacao()
    
    # Callback chamado a cada geração pelo PyGAD
    def on_generation(ga_instance):
        scores, n_vencedores = sim.executar_geracao(ga_instance)
        ga_instance.pop_fitness = np.array(scores)
        
        best_gen_fit = np.max(scores)
        if best_gen_fit > sim.melhor_fitness_global:
            sim.melhor_fitness_global = best_gen_fit
            
        print(f"Gen {ga_instance.generations_completed} | Melhor Fit: {best_gen_fit:.1f} | Vencedores: {n_vencedores}")

        # === Lógica de Recozimento Simulado (Mutação Dinâmica) ===
        # Reduz a mutação conforme as gerações avançam para refinar a solução
        nova_mutacao = Config.MUTACAO_INICIAL * (Config.FATOR_RESFRIAMENTO ** ga_instance.generations_completed)
        
        # Se muitos carros estão vencendo, reduz drasticamente a mutação para apenas ajustes finos
        if n_vencedores > (Config.TAMANHO_POPULACAO * 0.3):
            nova_mutacao = max(0.5, nova_mutacao / 2)
            
        nova_mutacao = max(Config.MUTACAO_MINIMA, nova_mutacao)
        ga_instance.mutation_percent_genes = nova_mutacao
    
    # Configuração do GA
    ga_model = pygad.GA(
        num_generations=Config.GERACOES,
        num_parents_mating=Config.PAIS_PARA_CRUZAMENTO,
        fitness_func=fitness_func, # Dummy
        sol_per_pop=Config.TAMANHO_POPULACAO,
        num_genes=25, # 5 Sensores * 5 Níveis Fuzzy
        init_range_low=0,
        init_range_high=5, # Indices das 5 direções possiveis
        gene_type=int,
        keep_parents=Config.ELITISMO,
        on_generation=on_generation,
        mutation_percent_genes=Config.MUTACAO_INICIAL
    )
    
    print("Iniciando treinamento evolutivo...")
    ga_model.run()

if __name__ == "__main__":
    main()