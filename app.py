
import streamlit as st
import networkx as nx
import folium
import requests
import math

from streamlit_folium import st_folium


# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Java Route | Graph Theory",
    page_icon="🌏",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# 2. COLORS AND FONTS
# ==========================================

NAVY = "#142B45"
TEAL = "#168C8C"
SKY = "#8ECAE6"
BEIGE = "#F5F0E6"
WHITE = "#FFFFFF"


# ==========================================
# 3. CUSTOM CSS
# ==========================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', sans-serif !important;
}

h1, h2, h3 {
    font-family: 'Playfair Display', serif !important;
    color: #142B45;
}

.stApp {
    background-color: #F5F0E6;
}

section[data-testid="stSidebar"] {
    background-color: #142B45;
}

section[data-testid="stSidebar"] * {
    color: white;
}

.stButton > button {
    background-color: #168C8C;
    color: white;
    border: none;
    border-radius: 12px;
    padding: 10px 22px;
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-weight: 600;
}

.stButton > button:hover {
    background-color: #116F70;
    color: white;
    border: none;
}

.hero {
    background: linear-gradient(120deg, #142B45, #116F80);
    padding: 45px;
    border-radius: 22px;
    color: white;
    margin-bottom: 25px;
}

.hero h1 {
    color: white !important;
    font-size: 43px;
    line-height: 1.2;
}

.hero p {
    color: #E5F3F5;
    font-size: 16px;
}

.section-title {
    font-family: 'Playfair Display', serif;
    font-size: 29px;
    color: #142B45;
    margin-top: 25px;
    margin-bottom: 15px;
}

.info-card {
    background: white;
    padding: 23px;
    border-radius: 17px;
    border: 1px solid #E4DED3;
    min-height: 125px;
}

.info-card h3 {
    font-size: 17px;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    color: #526477;
    margin-bottom: 8px;
}

.info-card h2 {
    font-family: 'Playfair Display', serif !important;
    color: #142B45;
    font-size: 30px;
    margin: 0;
}

.member-card {
    background: white;
    padding: 25px;
    border-radius: 18px;
    border: 1px solid #E4DED3;
    text-align: center;
    min-height: 250px;
}

.member-card h3 {
    font-family: 'Playfair Display', serif !important;
    color: #142B45;
}

.small-text {
    color: #68798A;
    font-size: 13px;
}

.footer {
    text-align: center;
    color: #788696;
    padding: 30px;
    font-size: 12px;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# 4. JAVA CITIES AND COORDINATES
# ==========================================

cities = {
    "Jakarta": (-6.2088, 106.8456),
    "Bogor": (-6.5971, 106.8060),
    "Bandung": (-6.9175, 107.6191),
    "Cirebon": (-6.7320, 108.5523),
    "Semarang": (-6.9667, 110.4167),
    "Yogyakarta": (-7.7956, 110.3695),
    "Surakarta": (-7.5755, 110.8243),
    "Madiun": (-7.6298, 111.5239),
    "Surabaya": (-7.2575, 112.7521),
    "Malang": (-7.9666, 112.6326),
    "Jember": (-8.1724, 113.7000),
    "Banyuwangi": (-8.2191, 114.3691),
    "Tegal": (-6.8694, 109.1402),
    "Pekalongan": (-6.8898, 109.6753),
    "Purwokerto": (-7.4243, 109.2396),
    "Kebumen": (-7.6681, 109.6522),
    "Magelang": (-7.4797, 110.2177),
    "Kediri": (-7.8480, 112.0178),
    "Pasuruan": (-7.6453, 112.9075),
    "Probolinggo": (-7.7543, 113.2159)
}


# ==========================================
# 5. ROUTE FUNCTION
# ==========================================

@st.cache_data(ttl=900)
def get_route(start, end):
    """Get a driving route from the public OSRM routing service."""
    start_lat, start_lon = start
    end_lat, end_lon = end

    url = (
        "https://router.project-osrm.org/route/v1/driving/"
        f"{start_lon},{start_lat};{end_lon},{end_lat}"
        "?overview=full&geometries=geojson&steps=false"
    )

    try:
        response = requests.get(
            url,
            headers={"User-Agent": "JavaRouteStudentProject/1.0"},
            timeout=25
        )
        response.raise_for_status()
        data = response.json()

        if data.get("code") != "Ok" or not data.get("routes"):
            return {"status": "NO_ROUTE"}

        route = data["routes"][0]
        coordinates = [
            [point[1], point[0]]
            for point in route["geometry"]["coordinates"]
        ]

        return {
            "status": "OK",
            "coordinates": coordinates,
            "distance": route["distance"] / 1000,
            "duration": route["duration"] / 60,
        }

    except requests.RequestException as error:
        return {"status": "CONNECTION_ERROR", "message": str(error)}
    except (KeyError, IndexError, TypeError, ValueError) as error:
        return {"status": "DATA_ERROR", "message": str(error)}


# ==========================================
# 6. SIDEBAR NAVIGATION
# ==========================================

st.sidebar.markdown(
    "<h2 style='color:white;'>🌏 Java Route</h2>",
    unsafe_allow_html=True
)

st.sidebar.markdown(
    "<p style='color:#B8DDE5;'>Graph Theory Project</p>",
    unsafe_allow_html=True
)

menu = st.sidebar.radio(
    "NAVIGATION",
    [
        "Home",
        "Team Profiles",
        "Graph Matrix",
        "Java Route Finder"
    ]
)

st.sidebar.markdown("---")

st.sidebar.markdown(
    "<p style='font-size:12px;color:#B8DDE5;'>"
    "Explore · Plan · Travel<br>"
    "Graph Theory Application"
    "</p>",
    unsafe_allow_html=True
)


# ==========================================
# 7. HOME / DASHBOARD
# ==========================================

if menu == "Home":

    st.markdown("""
    <div class="hero">
        <p style="letter-spacing:4px;font-size:12px;">
            EXPLORE · PLAN · TRAVEL
        </p>
        <h1>Discover the Best Route<br>Across Java</h1>
        <p>
            With Graph Theory, explore the network,
            find the shortest path, and travel smarter.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="section-title">Project Overview</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(f"""
        <div class="info-card">
            <h3>City Locations</h3>
            <h2>{len(cities)}</h2>
            <p class="small-text">Cities across Java Island</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="info-card">
            <h3>Core Concept</h3>
            <h2>Graph</h2>
            <p class="small-text">Nodes and edges</p>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class="info-card">
            <h3>Route System</h3>
            <h2>Google Maps</h2>
            <p class="small-text">Distance and travel time</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown(
        '<div class="section-title">About This Project</div>',
        unsafe_allow_html=True
    )

    st.write("""
    Java Route is an interactive application based on
    Discrete Mathematics and Graph Theory.

    This project represents cities as vertices and connections
    between cities as edges. It demonstrates how graph concepts
    can be used to understand networks and shortest paths.
    """)

    st.info(
        "Explore the navigation menu to discover the project features."
    )


# ==========================================
# 8. TEAM PROFILES
# ==========================================

elif menu == "Team Profiles":

    st.markdown(
        '<div class="section-title">Meet Our Team</div>',
        unsafe_allow_html=True
    )

    st.write(
        "The people behind this Graph Theory project."
    )

    # EDIT YOUR TEAM INFORMATION HERE

    members = [
        {
            "name": "Muh Fauzi Fathurrahim Hubu",
            "role": "Project Leader",
            "description": "Responsible for project planning and development.",
            "photo": "assets/anggota1.jpg"
        },
        {
            "name": "Jacqualin Naftaly Belicia",
            "role": "Research & Analysis",
            "description": "Responsible for research and graph analysis.",
            "photo": "assets/anggota2.jpg"
        },
        {
            "name": "Fidela Magda Noreen",
            "role": "UI & Documentation",
            "description": "Responsible for interface design and documentation.",
            "photo": "assets/anggota3.jpg"
        }
    ]

   
    cols = st.columns(3)

    for index, member in enumerate(members):

        with cols[index]:

            with st.container(border=True):

                try:
                    st.image(
                        member["photo"],
                        width=200
                    )
                except Exception:
                    st.markdown("👤")

                st.markdown(
                    f"<h3>{member['name']}</h3>",
                    unsafe_allow_html=True
                )

                st.markdown(
                    f"<p style='color:#168C8C;font-weight:700;'>"
                    f"{member['role']}</p>",
                    unsafe_allow_html=True
                )

            st.write(member["description"])

            st.markdown('</div>', unsafe_allow_html=True)


# ==========================================
# 9. GRAPH MATRIX
# ==========================================

elif menu == "Graph Matrix":

    st.markdown(
        '<div class="section-title">Graph Matrix</div>',
        unsafe_allow_html=True
    )

    st.write(
        "Explore graph structures, vertices, edges, and adjacency matrices."
    )

    graph_type = st.selectbox(
        "Choose Graph Type",
        ["Complete Graph", "Path Graph", "Cycle Graph"]
    )

    number = st.slider(
        "Number of Vertices",
        min_value=3,
        max_value=10,
        value=5
    )

    nodes = list(range(1, number + 1))

    if graph_type == "Complete Graph":
        G = nx.complete_graph(nodes)

    elif graph_type == "Path Graph":
        G = nx.path_graph(nodes)

    else:
        G = nx.cycle_graph(nodes)

    st.markdown("### Graph Visualization")

    positions = nx.spring_layout(G, seed=42)

    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(9, 5))

    nx.draw_networkx(
        G,
        positions,
        ax=ax,
        node_color=SKY,
        edge_color=TEAL,
        node_size=1300,
        font_size=12,
        font_weight="bold",
        font_color=NAVY,
        width=2
    )

    ax.set_facecolor(BEIGE)
    fig.patch.set_facecolor(BEIGE)
    ax.axis("off")

    st.pyplot(fig)
    plt.close(fig)

    st.markdown("### Adjacency Matrix")

    matrix = nx.to_numpy_array(
        G,
        nodelist=nodes,
        dtype=int
    )

    st.dataframe(
        matrix,
        use_container_width=True
    )

    st.markdown("### Vertex Degrees")

    degree_data = {
        "Vertex": nodes,
        "Degree": [G.degree(node) for node in nodes]
    }

    st.dataframe(
        degree_data,
        use_container_width=True
    )

    st.markdown("### Graph Information")

    c1, c2, c3 = st.columns(3)

    c1.metric("Vertices", G.number_of_nodes())
    c2.metric("Edges", G.number_of_edges())
    c3.metric("Graph Type", graph_type)


# ==========================================
# 10. JAVA ROUTE FINDER
# ==========================================

elif menu == "Java Route Finder":

    st.markdown("""
    <div class="hero">
        <p style="letter-spacing:3px;font-size:12px;">
            JAVA ISLAND NETWORK
        </p>
        <h1>Find Your Best Route</h1>
        <p>
            Select your destination and explore the road connection.
        </p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    city_names = list(cities.keys())

    with col1:
        start_city = st.selectbox(
            "Starting Point",
            city_names,
            index=0
        )

    with col2:
        end_city = st.selectbox(
            "Destination",
            city_names,
            index=8
        )

    transport = st.selectbox(
        "Transportation",
        [
            "Private Car",
            "Intercity Bus",
            "TransJakarta",
            "MRT Jakarta",
            "LRT Jakarta",
            "LRT Jabodebek"
        ]
    )

    # Keep the last calculation across Streamlit reruns (for example,
    # when the Folium map is loaded or interacted with).
    if "java_route_result" not in st.session_state:
        st.session_state.java_route_result = None
    if "java_route_selection" not in st.session_state:
        st.session_state.java_route_selection = None

    if start_city == end_city:
        st.warning("Please select two different cities.")
        st.session_state.java_route_result = None
        st.session_state.java_route_selection = None

    elif st.button("Calculate Route", key="calculate_java_route"):
        st.session_state.java_route_selection = (start_city, end_city, transport)

        if transport != "Private Car":
            st.session_state.java_route_result = {
                "status": "NO_TRANSPORT",
                "transport": transport
            }
        else:
            with st.spinner("Calculating driving route..."):
                result = get_route(cities[start_city], cities[end_city])
            st.session_state.java_route_result = result

    # Show the saved result outside the button block so it remains visible
    # after Streamlit reruns the script.
    current_selection = (start_city, end_city, transport)
    saved_result = st.session_state.java_route_result

    if (
        saved_result is not None
        and st.session_state.java_route_selection == current_selection
    ):
        if saved_result["status"] == "NO_TRANSPORT":
            st.warning(
                f"No Transportation: OSRM public routing supports road "
                f"driving routes only. A verified {transport} route is not "
                f"available in this project."
            )
            st.info(
                "Distance and travel time are not displayed because a "
                "verified route for this transportation mode is unavailable."
            )

        elif saved_result["status"] == "NO_ROUTE":
            st.warning(
                f"No Transportation: OSRM could not find a driving "
                f"route from {start_city} to {end_city}."
            )

        elif saved_result["status"] != "OK":
            st.error(
                "Unable to retrieve the route. "
                f"Details: {saved_result.get('message', saved_result['status'])}"
            )

        else:
            route_coordinates = saved_result["coordinates"]
            distance = saved_result["distance"]
            duration = saved_result["duration"]

            st.success("Driving route calculated successfully!")

            c1, c2, c3 = st.columns(3)
            c1.metric("Distance", f"{distance:.2f} km")

            hours = int(duration // 60)
            minutes = int(round(duration % 60))
            if minutes == 60:
                hours += 1
                minutes = 0
            duration_label = (
                f"{hours} hr {minutes} min" if hours
                else f"{minutes} min"
            )
            c2.metric("Estimated Duration", duration_label)
            c3.metric("Transportation", "Private Car")

            google_maps_url = (
                "https://www.google.com/maps/dir/?api=1"
                f"&origin={requests.utils.quote(start_city + ', Indonesia')}"
                f"&destination={requests.utils.quote(end_city + ', Indonesia')}"
                "&travelmode=driving"
            )
            st.markdown(
                f"[Open this route in Google Maps]({google_maps_url})"
            )

            st.markdown("### Route Map")
            java_map = folium.Map(
                location=[-7.3, 110.0],
                zoom_start=7,
                tiles="OpenStreetMap"
            )

            for city, coordinates in cities.items():
                folium.CircleMarker(
                    location=coordinates,
                    radius=5,
                    color=TEAL,
                    fill=True,
                    fill_color=TEAL,
                    fill_opacity=0.8,
                    tooltip=city
                ).add_to(java_map)

            folium.Marker(
                cities[start_city],
                tooltip=f"Start: {start_city}",
                icon=folium.Icon(color="green", icon="play")
            ).add_to(java_map)

            folium.Marker(
                cities[end_city],
                tooltip=f"Destination: {end_city}",
                icon=folium.Icon(color="red", icon="flag")
            ).add_to(java_map)

            folium.PolyLine(
                route_coordinates,
                color=TEAL,
                weight=5,
                opacity=0.9,
                tooltip="OSRM driving route"
            ).add_to(java_map)

            java_map.fit_bounds(route_coordinates)
            st_folium(
                java_map,
                key="java_route_map",
                use_container_width=True,
                height=550
            )

            st.caption(
                "Driving distance and estimated duration are provided "
                "by the public OSRM routing service. Actual travel "
                "conditions may change. Public OSRM service is provided "
                "for demonstration and limited use."
            )



# ==========================================
# 11. FOOTER
# ==========================================

st.markdown("""
<div class="footer">
    <hr>
    <p>JAVA ROUTE · GRAPH THEORY PROJECT</p>
    <p>Explore · Plan · Travel</p>
</div>
""", unsafe_allow_html=True)