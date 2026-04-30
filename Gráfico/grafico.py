'''import numpy as np
import matplotlib.pyplot as plt
import math

# --- CONFIGURAÇÃO ---
N_ANTENAS = 4
ESPACAMENTO = 0.5
ANGULAÇÃO_DESEJADA = 27.9

def calcular_defasagens_butler():
    print("--- Calculadora de Defasagem (Matriz de Butler) ---")
    
    try:        
        # Verificação básica: Butler precisa ser potência de 2
        # Se log2(N) for um inteiro, é potência de 2.
        if N_ANTENAS <= 0 or not math.log2(N_ANTENAS).is_integer():
            print(f"Erro: {N_ANTENAS} não é uma potência de 2 válida para Matriz de Butler.")
            return

        print(f"\n{'-'*40}")
        print(f"Diferença de fase entre portas de saída")
        print(f"{'-'*40}")

        # O loop percorre de 1 até N/2
        # Exemplo N=4: range vai de 1 até 2.
        # Isso gera os índices para a fórmula (2p-1)
        for p in range(1, (N_ANTENAS // 2) + 1):
            
            # Aplicação da fórmula: ((2p - 1) / N) * 180
            magnitude = ((2 * p) - 1) / N_ANTENAS * 180
            
            # Gera o par positivo e negativo
            defasagem_pos = magnitude
            defasagem_neg = -magnitude
            
            # Formatação para exibição
            print(f"p = {p:<6} | {defasagem_pos:+.2f}°")
            print(f"p = {p:<6} | {defasagem_neg:+.2f}°")

    except ValueError:
        print("Erro: Por favor, insira um número inteiro válido.")

# Executa a função
if __name__ == "__main__":
    calcular_defasagens_butler()

def array_factor_db_final(N, d_lambda, theta_deg):

    #definições
    k = 2 * np.pi                     #k=2*\pi, porque é foi assumido que \lambda=1 para normalizar
    theta_rad = np.radians(theta_deg) #converte graus em radianos
    intervalo_theta = np.linspace(0, np.pi, 1000) #0 a 180 graus

    #cálculo do delta \delta=-kd\mathrm{cos}(\theta)
    delta = -k * d_lambda * np.cos(theta_rad)

    print(f"\n{'='*20}")
    print(f"PARAMETROS DO ARRAY")
    print(f"{'='*20}")
    print(f"Número de elementos (N): {N}")
    print(f"Espaçamento (d): {d_lambda} lambda")
    print(f"Direção do Feixe: {theta_deg}°")
    print(f"Delta (defasagem entre elementos): {np.degrees(delta):.2f}°")

    # --- 3. Fases Individuais ---
    print(f"\n{'-'*37}")
    print(f"FASE DE EXCITAÇÃO (Delta) POR ANTENA")
    print(f"{'-'*37}")

    elementos = np.arange(N)
    fases_rad = elementos * delta

    # Normalização (-180 a 180)
    fases_deg = np.degrees(fases_rad) % 360
    fases_deg = np.where(fases_deg > 180, fases_deg - 360, fases_deg)

    for i, fase in enumerate(fases_deg):
        print(f"Antena {i+1}: {fase:>7.2f}°")
    print(f"{'='*40}\n")

    #Cálculo do array factor
    psi = k * d_lambda * np.cos(intervalo_theta) + delta
    arg_num = (N * psi / 2) / np.pi
    arg_den = (psi / 2) / np.pi

    # Cálculo Linear (Magnitude) DO AF SOZINHO
    af_linear = np.abs(np.sinc(arg_num) / np.sinc(arg_den))

    #Conta que gera o "Element Factor", o campo elétrico da primeira antena que multiplica o AF. EF*AF
    #Simula uma antena real que não irradia para as laterais extremas (0 e 180)
    ef = np.sin(intervalo_theta)

    # Cálculo Linear DO PADRÃO TOTAL (AF * EF)
    total_pattern_linear = af_linear * ef

    # --- 5. Conversão para dB (ALTERADO) ---
    # Definimos o limite inferior aqui para usar nos dois cálculos
    LIMITE_INFERIOR_DB = -40

    # ### NOVO: Convertendo o AF SOZINHO para dB ###
    # Clip para evitar log(0)
    af_only_linear_clipped = np.clip(af_linear, 1e-6, 1.0)
    af_only_db = 20 * np.log10(af_only_linear_clipped)
    # Aplica o piso de ruído
    af_only_db = np.maximum(af_only_db, LIMITE_INFERIOR_DB)

    # ### ALTERADO: Convertendo o PADRÃO TOTAL para dB ###
    # (Renomeei a variável final para 'total_db' para ficar mais claro)
    total_pattern_clipped = np.clip(total_pattern_linear, 1e-6, 1.0)
    total_db = 20 * np.log10(total_pattern_clipped)
    total_db = np.maximum(total_db, LIMITE_INFERIOR_DB)


    # --- 6. Plotagem ---
    fig = plt.figure(figsize=(10, 8))
    ax = fig.add_subplot(111, projection='polar')

    # Configuração Horizontal
    ax.set_thetamin(0)
    ax.set_thetamax(180)
    ax.set_theta_zero_location("E")
    ax.set_theta_direction(1)

    # --- PLOTAGEM DAS DUAS LINHAS (ALTERADO) ---

    # 1. Plota o Array Factor SOZINHO
    # Usei cor vermelha ('r') e linha tracejada ('--') para diferenciar
    # 'alpha=0.6' deixa ela meio transparente para não esconder a linha principal
    ax.plot(intervalo_theta, af_only_db, label='AF Sozinho', color='r', linewidth=2, alpha=0.6)

    # 2. Plota o Padrão TOTAL (AF * EF)
    # Mantive azul sólido ('b') e mais grosso (linewidth=2) como destaque
    ax.plot(intervalo_theta, total_db, label='Total (AF x EF)', color='b', linewidth=2)

    # -------------------------------------------

    # Marcador do alvo
    ax.plot([theta_rad], [0], 'ro', label=f'Alvo ({theta_deg}°)')

    # Configuração dos anéis de dB
    ax.set_rmin(LIMITE_INFERIOR_DB)
    ax.set_rmax(0)
    ax.set_rticks([-30, -20, -10, 0])
    ax.set_rlabel_position(20)

    # Título
    ax.set_title(f'Comparação: AF vs Total\nN={N}, Alvo={theta_deg}°', pad=20)

    ax.legend(loc='best', bbox_to_anchor=(1.1, 1.1))
    ax.grid(True, alpha=0.4)

    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    array_factor_db_final(N_ANTENAS, ESPACAMENTO, ANGULAÇÃO_DESEJADA)'''

'''import numpy as np
import matplotlib.pyplot as plt
import math

# --- CONFIGURAÇÃO ---
N_ANTENAS = 4
ESPACAMENTO = 0.5 

def calcular_deltas_butler(n_antenas):
    """
    Calcula as defasagens (Deltas) necessárias para uma Matriz de Butler NxN.
    Retorna uma lista de dicionários com o nome do feixe e o valor de Delta em Graus.
    """
    lista_feixes = []
    
    # Verificação básica
    if n_antenas <= 0 or not math.log2(n_antenas).is_integer():
        print(f"Erro: {n_antenas} não é potência de 2.")
        return []

    print(f"\n{'-'*40}")
    print(f"Diferença de fase entre portas de saída")
    print(f"{'-'*40}")

    # Loop de 1 até N/2 (Ex: para N=4, p vai ser 1 e 2)
    for p in range(1, (n_antenas // 2) + 1):
        
        # Fórmula da Butler: magnitude = ((2p - 1) / N) * 180
        magnitude = ((2 * p) - 1) / n_antenas * 180
        
        # Butler gera pares de feixes (Esq/Dir) com fases simétricas
        # Adicionamos à lista para plotar depois
        lista_feixes.append({'nome': f'Modo {p}R', 'delta_deg': magnitude})
        lista_feixes.append({'nome': f'Modo {p}L', 'delta_deg': -magnitude})
        
        print(f"p={p}: ±{magnitude:.2f}°")
    
    # Ordena a lista para que a legenda do gráfico fique bonita (opcional)
    lista_feixes.sort(key=lambda x: x['delta_deg'])
    return lista_feixes

def plotar_matriz_completa(N, d_lambda, lista_feixes):
    
    # Definições Físicas
    k = 2 * np.pi
    intervalo_theta = np.linspace(0, np.pi, 1000) # 0 a 180 graus
    
    # Prepara o Gráfico Polar ÚNICO
    fig = plt.figure(figsize=(12, 9))
    ax = fig.add_subplot(111, projection='polar')
    
    # Configurações do Eixo
    ax.set_thetamin(0)
    ax.set_thetamax(180)
    ax.set_theta_zero_location("E")
    ax.set_theta_direction(1)
    
    # Cores para diferenciar os feixes (ciclo de cores)
    cores = ['blue', 'red', 'green', 'purple', 'orange', 'cyan']
    
    print(f"\n{'-'*40}")
    print(f"FASE DE EXCITAÇÃO (Delta) POR ANTENA")
    print(f"{'-'*40}")

    # --- LOOP PRINCIPAL: PLOTA CADA FEIXE ---
    for i, feixe in enumerate(lista_feixes):
        
        nome = feixe['nome']
        delta_deg = feixe['delta_deg']
        delta_rad = np.radians(delta_deg)
        
        # 1. Cálculo do Array Factor (AF)
        # psi = k*d*cos(theta) + delta
        psi = k * d_lambda * np.cos(intervalo_theta) + delta_rad
        arg_num = (N * psi / 2) / np.pi
        arg_den = (psi / 2) / np.pi
        
        af_linear = np.abs(np.sinc(arg_num) / np.sinc(arg_den))
        
        # 2. Element Factor (EF)
        ef = np.sin(intervalo_theta)
        
        # 3. Padrão Total (AF * EF)
        total_pattern = af_linear * ef
        
        # 4. Conversão para dB
        total_pattern = np.clip(total_pattern, 1e-6, 1.0)
        total_db = 20 * np.log10(total_pattern)
        total_db = np.maximum(total_db, -40) # Limite visual -40dB
        
        # 5. Descobrir onde está o pico (para marcar o ponto)
        # O pico ocorre onde psi aprox 0 -> cos(theta) = -delta/kd
        cos_theta_pico = -delta_rad / (k * d_lambda)
        
        # Proteção matemática para arccos (deve estar entre -1 e 1)
        if abs(cos_theta_pico) <= 1:
            theta_pico_rad = np.arccos(cos_theta_pico)
            theta_pico_deg = np.degrees(theta_pico_rad)
            
            # Plotar a Linha do Feixe
            cor_atual = cores[i % len(cores)]
            ax.plot(intervalo_theta, total_db, label=f'{nome} ($\delta$={delta_deg:.0f}°)', color=cor_atual, linewidth=2)
            
            # Plotar o Marcador do Pico
            ax.plot([theta_pico_rad], [0], 'o', color=cor_atual, markersize=8)
            
            print(f"{nome}: Delta {delta_deg:>6.1f}° -> Aponta para {theta_pico_deg:.1f}°")
        else:
            print(f"{nome}: Delta {delta_deg:.1f}° -> Feixe fora do espectro visível!")

    # --- COSMÉTICA FINAL DO GRÁFICO ---
    ax.set_rmin(-40)
    ax.set_rmax(0)
    ax.set_rticks([-30, -20, -10, 0])
    ax.set_rlabel_position(20)
    
    ax.set_title(f'Matriz de Butler {N}x{N} Completa\n(Padrão Total: AF x EF)', pad=20)
    ax.legend(loc='best', bbox_to_anchor=(1.1, 1.1))
    ax.grid(True, alpha=0.4)
    
    plt.tight_layout()
    plt.show()

# --- EXECUÇÃO ---
if __name__ == "__main__":
    # 1. Obtém a lista de deltas da calculadora
    feixes_calculados = calcular_deltas_butler(N_ANTENAS)
    
    # 2. Passa essa lista para o plotador
    if feixes_calculados:
        plotar_matriz_completa(N_ANTENAS, ESPACAMENTO, feixes_calculados) '''


import numpy as np
import matplotlib.pyplot as plt
import math

# --- CONFIGURAÇÃO ---
N_ANTENAS = 4
ESPACAMENTO = 0.5 

def calcular_deltas_butler(n_antenas):
    """
    Calcula as defasagens (Deltas) necessárias para uma Matriz de Butler NxN.
    """
    lista_feixes = []
    
    # Verificação básica
    if n_antenas <= 0 or not math.log2(n_antenas).is_integer():
        print(f"Erro: {n_antenas} não é potência de 2.")
        return []

    print(f"\n{'-'*11}")
    print(f"DEFASAGENS") #deltas
    print(f"{'-'*11}")

    # Loop de 1 até N/2
    for p in range(1, (n_antenas // 2) + 1):
        
        magnitude = ((2 * p) - 1) / n_antenas * 180
        
        # Gera pares de feixes (Positivo e Negativo)
        # Removemos o nome "Modo X" e guardamos apenas o valor
        lista_feixes.append({'delta_deg': magnitude})
        lista_feixes.append({'delta_deg': -magnitude})
        
        print(f"p={p}: ±{magnitude:.2f}°")
    
    # Ordena a lista para organização da legenda
    lista_feixes.sort(key=lambda x: x['delta_deg'])
    return lista_feixes

def plotar_matriz_completa(N, d_lambda, lista_feixes):
    
    # Definições Físicas
    k = 2 * np.pi
    intervalo_theta = np.linspace(0, np.pi, 1000) # 0 a 180 graus
    
    # Prepara o Gráfico Polar ÚNICO
    fig = plt.figure(figsize=(12, 9))
    ax = fig.add_subplot(111, projection='polar')
    
    # Configurações do Eixo
    ax.set_thetamin(0)
    ax.set_thetamax(180)
    ax.set_theta_zero_location("E")
    ax.set_theta_direction(1)
    
    cores = ['blue', 'red', 'green', 'purple', 'orange', 'cyan']
    
    print(f"\n{'-'*20}")
    print(f"DIREÇÃO DOS FEIXES") #apenas o AF
    print(f"{'-'*20}")

    # --- LOOP PRINCIPAL: PLOTA CADA FEIXE ---
    for i, feixe in enumerate(lista_feixes):
        
        delta_deg = feixe['delta_deg']
        delta_rad = np.radians(delta_deg)
        
        # 1. Cálculo do Array Factor (AF)
        psi = k * d_lambda * np.cos(intervalo_theta) + delta_rad
        arg_num = (N * psi / 2) / np.pi
        arg_den = (psi / 2) / np.pi
        
        # Array Factor Puro
        af_linear = np.abs(np.sinc(arg_num) / np.sinc(arg_den))
        
        # --- ALTERAÇÃO: REMOÇÃO DO ELEMENT FACTOR ---
        # Não multiplicamos mais por np.sin(theta)
        total_pattern = af_linear 
        
        # 2. Conversão para dB
        total_pattern = np.clip(total_pattern, 1e-6, 1.0)
        total_db = 20 * np.log10(total_pattern)
        total_db = np.maximum(total_db, -40) 
        
        # 3. Descobrir onde está o pico
        cos_theta_pico = -delta_rad / (k * d_lambda)
        
        if abs(cos_theta_pico) <= 1:
            theta_pico_rad = np.arccos(cos_theta_pico)
            theta_pico_deg = np.degrees(theta_pico_rad)
            
            # Escolha da cor
            cor_atual = cores[i % len(cores)]
            
            # --- ALTERAÇÃO NA LEGENDA: APENAS DELTA ---
            label_texto = f'Com $\delta$={delta_deg:.0f}°, aponta para $\\theta$={theta_pico_deg:.1f}°'
            
            # Plotar a Linha
            ax.plot(intervalo_theta, total_db, label=label_texto, color=cor_atual, linewidth=2)
            
            # Plotar o Marcador
            ax.plot([theta_pico_rad], [0], 'o', color=cor_atual, markersize=8)
            
            # --- ALTERAÇÃO NO PRINT: SEM "MODO" ---
            print(f"Feixe com Delta {delta_deg:>6.1f}° -> Aponta para {theta_pico_deg:.1f}°")
        else:
            print(f"Feixe com Delta {delta_deg:.1f}° -> Fora do espectro visível!")

    # --- COSMÉTICA FINAL DO GRÁFICO ---
    ax.set_rmin(-40)
    ax.set_rmax(0)
    ax.set_rticks([-30, -20, -10, 0])
    ax.set_rlabel_position(20)
    
    ax.set_title(f'Matriz de Butler {N}x{N}', pad=20)
    ax.legend(loc='best', bbox_to_anchor=(1.3, 1.1))
    ax.grid(True, alpha=0.4)
    
    plt.tight_layout()
    plt.show()

# --- EXECUÇÃO ---
if __name__ == "__main__":
    feixes_calculados = calcular_deltas_butler(N_ANTENAS)
    
    if feixes_calculados:
        plotar_matriz_completa(N_ANTENAS, ESPACAMENTO, feixes_calculados)
