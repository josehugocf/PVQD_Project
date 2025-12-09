# quantum_model.py
from qiskit import QuantumCircuit
from qiskit.circuit import ParameterVector
import numpy as np
from scipy.linalg import expm


class IsingModel:
    def __init__(self, num_qubits, J, h, dt):
        self.num_qubits = num_qubits
        self.J = J
        self.h = h
        self.dt = dt

    def get_ansatz(self):

        qc = QuantumCircuit(self.num_qubits)
        depth = 3

        # O número de parâmetros aumenta, mas a precisão também
        # Estrutura por camada: (Ry, Rx) em cada qubit
        num_params_per_layer = 2 * self.num_qubits
        total_params = num_params_per_layer * (depth + 1)

        theta = ParameterVector('θ', total_params)
        idx = 0

        # Camada Inicial
        for i in range(self.num_qubits):
            qc.ry(theta[idx], i)
            qc.rx(theta[idx + 1], i)  # Adicionado RX
            idx += 2

        # Camadas Repetidas
        for _ in range(depth):
            # Entanglement
            if self.num_qubits > 1:
                # Cadeia linear de emaranhamento
                for i in range(self.num_qubits - 1):
                    qc.cz(i, i + 1)

            # Rotações Variacionais
            for i in range(self.num_qubits):
                qc.ry(theta[idx], i)
                qc.rx(theta[idx + 1], i)  # Adicionado RX
                idx += 2

        return qc, theta

    def get_trotter_step(self):
        """
        Operador de Evolução U(dt) = e^{-i H dt}
        """
        qc = QuantumCircuit(self.num_qubits)

        # Rzz (Interação)
        angle_zz = 2 * self.J * self.dt
        if self.num_qubits > 1:
            for i in range(self.num_qubits - 1):
                qc.rzz(angle_zz, i, i + 1)

        # Rx (Campo Transverso)
        angle_x = 2 * self.h * self.dt
        for i in range(self.num_qubits):
            qc.rx(angle_x, i)

        return qc

    def get_hamiltonian_matrix(self):
        """Matriz exata."""
        I = np.array([[1, 0], [0, 1]])
        X = np.array([[0, 1], [1, 0]])
        Z = np.array([[1, 0], [0, -1]])

        # Construção manual para 2 qubits
        # H = -J(Z0Z1) - h(X0 + X1)
        ZZ = np.kron(Z, Z)
        XI = np.kron(X, I)
        IX = np.kron(I, X)

        H = -self.J * ZZ - self.h * (XI + IX)
        return H

    def exact_evolution(self, initial_state, total_time, steps):
        H = self.get_hamiltonian_matrix()
        dt = total_time / steps
        U_dt = expm(-1j * H * dt)

        current_state = initial_state
        magnetizations = []

        # Observável Mz
        Z = np.array([[1, 0], [0, -1]])
        I = np.array([[1, 0], [0, 1]])
        Mz = 0.5 * (np.kron(Z, I) + np.kron(I, Z))

        for _ in range(steps + 1):
            mag = np.real(current_state.conj().T @ Mz @ current_state)[0, 0]
            magnetizations.append(mag)
            current_state = U_dt @ current_state

        return magnetizations











