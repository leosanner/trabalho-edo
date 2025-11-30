import numpy as np
from scipy.integrate import solve_ivp

"""
* Modelo 0D (caixa) de qualidade da água em um estuário
=====================================================

! Equação diferencial ordinária (EDO):

    *dC/dt = L/V - (1/tau_fw + k) * C(t)

? onde:
    * C(t)      = concentração de nitrogênio no estuário [kg/m³]
    * L         = carga externa de nitrogênio (upland inputs) [kg/s]
    * V         = volume do estuário [m³]
    * tau_fw    = tempo de residência da água doce [s]
    * k         = coeficiente de remoção interna de 1ª ordem [1/s]
"""

"""
! Unidades Resumidas:
    * C(t)   -> kg/m³
    * L      -> kg/s
    * V      -> m³
    * tau_fw -> s
    * k      -> 1/s
"""

estuarios = {
    "Waquoit_Bay": {
        "L_kg_ano": 40000,  # carga anual de N [kg/ano]
        "L_kg_s": 40000 / (365 * 86400),  # convertido para kg/s
        "V_m3": 5.0e6,  # volume do estuário [m³]
        "tau_fw_dias": 20,  # tempo de residência [dias]
        "tau_fw_s": 20 * 86400,  # convertido para segundos
        "k_dia": 0.05,  # coeficiente de remoção 1ª ordem [1/dia]
        "k_s": 0.05 / 86400,  # convertido para [1/s]
        "C_obs_mg_L": 0.30,  # concentração média observada [mg/L]
    },
    "Paraiba_do_Sul": {
        "L_kg_ano": 65000,  # carga anual de N [kg/ano]
        "L_kg_s": 65000 / (365 * 86400),
        "V_m3": 3.8e7,  # volume estimado [m³]
        "tau_fw_dias": 12,  # tempo de residência [dias]
        "tau_fw_s": 12 * 86400,  # convertido para segundos
        "k_dia": 0.03,  # taxa de remoção [1/dia]
        "k_s": 0.03 / 86400,  # convertido para [1/s]
        "C_obs_mg_L": 0.25,  # concentração média observada [mg/L]
    },
}


def dC_dt(C, L, V, tau_fw, k):
    """
    * Cálculo de dc/dt para o modelo de caixa
    * Estima a variação da concentração por segundo
    """

    entrada = L / V

    coef_remocao = (1 / tau_fw) + k

    remocao = coef_remocao * C

    return entrada - remocao


def computar_solucao(dias, nome_estuario, sub_parts=500):

    dados_estuario = estuarios.get(nome_estuario)

    if not dados_estuario:
        raise ValueError(
            f"Conjunto de dados do estuário {nome_estuario} não encontrado"
        )

    t_final_segundos = dias * 24 * 60 * 60
    intervalo_tempo_s = np.linspace(0, t_final_segundos, sub_parts)

    L = dados_estuario["L_kg_s"]
    V = dados_estuario["V_m3"]
    tau_fw = dados_estuario["tau_fw_s"]
    k = dados_estuario["k_s"]
    C0 = dados_estuario["C_obs_mg_L"]
    C0 = C0 * 1e-3  # conversão para kg/m³

    solucao = solve_ivp(
        fun=lambda t, C: dC_dt(C, L, V, tau_fw, k),  # Função EDO
        t_span=(0.0, t_final_segundos),  # Intervalo de tempo
        y0=[C0],  # Condição incial
        t_eval=intervalo_tempo_s,  # Pontos de interesse para ver a resposta
        method="RK45",
    )

    t_dias = solucao.t / 86400.0

    return t_dias, solucao.y[0] * 1e3
