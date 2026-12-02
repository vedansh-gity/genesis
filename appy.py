import random
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="GENESIS | Biological Discovery Lab", page_icon="🌿", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Manrope:wght@400;600;700;800&display=swap');
:root { color-scheme: dark; }
html, body, [class*="css"], [data-testid="stAppViewContainer"] { font-family: Manrope, sans-serif; }
.stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
  background: radial-gradient(circle at 15% 0%, #183c32 0%, #0b1714 44%, #08110f 100%) !important;
  color: #e8f5ee !important;
}
/* Streamlit's top toolbar/header: keep it dark instead of the default light strip. */
[data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"] {
  background: #0a1713 !important;
  color: #e8f5ee !important;
}
[data-testid="stHeader"] { border-bottom: 1px solid #244638 !important; }
[data-testid="stToolbar"] button, [data-testid="stHeader"] button,
[data-testid="stHeader"] svg { color: #dff7e8 !important; fill: #dff7e8 !important; }
[data-testid="stSidebar"] {
  background: linear-gradient(180deg,#10251f,#0a1713) !important;
  border-right: 1px solid #285143;
}
/* Force readable text across markdown, labels, captions and widget descriptions. */
.stApp p, .stApp li, .stApp label, .stApp span, .stApp small,
.stApp [data-testid="stMarkdownContainer"], .stApp [data-testid="stCaptionContainer"],
.stApp [data-testid="stWidgetLabel"], .stApp [data-testid="stMarkdownContainer"] p,
.stApp [data-testid="stMarkdownContainer"] li, .stApp [data-testid="stMarkdownContainer"] strong {
  color: #dceee3 !important;
}
h1,h2,h3,h4,h5,h6 { color:#effff4 !important; }
[data-testid="stCaptionContainer"] { color:#a9c9b6 !important; }
/* Inputs, select boxes, multiselects and number fields. */
div[data-baseweb="select"] > div, div[data-baseweb="input"] > div,
[data-testid="stTextInput"] input, [data-testid="stNumberInput"] input,
[data-testid="stDateInput"] input, [data-testid="stTimeInput"] input,
[data-testid="stTextArea"] textarea {
  background:#122820 !important; color:#effff4 !important;
  border-color:#396c55 !important;
}
input, textarea { color:#effff4 !important; caret-color:#8ce8b6 !important; }
[role="listbox"], [data-baseweb="popover"], [data-baseweb="menu"] {
  background:#10251f !important; color:#effff4 !important;
}
[role="option"], [role="option"] div { color:#e8f5ee !important; }
[role="option"]:hover { background:#214b39 !important; }
/* Tables and dataframe surfaces. */
[data-testid="stDataFrame"], [data-testid="stTable"] {
  background:#10251f !important; color:#e8f5ee !important;
}
[data-testid="stAlert"] { color:#e8f5ee !important; }
.hero{padding:1.35rem 1.6rem;border:1px solid #326b55;border-radius:18px;background:linear-gradient(110deg,rgba(28,78,58,.72),rgba(12,35,28,.82));margin-bottom:1rem}
.kicker{color:#7ee0ad;font:500 .75rem 'DM Mono',monospace;letter-spacing:.16em}
.hero-title{font-size:2.35rem;font-weight:800;color:#f0fff5;margin:.2rem 0}
.hero-sub,.note{color:#b5d4c2 !important}
.metric{background:rgba(20,49,39,.82);border:1px solid #2d5b48;border-radius:14px;padding:14px 16px}
.metric-label{color:#a6cbb5 !important;font:.72rem 'DM Mono',monospace;letter-spacing:.1em}
.metric-value{color:#eafff1 !important;font-size:1.8rem;font-weight:800}
div.stButton>button, div[data-testid="stDownloadButton"] button {
  border-radius:10px;border:1px solid #4c9a75;background:#1d6044;color:#f0fff5 !important;font-weight:700;
}
div.stButton>button:hover, div[data-testid="stDownloadButton"] button:hover {background:#287b55;color:white !important}
div.stButton>button:disabled {background:#233b31 !important;color:#8da99a !important;}
hr{border-color:#285143}
.stTabs [data-baseweb="tab"] { color:#d2e9dc !important; }
</style>
""", unsafe_allow_html=True)

FOOD_LEVELS = {"Scarce": 18, "Normal": 42, "Abundant": 75}
CLIMATE_COST = {"Frozen": 1.45, "Temperate": 1.0, "Tropical": 1.18, "Desert": 1.35}

def organism(oid, x=None, y=None, generation=0, energy=75, speed=None, vision=None):
    return {"id": int(oid), "x": random.uniform(2,98) if x is None else float(x),
            "y": random.uniform(2,98) if y is None else float(y), "energy": float(energy),
            "speed": float(speed if speed is not None else random.uniform(1,3.2)),
            "vision": float(vision if vision is not None else random.uniform(8,22)),
            "generation": int(generation), "age": 0}

def reset():
    st.session_state.organisms = [organism(i) for i in range(1,19)]
    st.session_state.food = [{"x":random.uniform(3,97),"y":random.uniform(3,97),"energy":22.0} for _ in range(48)]
    st.session_state.next_id = 19
    st.session_state.tick = 0
    st.session_state.pop_history = [18]
    st.session_state.food_history = [48]
    st.session_state.paused = False

def tick_once(move_mult, vision_mult, mutation_pct, food_level, climate):
    orgs, food = st.session_state.organisms, st.session_state.food
    babies = []
    for o in orgs:
        o["age"] += 1
        o["energy"] -= .8 * CLIMATE_COST[climate] * move_mult
        if food:
            target = min(food, key=lambda f:(f["x"]-o["x"])**2+(f["y"]-o["y"])**2)
            dx, dy = target["x"]-o["x"], target["y"]-o["y"]
            dist = (dx*dx+dy*dy)**.5
            if dist <= o["vision"]*vision_mult and dist > .01:
                step = min(o["speed"]*move_mult, dist)
                o["x"] += dx/dist*step
                o["y"] += dy/dist*step
            else:
                o["x"] += random.uniform(-.8,.8)*move_mult
                o["y"] += random.uniform(-.8,.8)*move_mult
        else:
            o["x"] += random.uniform(-1,1)*move_mult
            o["y"] += random.uniform(-1,1)*move_mult
        o["x"], o["y"] = max(0,min(100,o["x"])), max(0,min(100,o["y"]))
        for i, f in enumerate(food):
            if (f["x"]-o["x"])**2+(f["y"]-o["y"])**2 <= 3.2**2:
                o["energy"] += f["energy"]
                food.pop(i)
                break
        if o["energy"] >= 125 and len(orgs)+len(babies) < 500:
            o["energy"] *= .52
            child_speed, child_vision = o["speed"], o["vision"]
            if random.random() < mutation_pct/100:
                child_speed = max(.4,min(5,child_speed+random.uniform(-.55,.55)))
            if random.random() < mutation_pct/100:
                child_vision = max(3,min(35,child_vision+random.uniform(-3,3)))
            babies.append(organism(st.session_state.next_id, o["x"]+random.uniform(-2,2),
                                   o["y"]+random.uniform(-2,2), o["generation"]+1,
                                   o["energy"], child_speed, child_vision))
            st.session_state.next_id += 1
    st.session_state.organisms = [o for o in orgs if o["energy"] > 0] + babies
    target_food = FOOD_LEVELS[food_level]
    climate_spawn = .75 if climate=="Desert" else .9 if climate=="Frozen" else 1
    for _ in range(max(0,int((target_food-len(food))*.28*climate_spawn))):
        food.append({"x":random.uniform(2,98),"y":random.uniform(2,98),"energy":22.0})
    st.session_state.tick += 1
    st.session_state.pop_history = (st.session_state.pop_history+[len(st.session_state.organisms)])[-80:]
    st.session_state.food_history = (st.session_state.food_history+[len(food)])[-80:]

if "organisms" not in st.session_state:
    reset()

# Sidebar controls
st.sidebar.markdown("## 🌱 GENESIS")
st.sidebar.caption("BIOLOGICAL DISCOVERY LAB")
page = st.sidebar.radio("Navigation",["Overview","Ecosystem","DNA Laboratory","Research Centre","Knowledge Base"],label_visibility="collapsed")
st.sidebar.divider()
st.sidebar.markdown("### ⚙️ Simulation controls")
movement = st.sidebar.slider("Movement speed",.5,2.5,1.0,.1)
vision = st.sidebar.slider("Vision range multiplier",.5,2.0,1.0,.1)
mutation = st.sidebar.slider("Mutation chance",0,100,15,5,format="%d%%")
food_level = st.sidebar.selectbox("Food availability",list(FOOD_LEVELS),index=1)
climate = st.sidebar.selectbox("Environment climate",list(CLIMATE_COST),index=1)
steps = st.sidebar.slider("Ticks per run",1,10,3)
st.sidebar.divider()
st.sidebar.markdown("### 🔎 Organism filters")
gens = sorted({o["generation"] for o in st.session_state.organisms})
gen_filter = st.sidebar.selectbox("Show generation",["All generations"]+[f"Generation {g}" for g in gens])
min_energy = st.sidebar.slider("Minimum energy",0,150,0,5)
sort_by = st.sidebar.selectbox("Sort organisms by",["Energy: highest first","Energy: lowest first","Newest generation","Fastest first"])
show_orgs = st.sidebar.checkbox("Show organisms",True)
show_food = st.sidebar.checkbox("Show food",True)
if st.sidebar.button("↻ Reset ecosystem",use_container_width=True):
    reset()
    st.rerun()

st.markdown("""<div class="hero"><div class="kicker">FIELD STATION 01 / ARTIFICIAL LIFE SYSTEMS</div>
<div class="hero-title">GENESIS <span style="color:#80e2ac">↗</span></div>
<p class="hero-sub">Observe. Experiment. Discover how simple rules can create complex ecosystems.</p></div>""",unsafe_allow_html=True)

a,b,c = st.columns([1.2,1.2,3])
with a:
    if st.button("⏸ Pause" if not st.session_state.paused else "▶ Resume",use_container_width=True):
        st.session_state.paused = not st.session_state.paused
        st.rerun()
with b:
    if st.button("▶ Run cycle",disabled=st.session_state.paused,use_container_width=True):
        for _ in range(steps):
            tick_once(movement,vision,mutation,food_level,climate)
        st.rerun()
with c:
    status = "PAUSED" if st.session_state.paused else "READY · MANUAL SIMULATION"
    st.markdown(f"<p class='note' style='padding-top:9px'>● {status} &nbsp; | &nbsp; Tick {st.session_state.tick} &nbsp; | &nbsp; Climate: {climate}</p>",unsafe_allow_html=True)

df = pd.DataFrame(st.session_state.organisms)
food_df = pd.DataFrame(st.session_state.food)
if df.empty:
    df = pd.DataFrame(columns=["id","x","y","energy","speed","vision","generation","age"])
if food_df.empty:
    food_df = pd.DataFrame(columns=["x","y","energy"])
filtered = df.copy()
if gen_filter != "All generations" and not filtered.empty:
    filtered = filtered[filtered.generation == int(gen_filter.split()[-1])]
if not filtered.empty:
    filtered = filtered[filtered.energy >= min_energy]
if sort_by == "Energy: highest first": filtered = filtered.sort_values("energy",ascending=False)
elif sort_by == "Energy: lowest first": filtered = filtered.sort_values("energy")
elif sort_by == "Newest generation": filtered = filtered.sort_values("generation",ascending=False)
else: filtered = filtered.sort_values("speed",ascending=False)
pop = len(st.session_state.organisms)
avg_energy = df.energy.mean() if pop else 0
avg_speed = df.speed.mean() if pop else 0

if page == "Overview":
    cols = st.columns(4)
    metrics = [("LIVING ORGANISMS",f"{pop:,}"),("FOOD PARTICLES",f"{len(food_df):,}"),
               ("AVERAGE ENERGY",f"{avg_energy:.1f}"),("SIMULATION TICK",f"{st.session_state.tick:,}")]
    for col,(label,value) in zip(cols,metrics):
        col.markdown(f"<div class='metric'><div class='metric-label'>{label}</div><div class='metric-value'>{value}</div></div>",unsafe_allow_html=True)
    st.write("")
    left,right = st.columns([1.5,1])
    with left:
        st.subheader("🌿 Ecosystem snapshot")
        fig = px.scatter()
        if show_food and not food_df.empty:
            fig.add_scatter(x=food_df.x,y=food_df.y,mode="markers",marker=dict(size=7,color="#d5d98a"),name="Food")
        if show_orgs and not df.empty:
            fig.add_scatter(x=df.x,y=df.y,mode="markers",marker=dict(size=10,color=df.generation,colorscale="Teal",line=dict(width=1,color="#d8ffea")),name="Organisms")
        fig.update_layout(height=390,paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="#10251f",font_color="#d9f2e3",
                          xaxis=dict(range=[0,100],title="X position",gridcolor="#234638"),
                          yaxis=dict(range=[0,100],title="Y position",gridcolor="#234638"),legend=dict(orientation="h",y=1.1))
        st.plotly_chart(fig,use_container_width=True)
    with right:
        st.subheader("🧬 Population pulse")
        hist = pd.DataFrame({"Tick":range(st.session_state.tick-len(st.session_state.pop_history)+1,st.session_state.tick+1),
                             "Organisms":st.session_state.pop_history,"Food":st.session_state.food_history})
        chart = px.line(hist,x="Tick",y=["Organisms","Food"],markers=True)
        chart.update_layout(height=390,paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="#10251f",font_color="#d9f2e3",
                            xaxis=dict(gridcolor="#234638"),yaxis=dict(gridcolor="#234638"),legend_title="")
        st.plotly_chart(chart,use_container_width=True)
    st.info("GENESIS is a rule-based educational simulation, not real biological life or a self-learning AI. Change the controls, run cycles, and observe what happens.")

elif page == "Ecosystem":
    st.subheader("🗺️ Ecosystem explorer")
    st.caption(f"Showing {len(filtered)} of {pop} organisms after applying your filters.")
    if show_orgs and not filtered.empty:
        st.dataframe(filtered[["id","generation","energy","speed","vision","age"]].rename(columns={"id":"ID","generation":"Generation","energy":"Energy","speed":"Speed","vision":"Vision","age":"Age"}),use_container_width=True,hide_index=True)
    elif show_orgs: st.warning("No organisms match the current filters.")
    else: st.info("Organism display is hidden. Turn on 'Show organisms' in the sidebar.")
    fig = px.scatter()
    if show_food and not food_df.empty:
        fig.add_scatter(x=food_df.x,y=food_df.y,mode="markers",marker=dict(size=7,color="#d5d98a"),name="Food")
    if show_orgs and not filtered.empty:
        fig.add_scatter(x=filtered.x,y=filtered.y,mode="markers",marker=dict(size=11,color=filtered.generation,colorscale="Teal"),name="Filtered organisms")
    fig.update_layout(height=470,paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="#10251f",font_color="#d9f2e3",
                      xaxis=dict(range=[0,100],gridcolor="#234638"),yaxis=dict(range=[0,100],gridcolor="#234638"))
    st.plotly_chart(fig,use_container_width=True)

elif page == "DNA Laboratory":
    st.subheader("🧬 DNA laboratory")
    st.caption("Speed and vision are inherited traits that may mutate during reproduction.")
    if pop:
        x,y,z = st.columns(3)
        x.metric("Average speed",f"{avg_speed:.2f}")
        y.metric("Average vision",f"{df.vision.mean():.2f}")
        z.metric("Generations reached",int(df.generation.max()))
        fig = px.scatter(df,x="speed",y="vision",color="generation",size="energy",hover_data=["id","generation"],color_continuous_scale="Teal")
        fig.update_layout(height=420,paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="#10251f",font_color="#d9f2e3")
        st.plotly_chart(fig,use_container_width=True)
        st.dataframe(df[["id","generation","speed","vision","energy"]].round(2),use_container_width=True,hide_index=True)
    else: st.warning("No living organisms. Reset the ecosystem to begin again.")

elif page == "Research Centre":
    st.subheader("🔬 Research centre")
    st.markdown("Compare the population's traits and export your experiment data.")
    x,y,z = st.columns(3)
    x.metric("Population",pop); y.metric("Mean energy",f"{avg_energy:.2f}"); z.metric("Mean speed",f"{avg_speed:.2f}")
    if pop:
        summary = df.groupby("generation").agg(Organisms=("id","count"),Mean_Energy=("energy","mean"),Mean_Speed=("speed","mean"),Mean_Vision=("vision","mean")).reset_index()
        st.dataframe(summary.round(2),use_container_width=True,hide_index=True)
    st.download_button("⬇ Download organism data (CSV)",df.to_csv(index=False).encode(), "genesis_organisms.csv","text/csv")
    st.download_button("⬇ Download food data (CSV)",food_df.to_csv(index=False).encode(), "genesis_food.csv","text/csv")

elif page == "Knowledge Base":
    st.subheader("📚 Knowledge base")
    with st.expander("What is natural selection?",expanded=True):
        st.write("Natural selection happens when inherited differences affect which organisms survive and reproduce. Over generations, some traits may become more common.")
    with st.expander("What is a mutation?"):
        st.write("A mutation is a change in genetic information. In this model, an offspring may receive a slightly changed speed or vision value.")
    with st.expander("What does energy represent?"):
        st.write("Energy is a simplified resource score. Organisms lose energy as they move and gain it by reaching food. Organisms with enough energy can reproduce.")
    with st.expander("What do the filters do?"):
        st.write("Generation and minimum-energy filters change which organisms appear in the Ecosystem page. Sorting changes table order. Show/hide switches control map layers.")
    with st.expander("Is GENESIS real artificial life?"):
        st.write("No. GENESIS is a rule-based educational model. It has no cells, consciousness, real DNA, or independent intelligence.")
    st.success("Experiment: run the ecosystem with scarce food, then abundant food. Compare population size and average traits.")

st.markdown("---")
st.markdown("<p class='note'>GENESIS · Biological Discovery Lab · Educational artificial-life simulation</p>",unsafe_allow_html=True)
