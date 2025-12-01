import streamlit as st
import requests
import json

# Spring Boot API URLs
SIGNUP_API_URL = "http://localhost:8081/api/user-service/sign-up"
LOGIN_API_URL = "http://localhost:8081/api/user-service/login"
CONGESTION_API_URL = "http://localhost:8080/api/congestion"

# API functions
def login_api(username, password):
    """Call Spring Boot login API"""
    try:
        response = requests.post(
            LOGIN_API_URL,
            json={"username": username, "password": password},
            headers={"Content-Type": "application/json"},
            timeout=5
        )
        return response
    except requests.exceptions.RequestException as e:
        return None, str(e)

def signup_api(username, password):
    """Call Spring Boot signup API"""
    try:
        response = requests.post(
            SIGNUP_API_URL,
            json={"username": username, "password": password},
            headers={"Content-Type": "application/json"},
            timeout=5
        )
        return response
    except requests.exceptions.RequestException as e:
        return None, str(e)

def get_congestion(bus_num, station_name, departure_time):
    """Call Spring Boot congestion prediction API"""
    try:
        response = requests.get(
            CONGESTION_API_URL,
            params={
                "busNum": bus_num,
                "stationName": station_name,
                "departureTime": departure_time
            },
            timeout=5
        )
        return response
    except requests.exceptions.RequestException as e:
        return None, str(e)

# Initialize session state
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'username' not in st.session_state:
    st.session_state.username = None
if 'page' not in st.session_state:
    st.session_state.page = 'login'

# Logout function
def logout():
    st.session_state.logged_in = False
    st.session_state.username = None
    st.session_state.page = 'login'

# Page configuration
st.set_page_config(
    page_title="Login System",
    page_icon="🔐",
    layout="centered"
)

# Main UI
def main():
    if st.session_state.logged_in:
        # Logged in state
        st.title(f"Welcome, {st.session_state.username}! 👋")

        col1, col2, col3 = st.columns([1, 1, 1])
        with col2:
            if st.button("Logout", use_container_width=True):
                logout()
                st.rerun()

        st.divider()

        # Bus congestion prediction page
        bus_congestion_page()

    else:
        # Login/Signup page
        st.title("🔐 Login System")

        # Tabs for Login/Signup
        tab1, tab2 = st.tabs(["Login", "Sign Up"])

        with tab1:
            login_page()

        with tab2:
            signup_page()

# Bus congestion prediction page
def bus_congestion_page():
    st.subheader("🚌 Bus Congestion Prediction")
    st.write("Enter bus information to predict congestion level")

    with st.form("congestion_form"):
        bus_num = st.text_input("Bus Number", placeholder="e.g., 101, 202")
        station_name = st.text_input("Station Name", placeholder="e.g., Seoul Station")
        departure_time = st.number_input(
            "Departure Time (Hour)",
            min_value=0,
            max_value=23,
            value=9,
            help="Enter hour in 24-hour format (0-23)"
        )

        submit = st.form_submit_button("Predict Congestion", use_container_width=True)

        if submit:
            if not bus_num or not station_name:
                st.error("Please enter both bus number and station name.")
            else:
                with st.spinner("Predicting congestion..."):
                    result = get_congestion(bus_num, station_name, int(departure_time))

                if result is None or isinstance(result, tuple):
                    st.error(f"Connection error: Could not reach server at {CONGESTION_API_URL}")
                elif result.status_code == 200:
                    try:
                        response_data = result.json()
                        if response_data.get('success'):
                            data = response_data.get('data', {})
                            congestion = data.get('congestion', 'UNKNOWN')
                            description = data.get('description', '')

                            # Display result with color coding
                            st.success(f"Prediction successful!")

                            # Congestion level display
                            congestion_colors = {
                                'EMPTY': '🟢',
                                'NORMAL': '🟡',
                                'CROWDED': '🟠',
                                'VERY_CROWDED': '🔴'
                            }

                            emoji = congestion_colors.get(congestion, '⚪')

                            st.markdown(f"### {emoji} Congestion Level: **{congestion}**")
                            if description:
                                st.info(description)

                            # Display details
                            with st.expander("View Details"):
                                st.write(f"**Bus Number:** {data.get('busNum', bus_num)}")
                                st.write(f"**Station:** {station_name}")
                                st.write(f"**Departure Time:** {departure_time}:00")
                        else:
                            st.error(response_data.get('message', 'Prediction failed'))
                    except Exception as e:
                        st.error(f"Error parsing response: {str(e)}")
                else:
                    try:
                        error_msg = result.json().get('message', 'Prediction failed')
                        st.error(error_msg)
                    except:
                        st.error(f"Prediction failed: {result.status_code}")

# Login page
def login_page():
    st.subheader("Login")

    with st.form("login_form"):
        username = st.text_input("Username", placeholder="Enter your username")
        password = st.text_input("Password", type="password", placeholder="Enter your password")

        submit = st.form_submit_button("Login", use_container_width=True)

        if submit:
            if not username or not password:
                st.error("Please enter both username and password.")
            else:
                result = login_api(username, password)

                if result is None or isinstance(result, tuple):
                    st.error(f"Connection error: Could not reach server at {LOGIN_API_URL}")
                elif result.status_code == 200:
                    st.session_state.logged_in = True
                    st.session_state.username = username
                    # Store token if API returns one
                    try:
                        response_data = result.json()
                        if 'token' in response_data:
                            st.session_state.token = response_data['token']
                    except:
                        pass
                    st.success(f"Welcome, {username}!")
                    st.rerun()
                elif result.status_code == 401:
                    st.error("Incorrect username or password.")
                else:
                    try:
                        error_msg = result.json().get('message', 'Login failed')
                        st.error(error_msg)
                    except:
                        st.error(f"Login failed: {result.status_code}")

# Signup page
def signup_page():
    st.subheader("Sign Up")

    with st.form("signup_form"):
        username = st.text_input("Username", placeholder="Choose a username")
        password = st.text_input("Password", type="password", placeholder="Choose a password")
        password_confirm = st.text_input("Confirm Password", type="password", placeholder="Re-enter your password")

        submit = st.form_submit_button("Sign Up", use_container_width=True)

        if submit:
            # Input validation
            if not username or not password or not password_confirm:
                st.error("Please fill in all fields.")
            elif password != password_confirm:
                st.error("Passwords do not match.")
            else:
                result = signup_api(username, password)

                if result is None or isinstance(result, tuple):
                    st.error(f"Connection error: Could not reach server at {SIGNUP_API_URL}")
                elif result.status_code == 200 or result.status_code == 201:
                    st.success("Sign up successful! Please login from the Login tab.")
                elif result.status_code == 409:
                    st.error("Username already exists.")
                else:
                    try:
                        error_msg = result.json().get('message', 'Sign up failed')
                        st.error(error_msg)
                    except:
                        st.error(f"Sign up failed: {result.status_code}")

if __name__ == "__main__":
    main()
