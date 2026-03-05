import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

# --- CONFIGURAÇÕES TÉCNICAS E ESTÉTICAS ---
ALVO = "MTM-DISCRETA"
CARACTERES = "ABCDEFGHIJKLMNOPQRSTUVWXYZ-"
TAMANHO_POPULACAO = 100
TAXA_MUTACAO = 0.05 

# Resolução Full HD para alta qualidade
WIDTH, HEIGHT = 1920, 1080

# Cores da Interface (Paleta Cyberpunk/Engenharia)
COLOR_BG_START = (2, 5, 15)   # Preto profundo
COLOR_BG_END = (10, 20, 60)   # Azul Marinho UFMA
COLOR_TEXT = (220, 220, 230)  # Branco gelo
COLOR_ACCENT = (0, 255, 180)  # Ciano/Verde Neon
COLOR_MUTATION = (255, 200, 0) # Amarelo Ouro
COLOR_DIM = (60, 60, 80, 100)  # Cinza transparente

# --- FUNÇÕES LÓGICAS (Baseadas no ag.py original) ---
def gerar_individuo():
    return ''.join(random.choice(CARACTERES) for _ in range(len(ALVO)))

def calcular_fitness(individuo):
    return sum(1 for ind, alvo in zip(individuo, ALVO) if ind == alvo)

def crossover(pai1, pai2):
    ponto = random.randint(0, len(ALVO) - 1)
    return pai1[:ponto] + pai2[ponto:]

def mutar(individuo):
    lista = list(individuo)
    for i in range(len(lista)):
        if random.random() < TAXA_MUTACAO:
            lista[i] = random.choice(CARACTERES)
    return ''.join(lista)

# --- FUNÇÕES DE ESTILIZAÇÃO VISUAL ---
def draw_gradient_bg(width, height):
    """Cria um fundo gradiente radial suave"""
    base = Image.new("RGB", (width, height), COLOR_BG_START)
    top = Image.new("RGB", (width, height), COLOR_BG_END)
    mask = Image.new("L", (width, height))
    mask_draw = ImageDraw.Draw(mask)
    mask_draw.ellipse([width//4, height//4, width*3//4, height*3//4], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(radius=200))
    return Image.composite(top, base, mask)

def draw_text_with_glow(img, pos, text, font, color, glow_color, blur_radius=5):
    """Renderiza texto com um efeito de brilho neon (glow) corrigido"""
    # Criamos uma camada temporária para o brilho
    glow_layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    glow_draw = ImageDraw.Draw(glow_layer)
    glow_draw.text(pos, text, font=font, fill=glow_color)
    
    # Aplicamos o desfoque na camada de brilho
    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(blur_radius))
    
    # Colamos a camada de brilho na imagem principal usando alpha composite
    img.paste(glow_layer, (0, 0), glow_layer)
    
    # Desenhamos o texto nítido por cima
    draw = ImageDraw.Draw(img)
    draw.text(pos, text, font=font, fill=color)

def draw_cyber_frame(gen, melhor, fit, population_sample):
    """Gera um quadro de UI tecnológica corrigindo o erro de colagem"""
    img = draw_gradient_bg(WIDTH, HEIGHT).convert("RGBA")
    
    # Carregar Fontes
    try:
        font_main = ImageFont.truetype("consola.ttf", 140)
        font_ui = ImageFont.truetype("consola.ttf", 40)
        font_cloud = ImageFont.truetype("consola.ttf", 30)
    except:
        font_main = font_ui = font_cloud = ImageFont.load_default()

    # --- PAINEL DE STATUS ---
    draw = ImageDraw.Draw(img)
    draw.rectangle([50, 50, WIDTH-50, 150], outline=COLOR_DIM, width=2)
    
    # Chamada corrigida da função de brilho
    draw_text_with_glow(img, (80, 70), "SISTEMA DE MONITORAMENTO EVOLUTIVO", font_ui, COLOR_ACCENT, COLOR_ACCENT)
    
    # Barras de Progresso
    fit_per = fit / len(ALVO)
    draw.rectangle([WIDTH-450, 70, WIDTH-80, 90], outline=COLOR_TEXT, width=2)
    draw.rectangle([WIDTH-448, 72, int(WIDTH-450 + (368 * fit_per)), 88], fill=COLOR_ACCENT)
    draw.text((WIDTH-450, 100), f"FITNESS: {fit:02d}/{len(ALVO)}", font=font_ui, fill=COLOR_TEXT)
    draw.text((80, 160), f"GERAÇÃO: {gen:03d}/200", font=font_ui, fill=COLOR_TEXT)

    # --- RENDERIZAÇÃO DO CROMOSSOMO LÍDER ---
    char_width = 130
    start_x = WIDTH//2 - (len(ALVO) * char_width)//2
    
    for i, (char, target) in enumerate(zip(melhor, ALVO)):
        x = start_x + i * char_width
        y = HEIGHT//2 - 100
        if char == target:
            draw_text_with_glow(img, (x, y), char, font_main, COLOR_ACCENT, COLOR_ACCENT, blur_radius=10)
        else:
            op = random.randint(150, 255)
            draw.text((x, y), char, font=font_main, fill=(COLOR_TEXT[0], COLOR_TEXT[1], COLOR_TEXT[2], op))

    # --- NUVEM DINÂMICA ---
    for i, ind in enumerate(population_sample):
        x = 100 + (i % 8) * 220 + random.randint(-10, 10)
        y = HEIGHT - 300 + (i // 8) * 45 + random.randint(-5, 5)
        op = random.randint(50, 150)
        draw.text((x, y), ind, font=font_cloud, fill=(COLOR_DIM[0], COLOR_DIM[1], COLOR_DIM[2], op))
        
    return img.convert("RGB") # Retorna RGB para o GIF
# --- EXECUÇÃO DO AG COM CAPTURA DE FRAMES ---
populacao = [gerar_individuo() for _ in range(TAMANHO_POPULACAO)]
frames = []
geracao = 0

# Tabela de amostra fixa para a nuvem de fundo não piscar loucamente
amostra_fixa_indices = random.sample(range(TAMANHO_POPULACAO), 24)

while True:
    populacao = sorted(populacao, key=calcular_fitness, reverse=True)
    melhor = populacao[0]
    fit = calcular_fitness(melhor)
    
    # Captura frame estilizado
    sample = [populacao[i] for i in amostra_fixa_indices]
    frames.append(draw_cyber_frame(geracao, melhor, fit, sample))
    
    if melhor == ALVO or geracao >= 200:
        break
    
    # Evolução
    nova = populacao[:10]
    while len(nova) < TAMANHO_POPULACAO:
        p1, p2 = random.sample(populacao[:30], 2)
        filho = mutar(crossover(p1, p2))
        nova.append(filho)
    populacao = nova
    geracao += 1

# Congela o resultado final
for _ in range(20): frames.append(frames[-1])

# Salva o arquivo final de alta qualidade (Duration 300ms para ficar lento e bonito)
frames[0].save("evolucao_cyber_ag.gif", 
               save_all=True, 
               append_images=frames[1:], 
               duration=300, 
               loop=0, 
               quality=95)

print(f"Sucesso! GIF Cyber-Estilizado gerado na geração {geracao}.")