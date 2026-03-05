import random

# 1. DEFINIÇÃO DO ALVO (O que estamos buscando no espaço de estados)
ALVO = "MTM-DISCRETA"
CARACTERES = "ABCDEFGHIJKLMNOPQRSTUVWXYZ-"
TAMANHO_POPULACAO = 1000
TAXA_MUTACAO = 0.01

def gerar_individuo():
    # Cria uma "sonda" aleatória no espaço de busca
    return ''.join(random.choice(CARACTERES) for _ in range(len(ALVO)))

def calcular_fitness(individuo):
    # A BÚSSOLA: Mede a distância entre a sonda e o alvo
    # No paper, cite como a "redução da entropia" [cite: 59]
    return sum(1 for ind, alvo in zip(individuo, ALVO) if ind == alvo)

def crossover(pai1, pai2):
    # COMBINAÇÃO: Une partes de soluções boas (Blocos de Construção) [cite: 98]
    ponto = random.randint(0, len(ALVO) - 1)
    return pai1[:ponto] + pai2[ponto:]

def mutar(individuo):
    # EXPLORAÇÃO: Salto aleatório para evitar Máximos Locais [cite: 106, 111]
    lista = list(individuo)
    for i in range(len(lista)):
        if random.random() < TAXA_MUTACAO:
            lista[i] = random.choice(CARACTERES)
    return ''.join(lista)

# --- EXECUÇÃO DO MECANISMO DE BUSCA ---
populacao = [gerar_individuo() for _ in range(TAMANHO_POPULACAO)]
geracao = 0

while True:
    # Ordena pela aptidão (Elitismo) [cite: 114, 116]
    populacao = sorted(populacao, key=calcular_fitness, reverse=True)
    melhor = populacao[0]
    
    print(f"Geração {geracao} | Melhor: {melhor} | Fitness: {calcular_fitness(melhor)}")
    
    if melhor == ALVO: # Alvo encontrado!
        break
    
    nova_populacao = populacao[:10] # Elitismo: preserva os melhores [cite: 115]
    
    while len(nova_populacao) < TAMANHO_POPULACAO:
        # Seleção Proporcional (Simplificada) [cite: 73, 87]
        p1, p2 = random.sample(populacao[:50], 2)
        filho = crossover(p1, p2)
        nova_populacao.append(mutar(filho))
    
    populacao = nova_populacao
    geracao += 1