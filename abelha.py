import random

ALVO = "MTM-DISCRETA"
CARACTERES = "ABCDEFGHIJKLMNOPQRSTUVWXYZ-"
TAMANHO_COLONIA = 40 # Aumentamos um pouco a força de trabalho (mais abelhas para explorar o espaço de busca pq tava demorando demais com o anterior)
LIMIT = 10           # Abandono mais rápido para evitar estagnação

class Abelha:
    def __init__(self, solucao=None):
        self.solucao = solucao if solucao else ''.join(random.choice(CARACTERES) for _ in range(len(ALVO)))
        self.fitness = sum(1 for s, a in zip(self.solucao, ALVO) if s == a)
        self.falhas = 0

    def explorar_com_vizinha(self, vizinha):
        # Diferencial Didático: A abelha tenta copiar um acerto da vizinha
        nova_lista = list(self.solucao)
        indices_diferentes = [i for i in range(len(ALVO)) if self.solucao[i] != vizinha.solucao[i]]
        
        if indices_diferentes:
            i = random.choice(indices_diferentes)
            nova_lista[i] = vizinha.solucao[i] # "Aprende" com a vizinha
        else:
            # Se forem iguais, tenta uma mutação aleatória para descobrir algo novo
            nova_lista[random.randint(0, len(ALVO)-1)] = random.choice(CARACTERES)

        nova_sol = ''.join(nova_lista)
        novo_fit = sum(1 for s, a in zip(nova_sol, ALVO) if s == a)

        if novo_fit > self.fitness:
            self.solucao, self.fitness, self.falhas = nova_sol, novo_fit, 0
        else:
            self.falhas += 1

# Execução do algoritmo de otimização inspirado nas abelhas
colonia = [Abelha() for _ in range(TAMANHO_COLONIA)]
ciclo = 0

while True:
    melhor = max(colonia, key=lambda a: a.fitness)
    print(f"Ciclo {ciclo:03d} | Néctar: {melhor.fitness} | Fonte: {melhor.solucao}")
    
    if melhor.fitness == len(ALVO): break

    # FASE 1 e 2: Operárias e Observadoras agora usam lógica de vizinhança
    for i in range(TAMANHO_COLONIA):
        vizinha = random.choice(colonia) # Escolhe uma colega para observar
        colonia[i].explorar_com_vizinha(vizinha)

    # FASE 3: Batedoras (Scouts)
    for a in colonia:
        if a.falhas > LIMIT: a.__init__()
    
    ciclo += 1