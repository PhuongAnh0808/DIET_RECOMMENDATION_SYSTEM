import streamlit as st
import base64

st.set_page_config(
    page_title="Hello",
    page_icon="👋",
)

def local_css(file_name):
    with open(file_name) as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

local_css("assets/style.css")

st.sidebar.success("Select a recommendation app.")

def get_base64_image(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode()

img_base64 = get_base64_image("assets/hello.jpg")

st.markdown(f"""
<div class="hero-container">
<div class="hero-text">
<h1>Welcome to <span class="brand">Diet Recommendation System</span></h1>
<p class="sub">Personalized Meal Planning and Smart Nutrition Insights</p>

<ul class="features">
<li>Science-based meal recommendations</li>
<li>Personalized daily nutrition planning</li>
<li>Automatic calorie balance control</li>
</ul>

</div>

<div class="hero-image">
<img src="data:image/jpeg;base64,{img_base64}" alt="Healthy Meal">
</div>
</div>
""", unsafe_allow_html=True)

if st.button("Start Your Nutrition Journey", key="go_diet"):
    st.switch_page("pages/1_Diet_Recommendation.py")