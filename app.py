import numpy as np
import matplotlib.pyplot as plt
import streamlit as st
import sympy as sp

from analyzer import analyze, circuit_to_text, x, theta

st.set_page_config(
    page_title="Quantum Circuit Analyzer",
    page_icon="⚛️",
    layout="wide",
)


@st.cache_resource(show_spinner="Analyzing circuit...")
def cached_analyze(text: str):
    # Streamlit reruns this whole script on every widget change (including the
    # theta slider), so cache the slow symbolic analysis by circuit text.
    return analyze(text)


st.title("⚛️ Quantum Circuit Analyzer")
st.caption(
    "Explore Fourier expressivity and simple gate redundancy "
    "in one-qubit data-reuploading circuits."
)

with st.sidebar:
    st.header("Try an example")
    example = st.selectbox(
        "Example circuit",
        [
            "RY(x)",
            "RY(x) -> RY(theta)",
            "RY(x) -> RZ(theta) -> RY(x)",
            "RY(x) -> RX(theta) -> RY(x)",
        ],
    )

    theta_value = st.slider(
        "theta value for plotting",
        min_value=-3.14,
        max_value=3.14,
        value=1.0,
        step=0.05,
    )

st.subheader("1. Enter a circuit")

circuit_text = st.text_input(
    "Supported gates: RX(x), RY(x), RZ(x), RX(theta), RY(theta), RZ(theta)",
    value=example,
)

try:
    result = cached_analyze(circuit_text)

    left, right = st.columns(2)

    with left:
        st.subheader("2. Symbolic output")
        st.markdown("The circuit's measured output is:")
        st.latex(r"\langle Z\rangle = " + sp.latex(result.expectation))

        st.markdown("**Accessible Fourier frequencies:**")
        st.code(str(result.frequencies))

    with right:
        st.subheader("3. Redundancy analysis")
        st.metric("Original gates", result.original_gate_count)
        st.metric("Simplified gates", result.simplified_gate_count)

        st.markdown("**Simplified circuit:**")
        st.code(circuit_to_text(result.simplified_gates))

        for note in result.notes:
            st.info(note)

    st.subheader("4. Visualize the circuit's function")

    xs = np.linspace(-np.pi, np.pi, 500)
    fn = sp.lambdify((x, theta), result.expectation, "numpy")
    ys = fn(xs, theta_value)

    if np.isscalar(ys):
        ys = np.full_like(xs, float(ys))

    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(xs, ys)
    ax.set_xlabel("input x")
    ax.set_ylabel("<Z>")
    ax.set_title(f"Circuit output at theta = {theta_value:.2f}")
    ax.grid(True, alpha=0.25)
    st.pyplot(fig)
    plt.close(fig)

    st.subheader("5. Interpretation")
    if any(abs(k) >= 2 for k in result.frequencies):
        st.success(
            "This circuit can generate a higher harmonic in x, "
            "so it can represent more rapidly varying input-dependent behaviour."
        )
    else:
        st.write(
            "This circuit contains only low-order input frequencies. "
            "Adding gates does not necessarily add a new harmonic."
        )

    st.caption(
        "MVP scope: one qubit, one input variable, Z measurement, "
        "and simple adjacent same-axis simplification."
    )

except ValueError as exc:
    st.error(str(exc))
except Exception as exc:
    st.error(f"Analysis failed: {exc}")
