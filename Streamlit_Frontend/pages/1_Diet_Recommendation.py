import streamlit as st
import pandas as pd
from Generate_Recommendations import Generator
from random import uniform as rnd
from ImageFinder.ImageFinder import get_images_links as find_image
from streamlit_echarts import st_echarts

st.set_page_config(page_title="Automatic Diet Recommendation", layout="wide", initial_sidebar_state="expanded")

def local_css(file_name):
    import pathlib
    css_path = pathlib.Path(__file__).parent / file_name
    with open(css_path) as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# CSS chính
local_css("../assets/style.css")

st.markdown("""
<style>

.input-card {
    background: #ffffff;
    border-radius: 16px;
    padding: 22px;
    margin-top: 10px;
    border: 1px solid #e5e5e5;
}

.input-label {
    font-weight: 600;
    margin-bottom: 6px;
    font-size: 15px;
}

.gender-btn, .goal-btn {
    border-radius: 10px;
    padding: 8px 18px;
    font-weight: 600;
    border: 2px solid #d9d9d9;
    cursor: pointer;
    margin-right: 6px;
}

.gender-btn-active {
    background: #E74C3C;
    color: white !important;
    border-color: #E74C3C !important;
}

.goal-btn-active {
    background: #3498DB;
    color: white !important;
    border-color: #3498DB !important;
}

</style>
""", unsafe_allow_html=True)

if "current_page" in st.session_state and st.session_state["current_page"] != "diet":
    st.session_state["current_page"] = "diet"

nutritions_values = [
    'Calories','FatContent','SaturatedFatContent','CholesterolContent',
    'SodiumContent','CarbohydrateContent','FiberContent','SugarContent','ProteinContent'
]

# Streamlit states initialization
if 'person' not in st.session_state:
    st.session_state.generated = False
    st.session_state.recommendations = None
    st.session_state.person = None
    st.session_state.weight_loss_option = None

class Person:
    # FIX: heigfht -> height
    def __init__(self, age, height, weight, gender, activity, meals_calories_perc, weight_loss):
        self.age = age
        self.height = height
        self.weight = weight
        self.gender = gender
        self.activity = activity
        self.meals_calories_perc = meals_calories_perc
        self.weight_loss = weight_loss

    def calculate_bmi(self):
        bmi = round(self.weight / ((self.height / 100) ** 2), 2)
        return bmi

    def display_result(self):
        bmi = self.calculate_bmi()
        bmi_string = f'{bmi} kg/m²'
        if bmi < 18.5:
            category = 'Underweight'
            color = 'Red'
        elif 18.5 <= bmi < 25:
            category = 'Normal'
            color = 'Green'
        elif 25 <= bmi < 30:
            category = 'Overweight'
            color = 'Yellow'
        else:
            category = 'Obesity'
            color = 'Red'
        return bmi_string, category, color

    def calculate_bmr(self):
        if self.gender == 'Male':
            bmr = 10 * self.weight + 6.25 * self.height - 5 * self.age + 5
        else:
            bmr = 10 * self.weight + 6.25 * self.height - 5 * self.age - 161
        return bmr

    def calories_calculator(self):
        activites = [
            'Little/no exercise', 'Light exercise',
            'Moderate exercise (3-5 days/wk)', 'Very active (6-7 days/wk)',
            'Extra active (very active & physical job)'
        ]
        weights = [1.2, 1.375, 1.55, 1.725, 1.9]
        weight = weights[activites.index(self.activity)]
        maintain_calories = self.calculate_bmr() * weight
        return maintain_calories

    def generate_recommendations(self):
        total_calories = self.weight_loss * self.calories_calculator()
        recommendations = []
        for meal in self.meals_calories_perc:
            meal_calories = self.meals_calories_perc[meal] * total_calories
            # FIX: 'launch' -> 'lunch'
            if meal == 'breakfast':
                recommended_nutrition = [meal_calories, rnd(10,30), rnd(0,4), rnd(0,30), rnd(0,400), rnd(40,75), rnd(4,10), rnd(0,10), rnd(30,100)]
            elif meal == 'lunch':
                recommended_nutrition = [meal_calories, rnd(20,40), rnd(0,4), rnd(0,30), rnd(0,400), rnd(40,75), rnd(4,20), rnd(0,10), rnd(50,175)]
            elif meal == 'dinner':
                recommended_nutrition = [meal_calories, rnd(20,40), rnd(0,4), rnd(0,30), rnd(0,400), rnd(40,75), rnd(4,20), rnd(0,10), rnd(50,175)]
            else:
                recommended_nutrition = [meal_calories, rnd(10,30), rnd(0,4), rnd(0,30), rnd(0,400), rnd(40,75), rnd(4,10), rnd(0,10), rnd(30,100)]
            generator = Generator(recommended_nutrition)
            recommended_recipes = generator.generate().json()['output']
            recommendations.append(recommended_recipes)
        for recommendation in recommendations:
            for recipe in recommendation:
                recipe['image_link'] = find_image(recipe['Name'])
        return recommendations

class Display:
    def __init__(self):
        self.plans = ["Maintain weight","Mild weight loss","Weight loss","Extreme weight loss"]
        self.weights = [1, 0.9, 0.8, 0.6]
        self.losses = ['-0 kg/week','-0.25 kg/week','-0.5 kg/week','-1 kg/week']

    def display_bmi(self, person):
        bmi_string, category, color = person.display_result()

        st.markdown("<h2>BMI CALCULATOR</h2>", unsafe_allow_html=True)

        with st.container():
            st.markdown("""
            <div class="bmi-card">
                <div class="bmi-value">""" + bmi_string + """</div>
                <div class="bmi-label" style="color:""" + color + """;">""" + category + """</div>
                <div class="bmi-range">Healthy BMI range: 18.5 – 25 kg/m²</div>
            </div>
            """, unsafe_allow_html=True)

    def display_calories(self, person):
        st.markdown("<h2>CALORIES CALCULATOR</h2>", unsafe_allow_html=True)
        maintain_calories = person.calories_calculator()

        st.markdown("""
            <p class='cal-desc'>
            Daily calorie estimates to maintain, lose, or gain weight.
            </p>
        """, unsafe_allow_html=True)

        col_cards = st.columns(4, gap="medium")

        for col, plan, weight, loss in zip(col_cards, self.plans, self.weights, self.losses):
            calories = round(maintain_calories * weight)

            with col:
                st.markdown(f"""
                    <div class="cal-card">
                        <div class="cal-title">{plan}</div>
                        <div class="cal-value">{calories} kcal/day</div>
                        <div class="cal-loss">{loss}</div>
                    </div>
                """, unsafe_allow_html=True)

    def display_recommendation(self, person, recommendations):
        st.header('DIET RECOMMENDATOR')

        meal_names = list(person.meals_calories_perc.keys())

        cols = st.columns(len(meal_names))

        for col, meal_name, meal_data in zip(cols, meal_names, recommendations):
            with col:
                st.markdown(f"### {meal_name.upper()}")

                for recipe in meal_data:
                    with st.container():
                        st.markdown(f"<img src='{recipe['image_link']}' class='recipe-img'>", unsafe_allow_html=True)
                        st.markdown(f"<div class='recipe-title'>{recipe['Name']}</div>", unsafe_allow_html=True)

                        # Nutrition table (small & clean)
                        nutritions_df = pd.DataFrame({
                            "Calories": [recipe["Calories"]],
                            "Protein": [recipe["ProteinContent"]],
                            "Carbs": [recipe["CarbohydrateContent"]],
                            "Fat": [recipe["FatContent"]],
                        })
                        st.dataframe(nutritions_df, hide_index=True, use_container_width=True)

                        # View more details
                        with st.expander("View Details"):
                            st.markdown("**Ingredients:**")
                            for ingredient in recipe['RecipeIngredientParts']:
                                st.markdown(f"- {ingredient}")

                            st.markdown("**Instructions:**")
                            for instruction in recipe['RecipeInstructions']:
                                st.markdown(f"- {instruction}")

                            st.markdown(f"**Cook Time:** {recipe['CookTime']} min")
                            st.markdown(f"**Prep Time:** {recipe['PrepTime']} min")
                            st.markdown(f"**Total Time:** {recipe['TotalTime']} min")

                        st.markdown("---")

    def display_meal_choices(self, person, recommendations):
        st.subheader('Choose your meal composition:')
        # Display meal compositions choices
        if len(recommendations) == 3:
            breakfast_column, lunch_column, dinner_column = st.columns(3)
            with breakfast_column:
                breakfast_choice = st.selectbox('Choose your breakfast:', [recipe['Name'] for recipe in recommendations[0]])
            with lunch_column:
                lunch_choice = st.selectbox('Choose your lunch:', [recipe['Name'] for recipe in recommendations[1]])
            with dinner_column:
                dinner_choice = st.selectbox('Choose your dinner:', [recipe['Name'] for recipe in recommendations[2]])
            choices = [breakfast_choice, lunch_choice, dinner_choice]
        elif len(recommendations) == 4:
            breakfast_column, morning_snack, lunch_column, dinner_column = st.columns(4)
            with breakfast_column:
                breakfast_choice = st.selectbox('Choose your breakfast:', [recipe['Name'] for recipe in recommendations[0]])
            with morning_snack:
                morning_snack = st.selectbox('Choose your morning snack:', [recipe['Name'] for recipe in recommendations[1]])
            with lunch_column:
                lunch_choice = st.selectbox('Choose your lunch:', [recipe['Name'] for recipe in recommendations[2]])
            with dinner_column:
                dinner_choice = st.selectbox('Choose your dinner:', [recipe['Name'] for recipe in recommendations[3]])
            choices = [breakfast_choice, morning_snack, lunch_choice, dinner_choice]
        else:
            breakfast_column, morning_snack, lunch_column, afternoon_snack, dinner_column = st.columns(5)
            with breakfast_column:
                breakfast_choice = st.selectbox('Choose your breakfast:', [recipe['Name'] for recipe in recommendations[0]])
            with morning_snack:
                morning_snack = st.selectbox('Choose your morning snack:', [recipe['Name'] for recipe in recommendations[1]])
            with lunch_column:
                lunch_choice = st.selectbox('Choose your lunch:', [recipe['Name'] for recipe in recommendations[2]])
            with afternoon_snack:
                afternoon_snack = st.selectbox('Choose your afternoon snack:', [recipe['Name'] for recipe in recommendations[3]])
            with dinner_column:
                dinner_choice = st.selectbox('Choose your dinner:', [recipe['Name'] for recipe in recommendations[4]])
            choices = [breakfast_choice, morning_snack, lunch_choice, afternoon_snack, dinner_choice]

        # Calculating the sum of nutritional values of the chosen recipes
        total_nutrition_values = {nutrition_value: 0 for nutrition_value in nutritions_values}
        for choice, meals_ in zip(choices, recommendations):
            for meal in meals_:
                if meal['Name'] == choice:
                    for nutrition_value in nutritions_values:
                        total_nutrition_values[nutrition_value] += meal[nutrition_value]

        total_calories_chose = total_nutrition_values['Calories']
        loss_calories_chose = round(person.calories_calculator() * person.weight_loss)

        st.markdown(f'<h5 style="text-align: center;font-family:sans-serif;">Total Calories in Recipes vs {st.session_state.weight_loss_option} Calories:</h5>', unsafe_allow_html=True)
        total_calories_graph_options = {
            "xAxis": {"type": "category", "data": ['Total Calories you chose', f"{st.session_state.weight_loss_option} Calories"]},
            "yAxis": {"type": "value"},
            "series": [{
                "data": [
                    {"value": total_calories_chose, "itemStyle": {"color": ["#33FF8D", "#FF3333"][total_calories_chose > loss_calories_chose]}},
                    {"value": loss_calories_chose, "itemStyle": {"color": "#3339FF"}},
                ],
                "type": "bar",
            }]
        }
        st_echarts(options=total_calories_graph_options, height="400px")

        st.markdown('<h5 style="text-align: center;font-family:sans-serif;">Nutritional Values:</h5>', unsafe_allow_html=True)
        nutritions_graph_options = {
            "tooltip": {"trigger": "item"},
            "legend": {"top": "5%", "left": "center"},
            "series": [{
                "name": "Nutritional Values",
                "type": "pie",
                "radius": ["40%", "70%"],
                "avoidLabelOverlap": False,
                "itemStyle": {"borderRadius": 10, "borderColor": "#fff", "borderWidth": 2},
                "label": {"show": False, "position": "center"},
                "emphasis": {"label": {"show": True, "fontSize": "40", "fontWeight": "bold"}},
                "labelLine": {"show": False},
                "data": [{"value": round(total_nutrition_values[nv]), "name": nv} for nv in total_nutrition_values],
            }]
        }
        st_echarts(options=nutritions_graph_options, height="500px")

display = Display()
title = "<h1 style='text-align: center;'>Automatic Diet Recommendation</h1>"
st.markdown(title, unsafe_allow_html=True)

# ===== FORM (đã chia section, nhưng vẫn giữ logic cũ) =====
with st.form("recommendation_form"):
    st.write("Modify the values and click the Generate button to use")

    st.markdown("<h3 class='section-title'>Personal Profile</h3>", unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        age = st.number_input('Age', min_value=2, max_value=120, step=1)
    with c2:
        gender = st.radio(
            "Gender",
            ("Male", "Female"),
            horizontal=True,
        )

    st.markdown("<h3 class='section-title'>Body Metrics</h3>", unsafe_allow_html=True)
    c3, c4 = st.columns(2)
    with c3:
        height = st.number_input('Height(cm)', min_value=50, max_value=300, step=1)
    with c4:
        weight = st.number_input('Weight(kg)', min_value=10, max_value=300, step=1)

    st.markdown("<h3 class='section-title'>Lifestyle & Goal</h3>", unsafe_allow_html=True)

    # Activity dropdown with emoji (like UI #2)
    activity_select = st.selectbox(
        "Activity Level",
        [
            "🏃‍♂️ Little/no exercise",
            "🚶‍♂️ Light exercise",
            "🏋️ Moderate Activity",
            "💪 Very Active",
            "🔥 Extra Active"
        ]
    )

    activity_map = {
        "🏃‍♂️ Little/no exercise": "Little/no exercise",
        "🚶‍♂️ Light exercise": "Light exercise",
        "🏋️ Moderate Activity": "Moderate exercise (3-5 days/wk)",
        "💪 Very Active": "Very active (6-7 days/wk)",
        "🔥 Extra Active": "Extra active (very active & physical job)"
    }
    activity = activity_map[activity_select]

    # Weight Goal (replaces button set → works inside form!)
    goal = st.selectbox(
        "Weight Goal",
        [
            "Maintain weight",
            "Mild weight loss (-0.25kg/week)",
            "Weight loss (-0.5kg/week)",
            "Extreme weight loss (-1kg/week)"
        ],
        index=0
    )

    goal_map = {
        "Maintain weight": 1.00,
        "Mild weight loss (-0.25kg/week)": 0.90,
        "Weight loss (-0.5kg/week)": 0.80,
        "Extreme weight loss (-1kg/week)": 0.60
    }

    weight_loss = goal_map[goal]
    st.session_state.weight_loss_option = goal

    # Meals slider (same as before)
    meals = st.slider("Meals per day: ", min_value=3, max_value=5, value=3)

    # TẠO meals_calories_perc (bắt buộc, sửa lỗi NameError)
    if meals == 3:
        meals_calories_perc = {'breakfast': 0.35, 'lunch': 0.40, 'dinner': 0.25}
    elif meals == 4:
        meals_calories_perc = {'breakfast': 0.30, 'morning snack': 0.05, 'lunch': 0.40, 'dinner': 0.25}
    else:
        meals_calories_perc = {'breakfast': 0.30, 'morning snack': 0.05, 'lunch': 0.40, 'afternoon snack': 0.05, 'dinner': 0.20}

    generated = st.form_submit_button("Generate Meal Plan")

if generated:
    st.session_state.generated = True
    person = Person(age, height, weight, gender, activity, meals_calories_perc, weight_loss)
    with st.container():
        display.display_bmi(person)
    with st.container():
        display.display_calories(person)
    with st.spinner('Generating recommendations...'):
        recommendations = person.generate_recommendations()
        st.session_state.recommendations = recommendations
        st.session_state.person = person

if st.session_state.generated:
    with st.container():
        display.display_recommendation(st.session_state.person, st.session_state.recommendations)
        st.success('Recommendation Generated Successfully !', icon="✅")
    with st.container():
        display.display_meal_choices(st.session_state.person, st.session_state.recommendations)