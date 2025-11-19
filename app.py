import streamlit as st
import pandas as pd
# Import all helper functions
from database_utils import add_user, verify_user, insert_new_query, fetch_all_queries, close_query

# --- Initial Setup and Session State ---
st.set_page_config(layout="wide", page_title="Client Query Management System")

# Initialize session state variables
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False
if 'role' not in st.session_state:
    st.session_state['role'] = None
if 'page' not in st.session_state:
    st.session_state['page'] = 'auth' # Start on the authentication page (Page 1)

def logout():
    """Clears session state and redirects to authentication."""
    st.session_state['logged_in'] = False
    st.session_state['role'] = None
    st.session_state['page'] = 'auth'
    st.rerun() 

# --- Page 1: Authentication (Login/Sign Up) ---
def show_auth_page():
    st.title("Client Query Management System")
    st.markdown("## Organizing, Tracking, and Closing")

    # Dropdown Menu to select the action/user type
    auth_mode = st.selectbox(
        "Select User Action", 
        ["Login", "Sign Up"], 
        key="auth_mode"
    )
    
    # Use columns to center the form
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        if auth_mode == "Login":
            st.subheader("User Login")
            with st.form("login_form"):
                # Dropdown for Role Selection (1st requirement)
                user_role = st.selectbox(
                    "Select Role", 
                    ["Client", "Support"], 
                    key="login_role"
                )
                username = st.text_input("Username")
                password = st.text_input("Password", type="password")
                
                submitted = st.form_submit_button("Login") # Login Button
    
                if submitted:
                    success, role = verify_user(username, password)
                    if success and role == user_role: # Check if user exists AND role matches dropdown
                        st.session_state['logged_in'] = True
                        st.session_state['role'] = role
                        st.session_state['username'] = username
                        
                        # Redirect based on role (Client Submission or Support Dashboard)
                        st.session_state['page'] = 'client_submission' if role == 'Client' else 'support_dashboard'
                        st.rerun()
                    else:
                        st.error("Invalid credentials or role mismatch. Please try again.")

        elif auth_mode == "Sign Up":
            st.subheader("New User Sign Up")
            with st.form("signup_form"):
                new_username = st.text_input("Username (required)")
                new_password = st.text_input("Password (required)", type="password")
                # The user's role is selected during registration
                new_role = st.selectbox("Select Your Role", ["Client", "Support"])
                
                register_submitted = st.form_submit_button("Sign Up") # Sign Up Button
                
                if register_submitted:
                    if not new_username or not new_password:
                        st.error("Username and Password are required.")
                    elif add_user(new_username, new_password, new_role):
                        st.success(f"User '{new_username}' registered successfully as {new_role}! You can now login.")
                        st.rerun()
                    else:
                        st.error("Registration failed. User might already exist or database error.")

# --- Page 2: Client Query Submission (Client Side) ---
def show_client_submission_page():
    st.sidebar.title(f"Welcome, {st.session_state.username}")
    st.sidebar.button("Logout", on_click=logout)
    st.title("Client Query Submission Page 📝")
    st.info("Use the form below to submit a new query to the support team.")
    
    with st.form("query_submission_form"):
        # Fields match the 'queries' table structure.pdf]
        mail_id = st.text_input("Email ID (required)", key="email_client") 
        mobile_number = st.text_input("Mobile Number", key="mobile_client")
        query_heading = st.text_input("Query Heading (required)", key="heading_client")
        query_description = st.text_area("Query Description (required)", key="description_client")

        submitted = st.form_submit_button("Submit Query") # Submit Button

        if submitted:
            if mail_id and query_heading and query_description:
                if insert_new_query(mail_id, mobile_number, query_heading, query_description):
                    st.success("Query submitted successfully! The support team will review it.")
                    
                    # --- FIX: Clear form inputs by deleting the keys and forcing a rerun ---
                    # We check if the key exists before deleting to prevent errors if the key was already cleared.
                    if 'email_client' in st.session_state:
                        del st.session_state.email_client
                    if 'mobile_client' in st.session_state:
                        del st.session_state.mobile_client
                    if 'heading_client' in st.session_state:
                        del st.session_state.heading_client
                    if 'description_client' in st.session_state:
                        del st.session_state.description_client
                        
                    st.rerun() # Forces the script to run from the top, which re-draws the form empty.
                    # --- END FIX ---
                else:
                    st.error("Failed to submit query due to a database error.")
            else:
                st.warning("Please fill in all required fields (Email, Heading, and Description).")

# --- Page 3: Support Team Dashboard (Support Side) ---
def show_support_dashboard():
    st.sidebar.title(f"Welcome, {st.session_state.username}")
    st.sidebar.button("Logout", on_click=logout)
    st.title("Support Team Dashboard 📊")
    
    # 1. Fetch and Filter Queries
    df_queries = fetch_all_queries()

    if df_queries.empty:
        st.info("No queries found in the database.")
        return

    st.sidebar.subheader("Filter Queries")
    # Allows filtering by status (Open/Closed).pdf]
    status_filter = st.sidebar.selectbox("Filter by Status", ["All", "Open", "Closed"])

    if status_filter != "All":
        df_queries = df_queries[df_queries['status'] == status_filter]

    st.subheader(f"{status_filter} Queries ({len(df_queries)})")
    # Display the table of queries
    st.dataframe(df_queries, use_container_width=True)

    # 2. Query Closure Form
    st.subheader("Resolve and Close Query")
    open_queries = df_queries[df_queries['status'] == 'Open']
    
    if not open_queries.empty:
        # Create a dictionary for selection: {id: "ID - Heading"}
        query_options = dict(zip(open_queries['query_id'], open_queries['query_heading']))
        
        # Select the Query to resolve
        query_to_close_id = st.selectbox(
            "Select Query to Resolve", 
            options=query_options.keys(),
            format_func=lambda x: f"ID {x}: {query_options[x]}"
        )
        
        # Pop-up box of description/feedback (closing reason)
        support_feedback = st.text_area("Support Feedback / Closing Reason (Optional)", key="feedback")
        
        if st.button("Close Selected Query"):
            # Call the function to update the database
            if close_query(query_to_close_id, support_feedback):
                st.success(f"Query ID {query_to_close_id} has been successfully closed.")
                st.rerun() # Refresh dashboard
            else:
                st.error("Failed to close query due to a database error.")
    else:
        st.info("No open queries require resolution at this time.")

# --- Main Routing Logic ---
if __name__ == "__main__":
    if st.session_state['page'] == 'auth':
        show_auth_page()
    elif st.session_state['page'] == 'client_submission':
        show_client_submission_page()
    elif st.session_state['page'] == 'support_dashboard':
        show_support_dashboard()