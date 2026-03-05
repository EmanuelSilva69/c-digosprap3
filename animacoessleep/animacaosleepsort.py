import random
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

# --- CONFIGURAÇÕES TÉCNICAS E ESTÉTICAS ---
WIDTH, HEIGHT = 1920, 1080
FPS = 15 # Aumentado para 15 quadros por segundo para uma animação mais fluida

# Paleta Solicitada (Azul Bebê e Amarelinho)
COLOR_BG = (210, 235, 255)         # Azul Bebê 
COLOR_TEXT_MAIN = (40, 60, 80)     # Azul Marinho Escuro
COLOR_TEXT_ACCENT = (255, 250, 200) # Amarelinho Claro
COLOR_TIMER_BAR = (130, 190, 240)  # Azul Médio (Barra de carregamento)
COLOR_TIMER_FULL = (255, 240, 150) # Amarelo Dourado (Acordado)
COLOR_BOX_BG = (190, 220, 245)     # Azul interno para a caixa

VETOR_ORIGINAL = [8, 3, 5, 1, 9, 2]
NUM_ELEMENTOS = len(VETOR_ORIGINAL)
MAIOR_ELEMENTO = max(VETOR_ORIGINAL)

# --- CARREGAMENTO DO ASSET (ZZZ) ---
def load_and_resize(filename, size):
    try:
        return Image.open(filename).convert("RGBA").resize(size, Image.Resampling.LANCZOS)
    except FileNotFoundError:
        print(f"Aviso: Imagem '{filename}' não encontrada. Usando texto 'Zzz' como fallback.")
        return None

# Carrega o ícone Zzz
img_zzz = load_and_resize(r"E:\Projetos_python\mtmdiscreta\mtmdisctradutor2\animacoessleep\sleep-10.png", (40, 40))

# --- FUNÇÕES VISUAIS ESTILIZADAS ---
def draw_background(width, height):
    base = Image.new("RGB", (width, height), COLOR_BG)
    top = Image.new("RGB", (width, height), (230, 245, 255)) 
    mask = Image.new("L", (width, height))
    mask_draw = ImageDraw.Draw(mask)
    mask_draw.ellipse([width//4, height//4, width*3//4, height*3//4], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(radius=300))
    return Image.composite(top, base, mask)

def draw_text_with_shadow(draw, pos, text, font, color, shadow_color=(20, 40, 60, 40)):
    x, y = pos
    draw.text((x+2, y+2), text, font=font, fill=shadow_color)
    draw.text(pos, text, font=font, fill=color)

def draw_sleep_frame(time_elapsed, sorted_list):
    img = draw_background(WIDTH, HEIGHT).convert("RGBA")
    draw = ImageDraw.Draw(img, "RGBA")
    
    try:
        font_title = ImageFont.truetype("consola.ttf", 80) 
        font_ui = ImageFont.truetype("consola.ttf", 55)   
        font_thread = ImageFont.truetype("consola.ttf", 45)
        font_zzz = ImageFont.truetype("consola.ttf", 30) # Fallback
    except: 
        font_title = font_ui = font_thread = font_zzz = ImageFont.load_default()

    # --- PAINEL SUPERIOR ---
    draw_text_with_shadow(draw, (80, 70), "OS SCHEDULER: SLEEP SORT", font_title, COLOR_TEXT_MAIN)
    draw_text_with_shadow(draw, (WIDTH-600, 100), f"TEMPO SISTEMA: {time_elapsed:.1f}s", font_ui, COLOR_TEXT_MAIN)

    # --- ÁREA CENTRAL: FILA DE ESPERA ---
    # Coordenadas ajustadas para comportar todas as threads perfeitamente
    box_top = 220
    box_bottom = HEIGHT - 280
    box_left = 60
    box_right = WIDTH - 60
    
    # Fundo semi-transparente para a caixa
    draw.rectangle([box_left, box_top, box_right, box_bottom], fill=(255,255,255,100), outline=COLOR_TEXT_MAIN, width=3)
    draw_text_with_shadow(draw, (200, 240), "FILA DE THREADS (CPU OCIOSA - ESPERANDO I/O)", font_ui, COLOR_TEXT_MAIN)
    
    start_y = 330
    bar_height = 55
    spacing = 25 # Espaçamento entre as barras
    
    for i, n in enumerate(VETOR_ORIGINAL):
        current_y = start_y + i * (bar_height + spacing)
        
        time_left = max(0, n - time_elapsed)
        is_awake = time_elapsed >= n
        
        bar_x_start = 220
        bar_x_end = WIDTH - 220
        max_bar_width = bar_x_end - bar_x_start
        
        # Fundo da barra
        draw.rectangle([bar_x_start, current_y, bar_x_end, current_y + bar_height], outline=COLOR_TEXT_MAIN, width=2)
        
        if not is_awake:
            # Barra esvaziando da direita para a esquerda (cronômetro)
            timer_width = (time_left / MAIOR_ELEMENTO) * max_bar_width
            draw.rectangle([bar_x_start + 1, current_y + 1, int(bar_x_start + timer_width), current_y + bar_height - 1], fill=COLOR_TIMER_BAR)
            
            # Texto da Thread
            status_text = f"Thread[{n}].sleep({time_left:.1f}s)"
            draw.text((bar_x_start + 20, current_y + 5), status_text, font=font_thread, fill=COLOR_TEXT_MAIN)

            # --- ANIMAÇÃO DOS ZZZ FLUTUANTES SUBINDO ---
            # Geramos 2 partículas de Zzz em alturas diferentes
            for z in range(2):
                # O módulo (%) faz o Zzz resetar a altura e criar o loop de subida
                offset_y = ((time_elapsed * 80) + (z * 60)) % 120 
                # O seno cria o movimento suave para a esquerda/direita
                offset_x = math.sin(time_elapsed * 4 + z + i) * 20
                
                pos_zzz = (int(bar_x_start - 80 + offset_x), int(current_y + 10 - offset_y))
                
                if img_zzz:
                    img.paste(img_zzz, pos_zzz, img_zzz)
                else:
                    draw.text(pos_zzz, "Zzz", font=font_zzz, fill=(100, 150, 200, 200))
                
        else:
            # Thread Acordada (Fica totalmente Amarela)
            draw.rectangle([bar_x_start + 1, current_y + 1, bar_x_end - 1, current_y + bar_height - 1], fill=COLOR_TIMER_FULL)
            
            # Efeito Glow Amarelo (Brilho suave)
            flash_layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
            draw_flash = ImageDraw.Draw(flash_layer)
            draw_flash.rectangle([bar_x_start - 10, current_y - 10, bar_x_end + 10, current_y + bar_height + 10], fill=(255, 250, 200, 120))
            flash_layer = flash_layer.filter(ImageFilter.GaussianBlur(10))
            img.paste(flash_layer, (0, 0), flash_layer)
            
            draw = ImageDraw.Draw(img, "RGBA") # Atualiza após o paste
            draw.text((bar_x_start + 20, current_y + 5), f"Thread[{n}] ACORDADA!", font=font_thread, fill=COLOR_TEXT_MAIN)

    # --- BANDEJA DE SAÍDA: VETOR ORDENADO ---
    draw_text_with_shadow(draw, (90, HEIGHT - 230), "VETOR ORDENADO (LISTA DE SAÍDA):", font_ui, COLOR_TEXT_MAIN)
    
    char_w = 150
    start_x = WIDTH//2 - (len(VETOR_ORIGINAL)*char_w)//2
    
    # Bandeja decorativa
    draw.rectangle([start_x - 30, HEIGHT - 160, start_x + len(VETOR_ORIGINAL)*char_w, HEIGHT - 40], outline=COLOR_TEXT_MAIN, width=3, fill=(255,255,255,150))
    
    for i, n in enumerate(sorted_list):
        x = start_x + i * char_w
        flash_threshold = 0.4 # Tempo que fica amarelo ao descer
        newly_awake = (n <= time_elapsed <= n + flash_threshold)
        
        # Usa a cor principal azul escura, a menos que tenha acabado de acordar
        color = COLOR_TIMER_FULL if newly_awake else COLOR_TEXT_MAIN
        
        draw_text_with_shadow(draw, (x + 20, HEIGHT - 150), str(n), font_title, color)

    return img.convert("RGB")

# --- EXECUÇÃO DO ALGORITMO E CRIAÇÃO DO GIF ---
frames = []
sorted_list = []
time_elapsed = 0.0
max_simulated_time = float(MAIOR_ELEMENTO + 1.5)

threads_awoken = set()

print(f"Simulando Sleep Sort com Layout Corrigido para: {VETOR_ORIGINAL}")

while time_elapsed <= max_simulated_time:
    for n in VETOR_ORIGINAL:
        if n not in threads_awoken and time_elapsed >= n:
            threads_awoken.add(n)
            sorted_list.append(n)
            
    frames.append(draw_sleep_frame(time_elapsed, sorted_list))
    # Avança o tempo com base no FPS para garantir sincronia real
    time_elapsed = round(time_elapsed + (1.0 / FPS), 2)

# Congelar o resultado final
for _ in range(30): frames.append(frames[-1])

# Salva o arquivo final
duration_per_frame = int(1000 / FPS)
frames[0].save("evolucao_zzz_sleepsort.gif", 
               save_all=True, 
               append_images=frames[1:], 
               duration=duration_per_frame, 
               loop=0, 
               quality=95)

print(f"Sucesso! GIF gerado com layout arrumado e animações Zzz ('evolucao_zzz_sleepsort.gif').")