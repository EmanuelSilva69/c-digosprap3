import threading
import time

# Lista de entrada desordenada
numeros = [5, 2, 8, 1, 9, 3]
resultado = []
inicio_execucao = time.time()

def rotina_sono(n):
    # O tempo de espera é proporcional ao valor do número
    time.sleep(n)
    
    # Captura o tempo decorrido desde o início
    tempo_decorrido = int(time.time() - inicio_execucao)
    
    # Ao acordar, ele é inserido na lista
    resultado.append(n)
    print(f"[T+{tempo_decorrido}s] Elemento {n} acordou e foi ordenado.")

# Criando e iniciando uma thread para cada número
threads = []
for n in numeros:
    t = threading.Thread(target=rotina_sono, args=(n,))
    threads.append(t)
    t.start()

# Aguarda o encerramento de todas as threads (Barreira de Sincronização)
for t in threads:
    t.join()

print(f"\nLista Final Ordenada: {resultado}")