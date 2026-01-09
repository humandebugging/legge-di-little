import simpy
import numpy as np
import matplotlib.pyplot as plt

# --- PARAMETRI ---
LAMBDA_TOT = 4.0  # Arrivi totali (clienti/ora)
MU = 5.0          # Capacità di OGNI singolo server
SIM_TIME = 1000   # Più lungo per risultati più stabili

def servizio(env, resource, lista_tempi):
    arrivo = env.now
    with resource.request() as req:
        yield req
        yield env.timeout(np.random.exponential(1.0 / MU))
        lista_tempi.append(env.now - arrivo)

def esegui_confronto():
    # 1. Simulazione Code Separate (M/M/1 x 2)
    env1 = simpy.Environment()
    s1, s2 = simpy.Resource(env1, 1), simpy.Resource(env1, 1)
    attese_sep = []
    
    def gen_sep(env):
        while True:
            yield env.timeout(np.random.exponential(1.0 / LAMBDA_TOT))
            # Scelta della coda più corta (comportamento "razionale" umano)
            target = s1 if len(s1.queue) <= len(s2.queue) else s2
            env1.process(servizio(env, target, attese_sep))
            
    env1.process(gen_sep(env1))
    env1.run(until=SIM_TIME)

    # 2. Simulazione Coda Unica (M/M/2)
    env2 = simpy.Environment()
    s_multi = simpy.Resource(env2, 2)
    attese_unica = []
    
    def gen_unica(env):
        while True:
            yield env.timeout(np.random.exponential(1.0 / LAMBDA_TOT))
            env2.process(servizio(env, s_multi, attese_unica))
            
    env2.process(gen_unica(env2))
    env2.run(until=SIM_TIME)

    # --- CALCOLO MEDIE ---
    w_sep = np.mean(attese_sep)
    w_unica = np.mean(attese_unica)
    risparmio = (w_sep - w_unica) / w_sep * 100

    print(f"--- RISULTATI ---")
    print(f"Tempo medio (Code Separate): {w_sep:.3f}")
    print(f"Tempo medio (Coda Unica):    {w_unica:.3f}")
    print(f"RISPARMIO: {risparmio:.1f}%")

    # --- VISUALIZZAZIONE INTERATTIVA ---
    fig, ax = plt.subplots(figsize=(8, 6))
    bars = ax.bar(['Code Separate', 'Coda Unica'], [w_sep, w_unica], color=['#e74c3c', '#2ecc71'])
    
    ax.set_ylabel('Tempo medio nel sistema (W)')
    ax.set_title(f'Confronto Efficienza: Coda Unica vs Separate\nRisparmio di tempo: {risparmio:.1f}%')
    
    # Aggiunge i valori sopra le barre
    for bar in bars:
        height = bar.get_height()
        ax.annotate(f'{height:.2f}',
                    xy=(bar.get_x() + bar.get_width() / 2, height),
                    xytext=(0, 3), 
                    textcoords="offset points",
                    ha='center', va='bottom')

    plt.grid(axis='y', linestyle='--', alpha=0.7)
    plt.tight_layout()
    
    # Questo aprirà la finestra Tkinter
    plt.show()

if __name__ == "__main__":
    esegui_confronto()