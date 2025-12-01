import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from src.streamlit_equation import computar_solucao
from src.carregar_estuarios import opcoes_disponiveis, carregar_estuario_especifico


def main():
    st.set_page_config(page_title="Modelo de Qualidade da Água", layout="wide")

    st.title("Simulação de Qualidade da Água em Estuários")
    st.markdown(
        """
    Este aplicativo simula a concentração de nitrogênio em um estuário ao longo do tempo, 
    utilizando um modelo 0D (caixa).
    """
    )

    # Sidebar for inputs
    st.sidebar.header("Configurações da Simulação")

    # Estuary selection
    nome_estuario = st.sidebar.selectbox(
        "Selecione o Estuário", options=opcoes_disponiveis()
    )

    # Simulation duration
    dias = st.sidebar.slider(
        "Duração da Simulação (dias)", min_value=1, max_value=365, value=30, step=1
    )

    # Get estuary data for display
    dados = carregar_estuario_especifico(nome_estuario)

    # Display estuary parameters
    # Display estuary parameters in a nice table
    st.subheader("Parâmetros do Estuário")

    # Format values for display
    vol_str = (
        f"{dados['V_m3']:.1e}".replace(".", ",")
        .replace("e+06", " x 10⁶")
        .replace("e+07", " x 10⁷")
    )  # Simple replacement for now, can be more robust

    # A more robust scientific notation formatter might be needed if values vary wildly, but for these two it's okay.
    # Let's try a generic formatter.
    def format_sci(val):
        s = f"{val:.1e}"
        base, exponent = s.split("e")
        return f"{base.replace('.', ',')} × 10^{int(exponent)}"

    df_data = {
        "Parâmetro": ["L", "V", "τ_fw", "k", "C_obs"],
        "Valor": [
            f"{dados['L_kg_ano']:,.0f} kg N/ano".replace(
                ",", "."
            ),  # PT-BR 1000 separator
            format_sci(dados["V_m3"]) + " m³",
            f"{dados['tau_fw_dias']} dias",
            f"{dados['k_dia']} dia⁻¹".replace(".", ","),
            f"{dados['C_obs_mg_L']:.2f} mg N/L".replace(".", ","),
        ],
    }

    df = pd.DataFrame(df_data)
    st.table(df.set_index("Parâmetro"))

    # Run simulation
    try:
        t_dias, concentracao = computar_solucao(dias, nome_estuario)

        # Plot results using Plotly
        st.subheader(
            f"Evolução da Concentração de Nitrogênio - {nome_estuario.replace('_', ' ')}"
        )

        fig = go.Figure()

        # Simulated Concentration Trace
        fig.add_trace(
            go.Scatter(
                x=t_dias,
                y=concentracao,
                mode="lines",
                name="Concentração Simulada",
                line=dict(color="blue", width=3),
            )
        )

        fig.update_layout(
            title="Dinâmica do Nitrogênio",
            xaxis_title="Tempo (dias)",
            yaxis_title="Concentração de Nitrogênio (mg/L)",
            hovermode="x unified",
            template="plotly_white",
            legend=dict(yanchor="top", y=0.99, xanchor="right", x=0.99),
        )

        st.plotly_chart(fig, use_container_width=True)

        # Show raw data option
        if st.checkbox("Mostrar dados brutos"):
            st.write("Tempo (dias):", t_dias)
            st.write("Concentração (mg/L):", concentracao)

    except Exception as e:
        st.error(f"Erro na simulação: {e}")


if __name__ == "__main__":
    main()
