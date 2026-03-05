import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

# --- CONFIGURAÇÕES TÉCNICAS E ESTÉTICAS ---
ALVO = "MTM-DISCRETA"
CARACTERES = "ABCDEFGHIJKLMNOPQRSTUVWXYZ-"
TAMANHO_COLONIA = 40
LIMIT = 10 
WIDTH, HEIGHT = 1920, 1080

# Paleta "Natureza/Calma"
COLOR_BG_CENTER = (255, 253, 245)  # Branco creme (Centro ensolarado)
COLOR_BG_EDGE = (255, 243, 214)    # Amarelo bem suave nas bordas
COLOR_TEXT_MAIN = (90, 50, 20)     # Marrom escuro (para leitura suave)
COLOR_HONEY = (245, 160, 0)        # Laranja Mel (Letras corretas)
COLOR_WRONG = (180, 160, 140)      # Marrom claro (Letras erradas)

# --- CARREGAMENTO DAS IMAGENS (ASSETS) ---
def load_and_resize(filename, size):
    try:
        return Image.open(filename).convert("RGBA").resize(size, Image.Resampling.LANCZOS)
    except FileNotFoundError:
        print(f"Aviso: Imagem '{filename}' não encontrada. Ela não aparecerá no GIF.")
        return None

img_abelha = load_and_resize("E:\\Projetos_python\\mtmdiscreta\\mtmdisctradutor2\\animacoes\\a3a6b20e7233765bd13b7252e9050c0c-inseto-bonito-abelha.png", (80, 80))
img_drip = load_and_resize("E:\\Projetos_python\\mtmdiscreta\\mtmdisctradutor2\\animacoes\\honey-dripping-clipart-design-illustration-free-png.png", (WIDTH, 250))
img_pote = load_and_resize("E:\\Projetos_python\\mtmdiscreta\\mtmdisctradutor2\\animacoes\\pote-mel-3.png", (260, 300))
img_path = load_and_resize("E:\\Projetos_python\\mtmdiscreta\\mtmdisctradutor2\\animacoes\\pngtree-bee-flight-path-dotted-line-png-image_6436904.png", (300, 150))

# --- LÓGICA DO ALGORITMO ABC ---
class Abelha:
    def __init__(self):
        self.solucao = ''.join(random.choice(CARACTERES) for _ in range(len(ALVO)))
        self.fitness = sum(1 for s, a in zip(self.solucao, ALVO) if s == a)
        self.falhas = 0
    def explorar(self, vizinha):
        nova_lista = list(self.solucao)
        diff = [i for i in range(len(ALVO)) if self.solucao[i] != vizinha.solucao[i]]
        if diff:
            i = random.choice(diff)
            nova_lista[i] = vizinha.solucao[i]
        else:
            nova_lista[random.randint(0, len(ALVO)-1)] = random.choice(CARACTERES)
        nova_sol = ''.join(nova_lista)
        novo_fit = sum(1 for s, a in zip(nova_sol, ALVO) if s == a)
        if novo_fit > self.fitness:
            self.solucao, self.fitness, self.falhas = nova_sol, novo_fit, 0
        else: self.falhas += 1

# --- FUNÇÕES VISUAIS ESTILIZADAS ---
def draw_soft_bg(width, height):
    """Cria um fundo radial suave e ensolarado"""
    base = Image.new("RGB", (width, height), COLOR_BG_EDGE)
    top = Image.new("RGB", (width, height), COLOR_BG_CENTER)
    mask = Image.new("L", (width, height))
    mask_draw = ImageDraw.Draw(mask)
    mask_draw.ellipse([-width//2, -height//2, width*1.5, height*1.5], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(radius=400))
    return Image.composite(top, base, mask)

def draw_text_shadow(draw, pos, text, font, color, shadow_color=(200, 200, 200, 150)):
    """Desenha texto com uma sombra suave para dar profundidade"""
    x, y = pos
    draw.text((x+3, y+3), text, font=font, fill=shadow_color)
    draw.text(pos, text, font=font, fill=color)

def draw_bee_frame(ciclo, melhor, fit, colonia_sample):
    # Fundo calmo
    img = draw_soft_bg(WIDTH, HEIGHT).convert("RGBA")
    
    # 1. Colar o mel escorrendo no topo
    if img_drip:
        img.paste(img_drip, (0, 0), img_drip)

    # 2. MOVER E AJUSTAR O POTE DE MEL MENOR
    if img_pote:
        # Puxamos mais para baixo e para o canto
        img.paste(img_pote, (WIDTH - 280, HEIGHT - 350), img_pote)
        
    # 3. Ajustar o caminho pontilhado para acompanhar o novo pote
    if img_path:
        img.paste(img_path, (WIDTH - 520, HEIGHT - 280), img_path)

    draw = ImageDraw.Draw(img, "RGBA")
    
    # Carregar Fontes
    try:
        font_main = ImageFont.truetype("arialbd.ttf", 150)
        font_ui = ImageFont.truetype("arialbd.ttf", 45)
        font_bee = ImageFont.truetype("arial.ttf", 30)
    except: 
        font_main = font_ui = font_bee = ImageFont.load_default()

    # --- PAINEL DE STATUS ---
    draw_text_shadow(draw, (80, 280), "Artificial Bee Colony", font_ui, COLOR_HONEY)
    draw_text_shadow(draw, (WIDTH-500, 280), f"Néctar: {fit:02d}/12", font_ui, COLOR_TEXT_MAIN)
    draw_text_shadow(draw, (80, 350), f"Ciclo de Busca: {ciclo:03d}", font_ui, COLOR_TEXT_MAIN)

    # --- CÁLCULO EXATO DA LARGURA PARA CENTRALIZAR ---
    # Primeiro, somamos o tamanho de todas as letras para saber a largura total da palavra
    total_width = 0
    for char in ALVO:
        try:
            total_width += font_main.getlength(char) + 20 # 20 é o espaçamento
        except AttributeError:
            total_width += 140
    total_width -= 20 # Tira o espaço extra da última letra

    # Agora definimos o ponto de partida!
    # Pegamos o centro da tela, centralizamos a palavra e subtraímos 100 pixels 
    # para jogar ela "um pouco a esquerda", compensando o pote de mel na direita.
    start_x = (WIDTH // 2) - int(total_width // 2) - 100
    current_x = start_x
    
    for i, (char, target) in enumerate(zip(melhor, ALVO)):
        # Desenha a letra
        if char == target:
            draw_text_shadow(draw, (current_x, HEIGHT//2 - 120), char, font_main, COLOR_HONEY)
        else:
            draw.text((current_x, HEIGHT//2 - 120), char, font=font_main, fill=COLOR_WRONG)
            
        # Avança o X dinamicamente para a próxima letra
        try:
            letter_width = font_main.getlength(char)
        except AttributeError:
            letter_width = 120
            
        current_x += int(letter_width) + 20

    # --- NUVEM DINÂMICA DE ABELHINHAS ---
    for i, abelha in enumerate(colonia_sample):
        offset_x, offset_y = random.randint(-10, 10), random.randint(-10, 10)
        x = 100 + (i % 7) * 220 + offset_x
        y = HEIGHT - 350 + (i // 7) * 90 + offset_y
        
        if img_abelha:
            img.paste(img_abelha, (x, y), img_abelha)
            draw = ImageDraw.Draw(img, "RGBA")
            draw.text((x + 80, y + 25), abelha.solucao[:5] + "..", font=font_bee, fill=COLOR_TEXT_MAIN)
        else:
            draw.ellipse([x, y+20, x+30, y+50], fill=(255,200,0))
            draw.text((x+40, y+20), abelha.solucao[:5] + "..", font=font_bee, fill=COLOR_TEXT_MAIN)

    return img.convert("RGB")
# --- EXECUÇÃO DO ALGORITMO E CRIAÇÃO DO GIF ---
colonia = [Abelha() for _ in range(TAMANHO_COLONIA)]
frames, ciclo = [], 0

print("Gerando os quadros da animação. Aguarde...")

while True:
    melhor_a = max(colonia, key=lambda a: a.fitness)
    # Pegamos uma amostra de 14 abelhas para não poluir demais a tela
    sample = random.sample(colonia, 14)
    frames.append(draw_bee_frame(ciclo, melhor_a.solucao, melhor_a.fitness, sample))
    
    if melhor_a.fitness == len(ALVO) or ciclo >= 150: 
        break

    for i in range(TAMANHO_COLONIA):
        colonia[i].explorar(random.choice(colonia))
    for a in colonia:
        if a.falhas > LIMIT: a.__init__()
    ciclo += 1

# Adicionar frames estáticos no final para dar tempo de ler o resultado
for _ in range(20): frames.append(frames[-1])

frames[0].save("evolucao_natural_bee.gif", save_all=True, append_images=frames[1:], duration=350, loop=0)
print(f"Sucesso! A animação fofa e natural foi gerada ('evolucao_natural_bee.gif'). Convergiu no ciclo {ciclo}.")