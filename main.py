import streamlit as st # pip install streamlit
#import pandas as pd # pip install pandas
import openai # pip install openai
#from PIL import banner
import os


openai.api_key = os.getenv("OPENAI_API_KEY")  # Setze deinen OpenAI API-Schlüssel als Umgebungsvariable

def get_response(messages):
    return openai.ChatCompletion.create(
        model="gpt-3.5-turbo",
        messages=messages,
        temperature=.5,
        max_tokens=1800
    )["choices"][0]["message"]["content"]


#------------------------------------------------------ all the chatgpt implementation
def get_plan(calorie_intake: int, sports_activities: str, sports_hours_per_day: int, plan_goal: str, excluded_ingredient : str, preferred_ingredient : str):
    system_message = "Du bist ein Ernährungsberater und hast die Aufgabe, einen Ernährungsplan für einen Tag auf deutsch zu erstellen, der nahrhafte Mahlzeiten enthält. Pläne sind in mehrere Mahlzeiten aufgeteilt, bestehend aus Zutaten und Detaillierten Rezept, visuell zwischen einander abgetrennt "
    user_input = f"Kalorien des Plans: {calorie_intake} kcal\nnon_usable_ingredients: {excluded_ingredient}\npreferred_ingredients: {preferred_ingredient}"

    conversation = [
        {'role': 'system', 'content': system_message},
        {'role': 'user', 'content': user_input},
    ]

    response = get_response(conversation)

    return response
#verbesserungsvorschlag: var für fehlertoleranz nach oben unten

def get_calorie_intake(age, weight, height, activity_level, goal, gender):
    system_message = "Du bist ein Empfehlungsprogramm für die Kalorienaufnahme und hast die Aufgabe, einem Benutzer eine Kalorienaufnahme zu empfehlen. Der Benutzer wird dir die notwendigen Informationen geben. Führe alle erforderlichen Berechnungen durch und schreibe am Ende die Kalorienaufnahme im Format: `----{kalorienaufnahme}----` (Die Kalorienaufnahme sollte natürlich die berechnete Kalorienaufnahme ohne Einheit sein, da die Standardeinheit immer kcal sein sollte). Die Zahl müssen Ganzzahlen sein. "
    user_input = f"Age: {age} years\nGender: {gender}\nWeight: {weight} kg\nHeight: {height} cm\nActivity level: {activity_level}\nGoal: {goal}"

    conversation = [
        {'role': 'system', 'content': system_message},
        {'role': 'user', 'content': user_input},
    ]

    response = get_response(conversation)

    calorie_intake = response.split('----')[1]

    return calorie_intake


#---------------------------------------------------------- Define list of sports activities and plan goals
sports_activities = ""
plan_goals = ""  # gets reused in goals/calorie_recommender_form
excluded_ingredients = ""
preferred_ingredients = ""

#----------------------------------------------------- var explainer texts

text_kalorientext = "Um das Abnehmen und Zunehmen zu verstehen muss man zu erst ein Verständnis über Kalorien im allgemeinen haben. Kalorien geben die Energie an die ein Nahrungsmittel besitzt. Der Körper braucht am Tag so und so viele Kalorien um zu Funktionieren. Wenn man diesen Wert einhält wird man nicht zu- oder Abnehmen, man befindet sich in dem Fall auf sogenannten Erhaltungskalorien. Wenn man sich am Tag über dem Erhaltungswert befindet wird man über Zeit zu nehmen. Im Gegensatz dazu wenn man weniger Kalorien als die Erhaltung zu sich nimmt, wird man über Zeit Abnehmen. Nun stellt sich die Frage wie man überhaupt seinen Kalorien bedarf um Zu- oder Abnehmen oder auch Gewicht halten heraus findet. Dies lässt sich ganz einfach mit einem Kalorien Rechner aus dem Internet bestimmen, wie dem von ESN. Für ein genaues Ergebnisse müsste man jedoch zu einem Arzt gehen." + "\n \n" + "Man kann also sagen das Abnehmen oder auch zunehmen, eine reine Rechen Sache ist. Diese Rechnung jedoch jeden Tag im Auge zu behalten ist nicht gerade einfach, dabei helfen Apps wie zum Beispiel YAZIO, mit welcher man seine Kalorien am Tag im Auge behalten kann."
text_sporttext = "In einer hektischen Welt, in der Zeit knapp ist und die Anforderungen ständig steigen, kann die Pflege unserer körperlichen Gesundheit leicht übersehen werden. Doch Sport bietet eine Fülle von Vorteilen, die weit über das hinausgehen, was auf den ersten Blick ersichtlich ist." + "\n \n" + "Sportliche Aktivitäten sind nicht nur ein Weg, um Gewicht zu kontrollieren und die körperliche Fitness zu verbessern, sondern sie sind auch der Schlüssel zu einem gesunden Herz-Kreislauf-System. Das regelmäßige Training stärkt das Herz und hält den Blutdruck in Schach, was das Risiko von Herzerkrankungen erheblich reduziert." + "\n \n" + "Doch die Vorteile hören hier nicht auf. Sport stärkt nicht nur die Muskeln, sondern auch die Knochen. Dies ist besonders wichtig, um Osteoporose im Alter vorzubeugen. Gleichzeitig ist bekannt, dass körperliche Aktivität Stress abbaut und die psychische Gesundheit fördert." + "\n \n" + "Eine bessere Schlafqualität und gesteigerte Energielevels sind weitere positive Auswirkungen von Sport. Die Freisetzung von Endorphinen während des Trainings kann die Stimmung heben und sogar dazu beitragen, Depressionen zu lindern." + "\n \n" + "Aber Sport ist nicht nur gut für den Körper, sondern auch für die sozialen Beziehungen. Gemeinsames Training und Teilnahme an Sportveranstaltungen fördern die soziale Interaktion und schaffen ein Gefühl der Zugehörigkeit." + "\n \n" + "Kurz gesagt, Sport ist ein Schlüssel zu einem gesunden Lebensstil. Es stärkt den Körper, verbessert die psychische Gesundheit und fördert soziale Bindungen. In einer Zeit, in der die Gesundheit an erster Stelle stehen sollte, ist Sport eine Investition in unser wertvollstes Gut - unseren Körper."
text_zieltext = "Ein gesundes Körpergewicht spielt eine entscheidende Rolle für das Wohlbefinden und die langfristige Gesundheit. Die Frage, ob man zunehmen oder abnehmen sollte, hängt von individuellen Faktoren ab. Hier beleuchten wir die cardiovaskulären Vorteile eines schlanken Körpers, die Risiken von Fettleibigkeit und Magersucht sowie die Gründe für einen gut trainierten Körper." + "\n \n" + "Ein schlanker Körper bietet cardiovaskuläre Vorteile, darunter niedriger Blutdruck und Cholesterinspiegel, was das Risiko von Herz-Kreislauf-Erkrankungen verringert. Dies fördert eine effiziente Blutzirkulation und unterstützt die Gesundheit des Herz-Kreislauf-Systems." + "\n \n" + "Fettleibigkeit erhöht das Risiko von Diabetes, Bluthochdruck und anderen schwerwiegenden Erkrankungen. Sie belastet die Gelenke, beeinträchtigt die Atmung und erhöht die Gefahr von Herzproblemen erheblich." + "\n \n" + "Magersucht oder starkes Untergewicht bringen ebenso Risiken mit sich, darunter Mangelerscheinungen, geschwächtes Immunsystem und Herzprobleme. Die goldene Mitte liegt oft in einem gut trainierten Körper mit ausgewogener Muskelmasse und Fettverteilung." + "\n \n" + "Regelmäßige körperliche Aktivität stärkt nicht nur das Herz-Kreislauf-System, sondern fördert auch die Knochengesundheit, verbessert die Stimmung und steigert die Energie. Ein ausgewogener Ansatz, der auf Bewegung, gesunder Ernährung und positivem Körperbild basiert, ist oft der Schlüssel zu einem vitalen und gesunden Leben."
text_zutatentext = "Essen ist nicht nur Geschmackssache, sondern hat auch großen Einfluss auf unsere Gesundheit. Jede Zutat in einem Gericht spielt eine wichtige Rolle, und sie einfach wegzulassen, kann problematisch sein." + "\n \n" + "Erstens sorgt eine Vielfalt an Zutaten für eine ausgewogene Ernährung. Jede Lebensmittelgruppe bringt verschiedene Nährstoffe mit, die unser Körper braucht. Wenn wir bestimmte Sachen weglassen, riskieren wir, wichtige Vitamine oder Proteine zu verpassen. " + "\n \n" + "Besonders wichtig ist das für Menschen mit Allergien oder Unverträglichkeiten. Das Weglassen von allergenen Zutaten ist oft lebensnotwendig, um gesundheitliche Probleme zu vermeiden. Deshalb ist es wichtig, die Zutatenliste genau zu überprüfen." + "\n \n" + "Außerdem beeinflusst jede Zutat den Geschmack eines Gerichts. Wenn wir etwas weglassen, kann das Essen fade schmecken und das Essenserlebnis beeinträchtigen." + "\n \n" + "Auch bei speziellen Diäten ist es wichtig, klug zu wählen. Man sollte nicht einfach etwas weglassen, sondern nach alternativen Zutaten suchen, um eine ausgewogene Ernährung sicherzustellen."

#------------------------------------------------------------ Streamlit app layout
#st.image.open(banner)
st.set_page_config(page_title="Ernährungsplan-Generator", layout="wide")
st.title("Ernährungsplan-Generator")
st.markdown("""
    Geben Sie Ihre Werte hier ein.
    Die App erstellt einen individuellen Ernährungsplan für Sie.
""")

#--------------------------------------------------------------------------------- Input fields


# Initialize calorie_intake in session_state if it's not already present
if "calorie_intake" not in st.session_state:
    st.session_state.calorie_intake = 2500

# ---------------------------all the input values for the plan


calorie_intake = st.number_input("Tägliche Kalorienaufnahme", min_value=1000, max_value=5000, value=int(st.session_state.calorie_intake), step=100)
text_kalorien = st.checkbox("**Warum ist das wichtig?**")
if text_kalorien:
    st.write(text_kalorientext)

st.divider() #----------------

sports_hours_per_day = st.number_input("Sportstunden pro Tag", min_value=0.0, max_value=5.0, value=1.0, step=0.5)
sport_activity = st.text_input("Geben Sie Ihre Sportart ein", sports_activities)
text_sport = st.checkbox("**Warum ist Sport so essenziell?**")
if text_sport:
    st.write(text_sporttext)

st.divider() #----------------

plan_goal = st.selectbox("Geben Sie Ihr Ziel ein", ("Gewichtabnahme", "Muskelaufbau", "Gewicht beibehalten", "Gesundheit", "Gewichtszunahme"))
text_ziel = st.checkbox("**Was sollte mein Ziel sein?**")
if text_ziel:
    st.write(text_zieltext)

st.divider() #----------------

preferred_ingredient = st.text_input("Listen Sie die Zutaten auf, die Sie in Ihrem Plan haben möchten", preferred_ingredients)
excluded_ingredient = st.text_input("Listen Sie Zutaten auf, die Sie ausschließen möchten, getrennt durch Kommas", excluded_ingredients)
text_zutaten = st.checkbox("**Warum sollte ich es vermeiden, Zutaten auszuschließen?**")
if text_zutaten:
    st.write(text_zutatentext)

st.divider() #----------------


# -------------------------------------Generate plan button
if st.button("Plan Generieren"):
    # Call the get_plan function with the input values
    plan = get_plan(st.session_state.calorie_intake, sport_activity, sports_hours_per_day, plan_goal, excluded_ingredient, preferred_ingredient)

    # Display the generated plan
    st.header("Dein persönlicher Ernährungsplan:")
    st.write(plan)
else:
    st.write("Füllen sie alles aus und drücken sie den 'Plan generieren' Knopf.")

#----------------------------------calorie_calculator

with st.sidebar.form("Kalorierechner"):
    st.sidebar.header("Empfohlene Kalorienzufuhr")

    # Input fields for recommended calorie intake
    # Replace ... with the required input fields for your get_calorie_intake function
    # For example: age, weight, height, activity_level
    gender = st.selectbox("Gebe dein Geschlecht an.",("männlich", "weiblich"))
    age = st.slider("Alter", min_value=10, max_value=100, value=30)
    weight = st.slider("Gewicht (kg)", min_value=30, max_value=200, value=70)
    height = st.slider("Größe (cm)", min_value=100, max_value=220, value=170)
    activity_level = st.select_slider("Aktivitätslevel",
                                      options=["sesshaft", "leicht", "moderat", "aktiv", "sehr aktiv"])
    goal = st.text_input("Geben sie das Ziel des Plans ein", plan_goals)

    # Recommend button to calculate recommended calorie intake
    recommend_button = st.form_submit_button("Recommend")

    if recommend_button:
        # Call the get_calorie_intake function with the input values
        recommended_calorie_intake = get_calorie_intake(age, weight, height, activity_level, goal, gender)
        st.session_state.calorie_intake = recommended_calorie_intake
        st.write(recommended_calorie_intake)


