import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

# -------------------------------------
# CONFIG
# -------------------------------------
st.set_page_config(page_title="🦠 Bacteria Studio", layout="wide")

st.title("🦠 Bacteria Studio")
st.markdown("Explore bacterial growth, diversity, and health impact interactively.")

# Sidebar Controls
st.sidebar.header("⚙️ Controls")

# Tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["📈 Growth Simulator", "🔬 Bacteria Types", "❤️ Health Impact", "🟦 Colony Simulation", "📘 About / Tutorial"]
)


# -------------------------------------
# Tab 1 – Growth Simulator
# -------------------------------------
with tab1:
    st.subheader("📈 Bacterial Growth Over Time")

    r = st.sidebar.slider("Growth Rate (r)", 0.1, 1.0, 0.3)
    K = st.sidebar.slider("Carrying Capacity (K)", 100, 5000, 1000)
    N0 = st.sidebar.slider("Initial Bacteria (N0)", 1, 50, 5)
    time = np.linspace(0, 50, 200)

    bacteria = K / (1 + ((K - N0) / N0) * np.exp(-r * time))

    fig, ax = plt.subplots()
    ax.plot(time, bacteria, color="red", label="Bacteria")
    ax.set_xlabel("Time (days)")
    ax.set_ylabel("Bacterial Count")
    ax.set_title("Bacterial Growth Curve")
    ax.legend()
    st.pyplot(fig)

# -------------------------------------
# Tab 2 – Bacteria Types
# -------------------------------------
with tab2:
    st.subheader("🔬 Major Bacterial Types")

    bacteria_types = ["Cocci (spherical)", "Bacilli (rod-shaped)", "Spirilla (spiral)", "Vibrios (comma-shaped)", "Filamentous"]
    counts = [30, 40, 15, 10, 5]

    fig2, ax2 = plt.subplots()
    ax2.pie(counts, labels=bacteria_types, autopct='%1.1f%%', startangle=140)
    ax2.set_title("Bacterial Shapes Distribution (Demo)")
    st.pyplot(fig2)

# -------------------------------------
# Tab 3 – Health Impact
# -------------------------------------
with tab3:
    st.subheader("❤️ Infection vs. Health")

    immune_strength = st.sidebar.slider("Immune Strength", 0.0, 0.1, 0.04)
    antibiotic_effect = st.sidebar.slider("Antibiotic Effect", 0.0, 0.1, 0.02)

    time = np.linspace(0, 50, 200)
    bacteria = K / (1 + ((K - N0) / N0) * np.exp(-r * time))
    bacteria = bacteria * np.exp(-(immune_strength + antibiotic_effect) * time)
    health = 100 - (bacteria / max(bacteria) * 80)

    fig3, ax3 = plt.subplots()
    ax3.plot(time, bacteria, label="Bacterial Load", color="red")
    ax3.plot(time, health, label="Health (%)", color="green")
    ax3.set_xlabel("Time (days)")
    ax3.set_ylabel("Level")
    ax3.set_title("Bacteria vs Health")
    ax3.legend()
    st.pyplot(fig3)

# -------------------------------------
# Tab 4 – Colony Simulation (Battle + Health + Stats)
# -------------------------------------
with tab4:
    st.subheader("🦠 Bacteria vs 🛡️ Immune Cells – Battle Mode")

    grid_size = st.sidebar.slider("Grid Size", 10, 50, 20)
    steps = st.sidebar.slider("Steps of Simulation", 1, 50, 20)
    prob_growth = st.sidebar.slider("Bacteria Growth Probability", 0.0, 1.0, 0.3)
    immune_count = st.sidebar.slider("Number of Immune Cells", 1, 50, 5)

    grid = np.zeros((grid_size, grid_size))  # 0 = empty, 1 = bacteria, 2 = immune
    grid[grid_size // 2, grid_size // 2] = 1  # bacteria seed

    for _ in range(immune_count):
        x, y = np.random.randint(0, grid_size, size=2)
        grid[x, y] = 2

    health = 100
    total_bacteria_spawned = 1
    total_bacteria_killed = 0
    steps_survived = 0

    placeholder = st.empty()

    for step in range(steps):
        steps_survived += 1
        new_grid = grid.copy()

        # --- Bacteria spread ---
        for i in range(grid_size):
            for j in range(grid_size):
                if grid[i, j] == 1:
                    for x in [-1, 0, 1]:
                        for y in [-1, 0, 1]:
                            if 0 <= i+x < grid_size and 0 <= j+y < grid_size:
                                if new_grid[i+x, j+y] == 0 and np.random.rand() < prob_growth:
                                    new_grid[i+x, j+y] = 1
                                    total_bacteria_spawned += 1

        # --- Immune move/fight ---
        immune_positions = np.argwhere(grid == 2)
        for pos in immune_positions:
            i, j = pos
            dx, dy = np.random.choice([-1, 0, 1]), np.random.choice([-1, 0, 1])
            ni, nj = i + dx, j + dy
            if 0 <= ni < grid_size and 0 <= nj < grid_size:
                if new_grid[ni, nj] == 1:
                    new_grid[ni, nj] = 2
                    total_bacteria_killed += 1
                elif new_grid[ni, nj] == 0:
                    new_grid[ni, nj] = 2
                    new_grid[i, j] = 0

        grid = new_grid

        # --- Health ---
        bacteria_count = np.sum(grid == 1)
        if bacteria_count > (grid_size * grid_size) * 0.2:
            health -= 2
        elif bacteria_count > 0:
            health -= 1
        else:
            health += 1
        health = max(0, min(100, health))

        # --- Draw ---
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(5, 7), gridspec_kw={'height_ratios':[1,4]})
        ax1.barh([0], [health], color="green" if health > 50 else "orange" if health > 20 else "red")
        ax1.set_xlim(0, 100)
        ax1.set_yticks([])
        ax1.set_title(f"Health: {health}%")

        cmap = plt.cm.colors.ListedColormap(["white", "red", "blue"])
        ax2.imshow(grid, cmap=cmap, interpolation="nearest")
        ax2.set_title(f"Bacteria (red) vs Immune Cells (blue) – Step {step+1}")
        ax2.axis("off")

        placeholder.pyplot(fig)
        plt.close(fig)

        if health == 0:
            break

    # --- Outcome ---
    bacteria_count = np.sum(grid == 1)
    if health <= 0:
        outcome = "❌ Infection wins! The bacteria overwhelmed the system."
    elif health == 100 and bacteria_count == 0:
        outcome = "✅ Immune system wins! All bacteria eliminated."
    else:
        outcome = "⚖️ Battle ongoing… Neither side fully won yet."

    # --- Stats ---
    st.markdown("## 📊 Battle Statistics")
    st.write(f"⏱ Steps Survived: **{steps_survived}**")
    st.write(f"🦠 Total Bacteria Spawned: **{total_bacteria_spawned}**")
    st.write(f"💀 Total Bacteria Killed by Immune Cells: **{total_bacteria_killed}**")
    st.write(f"❤️ Final Health: **{health}%**")
    st.info(outcome)


# -------------------------------------
# Tab 5 – About / Tutorial (with images + text)
# -------------------------------------
with tab5:
    st.subheader("📘 About Bacteria Studio")

    st.markdown("Welcome to **Bacteria Studio** — an interactive app that helps you learn about bacteria, their growth, shapes, and how they affect health.")

    st.markdown("### 🔬 Shapes of Bacteria")

    col1, col2 = st.columns(2)

    with col1:
        st.image("https://upload.wikimedia.org/wikipedia/commons/2/2b/Staphylococcus_aureus_%28AB00239%29.jpg", caption="Cocci (spherical)")
        st.image("https://upload.wikimedia.org/wikipedia/commons/3/3c/EscherichiaColi_NIAID.jpg", caption="Bacilli (rod-shaped)")
        st.image("https://upload.wikimedia.org/wikipedia/commons/1/1b/Spirillum_volutans.jpg", caption="Spirilla (spiral)")

    with col2:
        st.image("https://upload.wikimedia.org/wikipedia/commons/7/7e/Vibrio_cholerae.jpg", caption="Vibrios (comma-shaped)")
        st.image("https://upload.wikimedia.org/wikipedia/commons/c/c3/Actinomyces_israelii_01.png", caption="Filamentous (thread-like)")

    st.markdown("""
    ---
    ### ✅ Good vs ❌ Bad Bacteria
    - Good bacteria: help digestion, immunity, vitamin production.  
    - Harmful bacteria: cause diseases like pneumonia, TB, cholera.  

    ---
    ### 🎓 Classroom Activities
    - Compare **growth curves** with real biology lessons.  
    - Match the **bacterial types chart** with these microscope images.  
    - Use **Colony Simulation** to discuss immune defense.  

    ---
    ⚠️ This app is for **education only** — not medical advice.
    """)
