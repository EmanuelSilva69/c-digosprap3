import random
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

# --- CONFIGURAÇÕES TÉCNICAS E ESTÉTICAS ---
WIDTH, HEIGHT = 1920, 1080
TAMANHO_COLONIA = 60 # Aumentado para lidar com 15 pontos
LIMIT = 25 

# Paleta "Natureza/Calma"
COLOR_BG_CENTER = (255, 253, 245)
COLOR_BG_EDGE = (255, 243, 214)
COLOR_TEXT_MAIN = (90, 50, 20)
COLOR_HONEY = (245, 160, 0)
COLOR_PATH_EXPLORE = (200, 180, 150, 100) # Caminhos sendo testados

# --- GERADOR DE "NÓS" (As Flores / Roteadores) ---
# Aumentado para 15 pontos para criar um "novelo" inicial complexo
random.seed(42) # Mantém as flores sempre no mesmo lugar para a apresentação
NUM_PONTOS = 15
PONTOS = [(1600, 900)] # 0: Colmeia (Pote de Mel - canto inferior direito)
for _ in range(NUM_PONTOS - 1):
    PONTOS.append((random.randint(150, 1600), random.randint(250, 900)))


# --- CARREGAMENTO DOS ASSETS ---
def load_and_resize(filename, size):
    try:
        img = Image.open(filename).convert("RGBA")
        img = img.resize(size, Image.Resampling.LANCZOS)
        return img
    except FileNotFoundError:
        print(f"Aviso: Imagem '{filename}' não encontrada.")
        return None

def remove_black_background(img, tolerance=30):
    """Remove o fundo preto da imagem da flor transformando-o em alpha/transparente"""
    if not img: return None
    datas = img.getdata()
    newData = []
    for item in datas:
        # Se os pixels RGB forem muito escuros (perto de preto), fica transparente
        if item[0] < tolerance and item[1] < tolerance and item[2] < tolerance:
            newData.append((255, 255, 255, 0)) 
        else:
            newData.append(item)
    img.putdata(newData)
    return img

img_abelha = load_and_resize(r"animacoes\a3a6b20e7233765bd13b7252e9050c0c-inseto-bonito-abelha.png", (60, 60))
img_pote = load_and_resize(r"animacoes\pote-mel-3.png", (220, 250))
img_flor = load_and_resize(r"animacoes\artpoin-moana-personagens37.png", (80, 80))
img_flor = remove_black_background(img_flor) # Trata a imagem jpg para uso como sprite


# --- LÓGICA ABC PARA ROTEAMENTO (TSP) COM 2-OPT ---
def calc_distancia(rota):
    dist = 0
    for i in range(len(rota)):
        p1 = PONTOS[rota[i]]
        p2 = PONTOS[rota[(i + 1) % len(rota)]]
        dist += math.hypot(p2[0] - p1[0], p2[1] - p1[1])
    return dist

class AbelhaRota:
    def __init__(self, rota=None):
        if rota:
            self.rota = list(rota)
        else:
            miolo = list(range(1, NUM_PONTOS))
            random.shuffle(miolo)
            self.rota = [0] + miolo
            
        self.distancia = calc_distancia(self.rota)
        self.fitness = 10000 / self.distancia
        self.falhas = 0

    def explorar(self):
        # Inteligência 2-Opt (Desfaz cruzamentos em "X")
        nova_rota = list(self.rota)
        
        if random.random() < 0.5:
            # 2-Opt: Inverte a ordem de um trecho inteiro
            idx1, idx2 = sorted(random.sample(range(1, NUM_PONTOS), 2))
            nova_rota[idx1:idx2] = reversed(nova_rota[idx1:idx2])
        else:
            # Swap Clássico
            idx1, idx2 = random.sample(range(1, NUM_PONTOS), 2)
            nova_rota[idx1], nova_rota[idx2] = nova_rota[idx2], nova_rota[idx1]
        
        nova_dist = calc_distancia(nova_rota)
        novo_fit = 10000 / nova_dist
        
        if novo_fit > self.fitness:
            self.rota, self.distancia, self.fitness, self.falhas = nova_rota, nova_dist, novo_fit, 0
        else:
            self.falhas += 1

# --- DESENHO VISUAL ---
def draw_soft_bg(width, height):
    base = Image.new("RGB", (width, height), COLOR_BG_EDGE)
    top = Image.new("RGB", (width, height), COLOR_BG_CENTER)
    mask = Image.new("L", (width, height))
    mask_draw = ImageDraw.Draw(mask)
    mask_draw.ellipse([-width//2, -height//2, width*1.5, height*1.5], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(radius=400))
    return Image.composite(top, base, mask)

def draw_text_shadow(draw, pos, text, font, color, shadow_color=(200, 200, 200, 150)):
    x, y = pos
    draw.text((x+2, y+2), text, font=font, fill=shadow_color)
    draw.text(pos, text, font=font, fill=color)

def draw_route_frame(ciclo, melhor_abelha, colonia_sample):
    img = draw_soft_bg(WIDTH, HEIGHT).convert("RGBA")
    draw = ImageDraw.Draw(img, "RGBA")
    
    try:
        font_ui = ImageFont.truetype("arialbd.ttf", 45)
        font_node = ImageFont.truetype("arialbd.ttf", 25)
    except: font_ui = font_node = ImageFont.load_default()

    # 1. UI (Cabeçalho)
    draw.text((80, 80), "ABC: Otimização Dinâmica de Rotas (15 Nós)", font=font_ui, fill=COLOR_HONEY)
    draw.text((80, 150), f"Ciclo de Evolução: {ciclo:03d}", font=font_ui, fill=COLOR_TEXT_MAIN)
    draw.text((WIDTH-600, 150), f"Distância Encontrada: {int(melhor_abelha.distancia)} px", font=font_ui, fill=COLOR_TEXT_MAIN)

    # 2. Desenhar Caminhos Sendo Explorados (Linhas finas)
    for abelha in colonia_sample:
        rota = abelha.rota
        for i in range(len(rota)):
            p1 = PONTOS[rota[i]]
            p2 = PONTOS[rota[(i+1) % len(rota)]]
            draw.line([p1, p2], fill=COLOR_PATH_EXPLORE, width=2)

    # 3. Desenhar o MELHOR Caminho Atual (Linha grossa de Mel)
    melhor_rota = melhor_abelha.rota
    for i in range(len(melhor_rota)):
        p1 = PONTOS[melhor_rota[i]]
        p2 = PONTOS[melhor_rota[(i+1) % len(melhor_rota)]]
        draw.line([p1, p2], fill=(245, 160, 0, 200), width=6)

    # 4. Desenhar os Nós (Pote, Flores e Números)
    for i, pt in enumerate(PONTOS):
        if i == 0:
            if img_pote:
                img.paste(img_pote, (pt[0]-110, pt[1]-125), img_pote)
        else:
            if img_flor:
                # Cola a flor rosa
                img.paste(img_flor, (pt[0]-40, pt[1]-40), img_flor)
            else:
                draw.ellipse([pt[0]-25, pt[1]-25, pt[0]+25, pt[1]+25], fill=(255,200,0))
            
            # Número da flor centralizado na base
            draw = ImageDraw.Draw(img, "RGBA") # Atualiza draw
            draw_text_shadow(draw, (pt[0]-10, pt[1]+20), str(i), font_node, COLOR_TEXT_MAIN)

    # 5. Colar as Abelhinhas voando pelo melhor caminho
    if img_abelha:
        for i in range(1, len(melhor_rota)):
            pt = PONTOS[melhor_rota[i]]
            # Abelha voando acima da flor
            img.paste(img_abelha, (pt[0]-30, pt[1]-80), img_abelha)

    return img.convert("RGB")

# --- EXECUÇÃO DO ALGORITMO ---
colonia = [AbelhaRota() for _ in range(TAMANHO_COLONIA)]
frames = []
ciclo = 0
melhor_distancia_global = float('inf')
ciclos_sem_melhorar = 0

print("Desembaraçando 15 nós de rede. Aguarde...")

while ciclo < 200: # Roda por até 200 ciclos
    melhor_a = max(colonia, key=lambda a: a.fitness)
    
    sample = random.sample(colonia, 15)
    frames.append(draw_route_frame(ciclo, melhor_a, sample))
    
    if melhor_a.distancia < melhor_distancia_global:
        melhor_distancia_global = melhor_a.distancia
        ciclos_sem_melhorar = 0
    else:
        ciclos_sem_melhorar += 1

    if ciclos_sem_melhorar > 50:
        break

    for i in range(TAMANHO_COLONIA):
        colonia[i].explorar()
    
    for a in colonia:
        if a.falhas > LIMIT: 
            a.__init__()
            
    ciclo += 1

for _ in range(20): frames.append(frames[-1])

frames[0].save("evolucao_rotas_abc_moana.gif", save_all=True, append_images=frames[1:], duration=250, loop=0)
print(f"Pronto! A animação 'evolucao_rotas_abc_moana.gif' foi gerada com sucesso.")