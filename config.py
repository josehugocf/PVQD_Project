import numpy as np
from qiskit_ibm_runtime import QiskitRuntimeService
from qiskit_aer import AerSimulator

USE_QUANTUM_HARDWARE = False

# --- Parâmetros Físicos (Ising Model 2 Qubits) ---
NUM_QUBITS = 2
J_COUPLING = 1.0
H_FIELD = 1.0
DT = 0.05
TOTAL_TIME = 1.0
SHOTS = 4000


# --- Lógica de Seleção de Backend ---
def get_backend():
    if USE_QUANTUM_HARDWARE:
        # --- MODO REAL (IBM Cloud) ---
        print("\n[MODO: HARDWARE REAL] Conectando ao serviço IBM Quantum...")
        print("AVISO: Isso colocará seus jobs em uma fila real. Pode demorar horas.")

        try:
            # Tenta conectar com o canal específico
            service = QiskitRuntimeService(channel="ibm_quantum_platform")
        except Exception:
            try:
                # Tenta conectar com o padrão
                service = QiskitRuntimeService()
            except Exception as e:
                raise RuntimeError(f"Falha ao autenticar na IBM: {e}")

        print("--> Buscando o computador quântico menos ocupado...")
        try:
            # Busca apenas máquinas reais (simulator=False) e operacionais
            backend = service.least_busy(operational=True, simulator=False)
            print(f"--> SUCESSO! Conectado ao hardware: {backend.name}")
            print(f"--> Status: {backend.status().pending_jobs} jobs na fila do sistema.")
        except Exception as e:
            raise RuntimeError(f"Não foi possível encontrar um computador quântico disponível: {e}")

    else:
        # --- MODO SIMULAÇÃO (Local PC) ---
        print("\n[MODO: SIMULAÇÃO LOCAL] Inicializando AerSimulator...")
        print("AVISO: Rodando no processador do seu PC (rápido e sem fila).")
        backend = AerSimulator()
        print(f"--> Backend selecionado: {backend.name}")

    return backend








