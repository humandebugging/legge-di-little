import simpy
import numpy as np
import matplotlib.pyplot as plt

# --- PARAMETRI DELLA SIMULAZIONE ---
LAMBDA = 4.0   # Tasso di arrivo (clienti all'ora)
MU = 5.0       # Tasso di servizio (clienti che il server può gestire all'ora)
# Nota: MU deve essere > LAMBDA per stabilità
SIM_TIME = 1000 # Durata della simulazione

# Liste per raccogliere dati
tempi_nel_sistema = []
presenze_nel_sistema = []
tempi_osservazione = []

def cliente(env, nome, server):
    arrivo = env.now
    
    with server.request() as richiesta:
        yield richiesta
        # Tempo di servizio esponenziale
        tempo_servizio = np.random.exponential(1.0 / MU)
        yield env.timeout(tempo_servizio)
        
        fine = env.now
        tempi_nel_sistema.append(fine - arrivo)

def generatore_clienti(env, server):
    i = 0
    while True:
        # Tempo tra arrivi esponenziale
        yield env.timeout(np.random.exponential(1.0 / LAMBDA))
        i += 1
        env.process(cliente(env, f'Cliente {i}', server))

def monitor(env, server):
    while True:
        # Registra quante persone ci sono (in coda + in servizio)
        presenze_nel_sistema.append(len(server.queue) + server.count)
        tempi_osservazione.append(env.now)
        yield env.timeout(0.1) # Campionamento frequente

# --- ESECUZIONE ---
env = simpy.Environment()
server = simpy.Resource(env, capacity=1)
env.process(generatore_clienti(env, server))
env.process(monitor(env, server))
env.run(until=SIM_TIME)

# --- CALCOLO RISULTATI ---
L_simulato = np.mean(presenze_nel_sistema)
W_simulato = np.mean(tempi_nel_sistema)
L_teorico_Little = LAMBDA * W_simulato

print(f"--- RISULTATI SIMULAZIONE ---")
print(f"L medio osservato (Persone nel sistema): {L_simulato:.2f}")
print(f"W medio osservato (Tempo nel sistema): {W_simulato:.2f}")
print(f"Verifica Legge di Little (Lambda * W): {L_teorico_Little:.2f}")
print(f"Differenza: {abs(L_simulato - L_teorico_Little):.4f}")

# --- VISUALIZZAZIONE ---
plt.figure(figsize=(10, 6))
plt.plot(tempi_osservazione, np.cumsum(presenze_nel_sistema) / np.arange(1, len(presenze_nel_sistema) + 1), label='L medio cumulativo')
plt.axhline(y=L_teorico_Little, color='r', linestyle='--', label='Target Legge di Little')
plt.title(f'Convergenza verso la Legge di Little (λ={LAMBDA}, μ={MU})')
plt.xlabel('Tempo di simulazione')
plt.ylabel('Numero medio di persone (L)')
plt.legend()
plt.grid(True)
plt.show()