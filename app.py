"""
Main application file for Training Needs Analysis System
"""
import streamlit as st
import logging
from auth import show_auth_page
from utils import load_data
from dashboard import show_dashboard
from cluster_profiles import show_cluster_profiles
from recommendations import show_recommendations
from self_assessment import show_self_assessment
from admin_tools import show_admin_tools
from config import APP_NAME, APP_TAGLINE, APP_DEPARTMENT, ROLE_ADMIN, ROLE_TEACHER
from security import escape_html

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title=f"{APP_NAME} - {APP_TAGLINE}",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed"
)


def main():
    """Main application function"""
    try:
        

        # Initialize session state for authentication
        if 'logged_in' not in st.session_state:
            st.session_state.logged_in = False
        
        if 'username' not in st.session_state:
            st.session_state.username = None
        
        if 'user_role' not in st.session_state:
            st.session_state.user_role = None
        
        # Show auth page if not logged in
        if not st.session_state.logged_in:
            show_auth_page()
            return
        
        # Get user role
        user_role = st.session_state.user_role
        
        # Security: Validate user role
        if user_role not in [ROLE_ADMIN, ROLE_TEACHER]:
            logger.warning(f"Invalid user role detected: {user_role}")
            st.error("Invalid user role. Please login again.")
            st.session_state.logged_in = False
            st.session_state.username = None
            st.session_state.user_role = None
            st.rerun()
        
        # Main app content (only shown when logged in)
        
        # Custom CSS for professional light blue theme
        st.markdown("""
            <style>
            /* Main theme colors */
            :root {
                --primary-blue: #1E88E5;
                --light-blue: #E3F2FD;
                --dark-blue: #0D47A1;
                --accent-blue: #42A5F5;
            }
            
            /* Header styling */
            .main-header {
                background: linear-gradient(135deg, #1E88E5 0%, #42A5F5 100%);
                padding: 2rem;
                border-radius: 10px;
                margin-bottom: 2rem;
                box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            }
            
            .main-title {
                color: white;
                font-size: 2.5rem;
                font-weight: 700;
                margin: 0;
                text-align: center;
            }
            
            .main-subtitle {
                color: #E3F2FD;
                font-size: 1.2rem;
                text-align: center;
                margin-top: 0.5rem;
            }
            
            /* User info badge */
            .user-badge {
                background: white;
                padding: 0.5rem 1rem;
                border-radius: 20px;
                text-align: center;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            }
            
            .user-role {
                font-weight: 600;
                color: #1E88E5;
                font-size: 0.9rem;
            }
            
            .user-name {
                color: #616161;
                font-size: 0.85rem;
            }
            
            /* Navigation buttons */
            .stButton > button {
                border-radius: 8px;
                font-weight: 500;
                transition: all 0.3s;
            }
            
            /* Cards and containers */
            .metric-card {
                background: white;
                padding: 1.5rem;
                border-radius: 10px;
                border-left: 4px solid #1E88E5;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                margin-bottom: 1rem;
            }
            
            /* Section headers */
            h1, h2, h3 {
                color: #0D47A1;
            }
            
            /* Expanders */
            .streamlit-expanderHeader {
                background-color: #E3F2FD;
                border-radius: 5px;
                border-left: 3px solid #1E88E5;
            }
            
            /* Info boxes */
            .stAlert {
                border-radius: 8px;
            }
            
            /* Divider */
            hr {
                border-color: #BBDEFB;
            }
            </style>
        """, unsafe_allow_html=True)
        
        # Header section with XSS protection
        col1, col2 = st.columns([4, 1])
        with col1:
            st.markdown(f'''
                <div class="main-header">
                    <h1 class="main-title">📊 {APP_NAME}</h1>
                    <p class="main-subtitle">{APP_TAGLINE}</p>
                </div>
            ''', unsafe_allow_html=True)
        with col2:
            st.markdown("<br>", unsafe_allow_html=True)
            role_icon = "🔑" if user_role == ROLE_ADMIN else "👨‍🏫"
            role_text = "Administrator" if user_role == ROLE_ADMIN else "Teacher"
            # Escape username to prevent XSS
            safe_username = escape_html(st.session_state.username or "")
            st.markdown(f'''
                <div class="user-badge">
                    <div class="user-role">{role_icon} {role_text}</div>
                    <div class="user-name">{safe_username}</div>
                </div>
            ''', unsafe_allow_html=True)
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("🚪 Logout", type="secondary", use_container_width=True):
                logger.info(f"User logged out: {st.session_state.username}")
                st.session_state.logged_in = False
                st.session_state.username = None
                st.session_state.user_role = None
                st.rerun()
        
        # Load data (no loading skeleton)
        try:
            df = load_data()
            if df is None:
                st.error("Unable to load data. Please check the data file and try again.")
                st.stop()
        except Exception as e:
            logger.error(f"Error loading data: {e}")
            st.error("An error occurred while loading data. Please try again later.")
            st.stop()
        
        if 'current_page' not in st.session_state:
            st.session_state.current_page = 'Dashboard'
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Navigation based on role
        if user_role == ROLE_ADMIN:
            # Admin sees all buttons
            col1, col2, col3, col4, col5 = st.columns(5)
            
            with col1:
                if st.button("Dashboard", key="nav_dashboard", use_container_width=True, type="secondary" if st.session_state.current_page != 'Dashboard' else "primary"):
                    st.session_state.current_page = 'Dashboard'
                    st.rerun()
            
            with col2:
                if st.button("Cluster Profiles", key="nav_profiles", use_container_width=True, type="secondary" if st.session_state.current_page != 'Cluster Profiles' else "primary"):
                    st.session_state.current_page = 'Cluster Profiles'
                    st.rerun()
            
            with col3:
                if st.button("Recommendations", key="nav_recommendations", use_container_width=True, type="secondary" if st.session_state.current_page != 'Training Recommendations' else "primary"):
                    st.session_state.current_page = 'Training Recommendations'
                    st.rerun()
            
            with col4:
                if st.button("Self Assessment", key="nav_assessment", use_container_width=True, type="secondary" if st.session_state.current_page != 'Self Assessment' else "primary"):
                    st.session_state.current_page = 'Self Assessment'
                    st.rerun()
            
            with col5:
                if st.button("Admin Tools", key="nav_admin", use_container_width=True, type="secondary" if st.session_state.current_page != 'Admin Tools' else "primary"):
                    st.session_state.current_page = 'Admin Tools'
                    st.rerun()
        else:
            # Teacher sees only Dashboard, Cluster Profiles, and Self Assessment
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if st.button("Dashboard", key="nav_dashboard", use_container_width=True, type="secondary" if st.session_state.current_page != 'Dashboard' else "primary"):
                    st.session_state.current_page = 'Dashboard'
                    st.rerun()
            
            with col2:
                if st.button("Cluster Profiles", key="nav_profiles", use_container_width=True, type="secondary" if st.session_state.current_page != 'Cluster Profiles' else "primary"):
                    st.session_state.current_page = 'Cluster Profiles'
                    st.rerun()
            
            with col3:
                if st.button("Self Assessment", key="nav_assessment", use_container_width=True, type="secondary" if st.session_state.current_page != 'Self Assessment' else "primary"):
                    st.session_state.current_page = 'Self Assessment'
                    st.rerun()
        
        page = st.session_state.current_page
        
        # Security: Check if teacher is trying to access restricted pages
        if user_role == ROLE_TEACHER and page in ['Training Recommendations', 'Admin Tools']:
            logger.warning(f"Teacher user attempted to access restricted page: {page}")
            st.session_state.current_page = 'Dashboard'
            page = 'Dashboard'
        
        st.markdown("---")
        
        # Route to appropriate page with error handling
        try:
            if page == "Dashboard":
                show_dashboard(df)
            elif page == "Cluster Profiles":
                show_cluster_profiles(df)
            elif page == "Training Recommendations":
                if user_role == ROLE_ADMIN:
                    show_recommendations(df)
                else:
                    st.error("🔒 Access Denied: This page is only available to administrators.")
            elif page == "Self Assessment":
                show_self_assessment(df)
            elif page == "Admin Tools":
                if user_role == ROLE_ADMIN:
                    show_admin_tools(df)
                else:
                    st.error("🔒 Access Denied: This page is only available to administrators.")
            else:
                logger.warning(f"Unknown page requested: {page}")
                st.error("Page not found. Redirecting to Dashboard.")
                st.session_state.current_page = 'Dashboard'
                st.rerun()
        except Exception as e:
            logger.error(f"Error displaying page {page}: {e}")
            st.error("An error occurred while loading the page. Please try again.")
            st.exception(e)
    
    except Exception as e:
        logger.error(f"Fatal error in main: {e}")
        st.error("A fatal error occurred. Please refresh the page or contact support.")
        st.exception(e)


if __name__ == "__main__":
    main()
