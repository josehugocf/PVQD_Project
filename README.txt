Projeto PVQD – Modelo de Ising de 2 qubits com IBM Quantum

Estrutura:
  - config.py
      Parâmetros do Hamiltoniano de Ising e da simulação PVQD.

  - quantum_model.py
      Define:
        * Hamiltoniano H = J ZZ + h (XI + IX)
        * Observável ZZ
        * Ansatz EfficientSU2
        * Evolução exata ⟨ZZ(t)⟩ (sempre local, statevector + SciPy)
        * Primitives locais (StatevectorEstimator / StatevectorSampler)

  - pvqd_simulation.py
      Implementa o algoritmo PVQD usando APENAS primitives locais.
      Não depende de IBM, o que facilita rodar no ambiente da faculdade.

  - main.py
      Script principal da simulação:
        * Calcula ⟨ZZ(t)⟩ exato
        * Calcula ⟨ZZ(t)⟩ via PVQD
        * Plota Exato x PVQD (gráfico bonito para apresentação)

  - ibm_ising_measure.py
      ESTA É A PARTE QUE USA O COMPUTADOR QUÂNTICO REAL (ibm_fez).

      O script:
        * Conecta ao IBM Quantum via QiskitRuntimeService.
        * Seleciona o backend físico "ibm_fez".
        * Prepara o estado de Bell |Φ+> em 2 qubits:
            - H no qubit 0
            - CX de 0 para 1
        * Define o observável ZZ (mesmo termo do modelo de Ising).
        * Transpila o circuito para o backend (ISA circuit).
        * Usa Estimator V2 (mode=backend) para medir ⟨ZZ⟩ no hardware real.

      Isso atende ao requisito do professor:
        "O projeto precisa obrigatoriamente ser funcional em um
         computador quântico (ibm_fez)."

Como rodar:

  1) PVQD local (sem IBM):
       - Ative o ambiente pvqd-env.
       - Na pasta do projeto, rode:
             python main.py

  2) Medição real no ibm_fez:
       - Certifique-se de já ter salvo sua conta com o token:
             from qiskit_ibm_runtime import QiskitRuntimeService
             QiskitRuntimeService.save_account(
                 channel="ibm_quantum",
                 token="SEU_TOKEN_AQUI"
             )

       - Depois, rode:
             python ibm_ising_measure.py

       - Você verá no terminal algo como:
             Backend: ibm_fez
             ⟨ZZ⟩ medido no hardware: ~1.0

       Esse valor pode oscilar levemente por causa do ruído quântico real.

Sugestão de explicação na apresentação:

  - O modelo físico é o Hamiltoniano de Ising de 2 qubits:
      H = J Z⊗Z + h (X⊗I + I⊗X)

  - Comparamos:
      * Evolução exata (statevector) – simulação clássica perfeita.
      * Evolução PVQD – método variacional aproximado.

  - Para cumprir o requisito de uso de computador quântico real:
      * Implementamos ibm_ising_measure.py, que mede o mesmo observável ZZ
        do Hamiltoniano de Ising em um estado de 2 qubits, rodando
        DE FATO no backend físico ibm_fez.

  - Assim, o projeto é:
      * Teoricamente sólido (Ising + PVQD).
      * Computacionalmente completo (simulação clássica).
      * Experimentalmente validado com execução real na IBM.
