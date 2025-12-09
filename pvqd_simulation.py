# pvqd_simulation.py
import numpy as np
from qiskit import QuantumCircuit
from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager
from qiskit_ibm_runtime import SamplerV2 as Sampler
from scipy.optimize import minimize


class PVQDSimulator:
    def __init__(self, backend, model, shots=1000):
        self.backend = backend
        self.model = model
        self.shots = shots
        self.ansatz, self.params_vec = model.get_ansatz()
        self.trotter_gate = model.get_trotter_step()
        self.pm = generate_preset_pass_manager(backend=self.backend, optimization_level=1)

    def compute_magnetization(self, params):
        qc = self.ansatz.assign_parameters(params)
        qc.measure_all()
        qc_isa = self.pm.run(qc)
        sampler = Sampler(mode=self.backend)
        job = sampler.run([qc_isa], shots=self.shots)
        result = job.result()
        counts = result[0].data.meas.get_counts()

        total_mag = 0
        total_shots = sum(counts.values())

        for bitstring, count in counts.items():
            val = 0
            for char in bitstring:
                val += 1 if char == '0' else -1
            total_mag += val * count

        return (total_mag / total_shots) / self.model.num_qubits

    def step(self, current_params):
        """Um passo do algoritmo PVQD."""
        def cost_function(next_params_trial):
            # Compute-Uncompute Fidelity
            qc = QuantumCircuit(self.model.num_qubits)

            # 1. Prepara estado no tempo t
            qc.compose(self.ansatz.assign_parameters(current_params), inplace=True)

            # 2. Evolui por dt
            qc.compose(self.trotter_gate, inplace=True)

            # 3. Projeta no inverso do ansatz (t+1)
            qc.compose(self.ansatz.assign_parameters(next_params_trial).inverse(), inplace=True)

            qc.measure_all()
            qc_isa = self.pm.run(qc)

            sampler = Sampler(mode=self.backend)
            job = sampler.run([qc_isa], shots=self.shots)

            # Se for perfeito, voltamos para |00...0>
            counts = job.result()[0].data.meas.get_counts()
            zero_str = "0" * self.model.num_qubits
            fidelity = counts.get(zero_str, 0) / self.shots

            return 1.0 - fidelity

        # --- TRUQUE PARA EVITAR PLATÔ ---
        noise = np.random.normal(0, 0.02, size=len(current_params))
        initial_guess = current_params + noise

        # Rhobeg controla o tamanho do passo inicial do otimizador
        res = minimize(
            cost_function,
            initial_guess,
            method='COBYLA',
            options={'maxiter': 40, 'tol': 0.01, 'rhobeg': 0.1}
        )
        return res.x




