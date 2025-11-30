"""
Modelo 0D (caixa) de qualidade da água em um estuário
=====================================================

Equação diferencial ordinária (EDO):

    dC/dt = L/V - (1/tau_fw + k) * C(t)

onde:
    C(t)      = concentração de nitrogênio no estuário [kg/m³]
    L         = carga externa de nitrogênio (upland inputs) [kg/s]
    V         = volume do estuário [m³]
    tau_fw    = tempo de residência da água doce [s]
    k         = coeficiente de remoção interna de 1ª ordem [1/s]
"""

import numpy as np
from scipy.integrate import solve_ivp
import matplotlib.pyplot as plt


# ============================================================
# 1. Definição dos parâmetros físicos do sistema
# ============================================================

# Volume do estuário [m³]
V = 5e7  # exemplo: 50 milhões de m³

# Carga externa total de N [kg/dia] -> vamos converter para [kg/s]
L_dia = 1.0e5  # 100 mil kg/dia (exemplo)
L = L_dia / 86400.0  # [kg/s]

# Tempo de residência da água doce [dias] -> convertemos para [s]
tau_fw_dias = 20.0  # 20 dias (exemplo)
tau_fw = tau_fw_dias * 86400.0  # [s]

# Coeficiente de remoção interna de 1ª ordem [1/dia] -> [1/s]
k_dia = 0.05  # 0.05 d⁻¹ (exemplo)
k = k_dia / 86400.0  # [1/s]


# ============================================================
# 2. Definição da EDO
# ============================================================


def dC_dt(t, C):
    """
    Calcula dC/dt para um dado instante de tempo.

    Parâmetros
    ----------
    t : float
        Tempo [s]. (é obrigatório na assinatura para o solve_ivp,
        mas aqui não usamos diretamente porque o sistema é autônomo)
    C : array-like de tamanho 1
        Concentração atual [kg/m³].

    Retorna
    -------
    dC_dt : list com um elemento
        Derivada dC/dt [kg/m³/s].
    """
    # Força constante de entrada (L/V) [kg/m³/s]
    entrada = L / V

    # Coeficiente total de remoção (flushing + processos internos) [1/s]
    coef_remocao = (1.0 / tau_fw) + k

    # Termo de remoção proporcional à concentração atual [kg/m³/s]
    remocao = coef_remocao * C

    # Equação da EDO
    derivada = entrada - remocao

    # solve_ivp espera que retornemos uma lista/array
    return [derivada]


# ============================================================
# 3. Condição inicial e tempo de simulação
# ============================================================

# Concentração inicial no estuário [kg/m³]
C0 = 0.0  # por exemplo, começando “limpo”

# Vetor de tempo: vamos simular 0 a 200 dias
t_final_dias = 200.0
t_final_seg = t_final_dias * 86400.0

# Pontos nos quais queremos a solução (para plotar)
t_eval = np.linspace(0.0, t_final_seg, 500)


# ============================================================
# 4. Resolução numérica da EDO com solve_ivp
# ============================================================

sol = solve_ivp(
    fun=dC_dt,  # função que define a EDO
    t_span=(0.0, t_final_seg),  # intervalo de tempo [s]
    y0=[C0],  # condição inicial
    t_eval=t_eval,  # pontos de avaliação
    method="RK45",  # método de Runge-Kutta de 4/5ª ordem
)

# Extraindo tempo (em dias) e concentração
t_dias = sol.t / 86400.0
C = sol.y[0]


# ============================================================
# 5. Cálculo da solução de equilíbrio (estado estacionário)
# ============================================================

# Em regime permanente: dC/dt = 0
# 0 = L/V - (1/tau_fw + k) * C_eq
# => C_eq = (L/V) / (1/tau_fw + k)

coef_remocao_total = (1.0 / tau_fw) + k
C_eq = (L / V) / coef_remocao_total


# ============================================================
# 6. Plot dos resultados
# ============================================================

plt.figure(figsize=(8, 4))
plt.plot(t_dias, C, label="C(t) - solução numérica")
plt.axhline(C_eq, linestyle="--", label=f"C_eq = {C_eq:.3e} kg/m³")

plt.xlabel("Tempo [dias]")
plt.ylabel("Concentração de N, C(t) [kg/m³]")
plt.title("Modelo 0D de Nitrogênio em Estuário (EDO)")
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.show()


# ============================================================
# 7. Impressão de alguns resultados numéricos
# ============================================================

print("=== Parâmetros do modelo ===")
print(f"Volume V            = {V:.2e} m³")
print(f"Carga L             = {L_dia:.2e} kg/dia ({L:.2e} kg/s)")
print(f"Tempo residência    = {tau_fw_dias:.1f} dias")
print(f"k (remoção interna) = {k_dia:.3f} d⁻¹")

print("\n=== Resultados ===")
print(f"Concentração inicial C(0)      = {C0:.3e} kg/m³")
print(f"Concentração final C({t_final_dias:.0f} dias) = {C[-1]:.3e} kg/m³")
print(f"Concentração de equilíbrio C_eq = {C_eq:.3e} kg/m³")
