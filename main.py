# main.py
import numpy as np
import matplotlib.pyplot as plt
from config import get_backend, NUM_QUBITS, J_COUPLING, H_FIELD, DT, TOTAL_TIME, SHOTS
from quantum_model import IsingModel
from pvqd_simulation import PVQDSimulator


def main():
    # 1. Configuração do Backend (Local ou Real definido no config.py)
    backend = get_backend()

    # 2. Definição do Modelo Físico
    ising = IsingModel(NUM_QUBITS, J_COUPLING, H_FIELD, DT)

    # 3. Estado Inicial
    # Precisamos de um pequeno ruído nos parâmetros para o otimizador não travar em zero
    qc_temp, params_vec = ising.get_ansatz()
    initial_params = np.random.uniform(-0.01, 0.01, len(params_vec))

    # Define número de passos
    steps = int(TOTAL_TIME / DT)
    times = np.linspace(0, TOTAL_TIME, steps + 1)

    print(f"\n=== Iniciando PVQD ({NUM_QUBITS} Qubits) ===")
    print(f"Passos de tempo: {steps}")
    print(f"Backend: {backend.name}")

    # --- A. Simulação PVQD (Quantum) ---
    pvqd = PVQDSimulator(backend, ising, SHOTS)
    current_params = initial_params
    pvqd_magnetizations = []


    # Mede t=0
    print("Medindo estado inicial...")
    mag_t0 = pvqd.compute_magnetization(current_params)
    pvqd_magnetizations.append(mag_t0)
    print(f"t=0.00 | Mag: {mag_t0:.4f}")

    for t in range(steps):
        # Passo de Otimização
        print(f"Processando passo {t + 1}/{steps}...", end='\r')

        # Otimiza os parâmetros para o próximo instante de tempo
        next_params = pvqd.step(current_params)
        current_params = next_params

        # Mede a propriedade física (Magnetização)
        mag = pvqd.compute_magnetization(current_params)
        pvqd_magnetizations.append(mag)

        # Mostra progresso
        print(f"t={(t + 1) * DT:.2f} | Mag: {mag:.4f}      ")

    # --- B. Simulação Exata (Clássica - Gabarito) ---
    print("\n\nCalculando solução exata para comparação...")
    # Estado inicial |0...0> (vetor coluna [1, 0, ...])
    psi0 = np.zeros((2 ** NUM_QUBITS, 1))
    psi0[0] = 1.0
    exact_magnetizations = ising.exact_evolution(psi0, TOTAL_TIME, steps)

    # --- C. Plotagem (Exact vs PVQD) ---
    print("Gerando Gráfico...")
    plt.figure(figsize=(10, 6))

    # Linha Exata (Teoria)
    plt.plot(times, exact_magnetizations, 'k--', label='Exato (Teórico)', linewidth=2)

    # Pontos PVQD (Simulação)
    plt.plot(times, pvqd_magnetizations, 'ro-', label=f'PVQD ({backend.name})', markersize=6)

    plt.title(f"Dinâmica Quântica: PVQD vs Exato (Ising 2 Qubits)\nJ={J_COUPLING}, h={H_FIELD}, dt={DT}")
    plt.xlabel("Tempo (t)")
    plt.ylabel("Magnetização Média <Z>")
    plt.legend()
    plt.grid(True, alpha=0.3)

    # Salvar e mostrar
    filename = "pvqd_result_plot.png"
    plt.savefig(filename)
    print(f"Gráfico salvo como: {filename}")
    plt.show()


if __name__ == "__main__":
    main()





