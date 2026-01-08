from qiskit import QuantumCircuit
from qiskit_aer import Aer


# Oracle: U_ω = I - 2|w><w|
# This reflects the state vector about the marked state |w>

def oracle_phase_flip(marked):
    # Number of qubits (n), so N = 2^n
    n = len(marked)

    # Create a unitary-only circuit (no measurements)
    qc = QuantumCircuit(n)

    # Basis change 
    # Map the marked state |w> to |11...1>
    # We do this because multi-controlled-Z naturally acts on |11...1>
    for i, bit in enumerate(marked):
        if bit == "0":
            qc.x(i)  # Flip qubit so that |w> -> |11...1>

    # Phase flip 
    # Implement a multi-controlled Z gate
    # Using the identity: Z = H X H
    qc.h(n - 1)
    qc.mcx(list(range(n - 1)), n - 1)  # multi-controlled X
    qc.h(n - 1)

    # Undo basis change
    # Restore original computational basis
    for i, bit in enumerate(marked):
        if bit == "0":
            qc.x(i)

    # Net effect:
    # |w> -> -|w>
    # all other |x> unchanged
    return qc

# Z_0 = I - 2|0^n><0^n|
# Reflection about the |00...0> state

def z_zero(n):
    qc = QuantumCircuit(n)

    # Map |00...0> -> |11...1>
    qc.x(range(n))

    # Apply phase flip to |11...1>
    qc.h(n - 1)
    qc.mcx(list(range(n - 1)), n - 1)
    qc.h(n - 1)

    # Undo mapping
    qc.x(range(n))

    # Net effect:
    # |0^n> -> -|0^n>
    return qc


# One Grover iteration:
# G = U_s U_ω = (H^⊗n Z_0 H^⊗n) Z_f

# Each Grover iteration G = U_s U_ω consists of two reflections:
# 1. Reflect over |w⟩  → U_ω
# 2. Reflect over |s⟩  → U_s = H^⊗n Z_0 H^⊗n

# Net effect: rotation by 2θ toward |w⟩, where sin(θ) = 1/√N
# Optimal number of steps ~ π/(4θ) ≈ (π/4)*√N

def grover_iteration(n, marked):
    qc = QuantumCircuit(n)

    # First reflection: about the solution |w>
    qc.compose(oracle_phase_flip(marked), inplace=True)

    # Second reflection: about the average state |s>
    # Implemented as H^⊗n Z_0 H^⊗n
    qc.h(range(n))
    qc.compose(z_zero(n), inplace=True)
    qc.h(range(n))

    # Two reflections together = one rotation toward |w>
    return qc

# Number of qubits
n = 4  # Search space size N = 2^n = 16

# Marked (solution) state |w>
marked = "1011"

# Create the full circuit
qc = QuantumCircuit(n)

# Prepare uniform superposition:
# |s> = (1/sqrt(N)) sum_x |x>
qc.h(range(n))

# Optimal number of Grover iterations ≈ (π/4)√N
iterations = int((3.14159 / 4) * (2 ** (n / 2)))

# Apply Grover rotations
for _ in range(iterations):
    qc.compose(grover_iteration(n, marked), inplace=True)

# Measure all qubits
qc.measure_all()


# Execute on simulator
backend = Aer.get_backend("aer_simulator")
job = backend.run(qc, shots=1024)
result = job.result()
counts = result.get_counts()


print(counts)
