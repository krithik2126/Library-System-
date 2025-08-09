import streamlit as st
import requests
import time

# Configuration
BASE_URL = "http://localhost:8000"
BG_IMAGES = {
    "login": "https://images.unsplash.com/photo-1507842217343-583bb7270b66",
    "register": "https://images.unsplash.com/photo-1524995997946-a1c2e315a42f",
    "dashboard": "https://images.unsplash.com/photo-1589998059171-988d887df646",
    "browse": "https://images.unsplash.com/photo-1544716278-ca5e3f4abd8c",
    "admin": "https://images.unsplash.com/photo-1521587760476-6c12a4b040da"
}

# Book cover images
BOOK_COVERS = {
    "default": "https://images.unsplash.com/photo-1544947950-fa07a98d237f?ixlib=rb-1.2.1&auto=format&fit=crop&w=400&q=80",
    "The Great Gatsby": "https://m.media-amazon.com/images/I/71FTb9X6wsL._AC_UF1000,1000_QL80_.jpg",
    "To Kill a Mockingbird": "https://m.media-amazon.com/images/I/71FxgtFKcQL._AC_UF1000,1000_QL80_.jpg",
    "1984": "https://m.media-amazon.com/images/I/61ZewDE3beL._AC_UF1000,1000_QL80_.jpg",
    "Pride and Prejudice": "https://m.media-amazon.com/images/I/71Q1tPupKjL._AC_UF1000,1000_QL80_.jpg"
}

# Initialize session state
if 'token' not in st.session_state:
    st.session_state.update({
        'token': None,
        'user': None,
        'page': "login",
        'cart': []
    })

# Helper functions
def set_bg(page):
    st.markdown(f"""
        <style>
        .stApp {{
            background: url({BG_IMAGES[page]}) no-repeat center center fixed;
            background-size: cover;
        }}
        .main-container {{
            background-color: rgba(255, 255, 255, 0.95);
            border-radius: 10px;
            padding: 2rem;
            margin: 2rem auto;
            max-width: 1000px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.1);
        }}
        .book-card {{
            background-color: white;
            border-radius: 8px;
            padding: 1.5rem;
            margin-bottom: 1.5rem;
            box-shadow: 0 2px 8px rgba(0,0,0,0.08);
            transition: transform 0.2s;
        }}
        .book-card:hover {{
            transform: translateY(-3px);
            box-shadow: 0 4px 12px rgba(0,0,0,0.15);
        }}
        .book-title {{
            color: #000000 !important;
            font-weight: 600;
            font-size: 1.2rem;
            margin-bottom: 0.5rem;
        }}
        .book-author {{
            color: #4b5563;
            margin-bottom: 0.75rem;
        }}
        .status-available {{
            color: #16a34a;
            background-color: #dcfce7;
            padding: 0.25rem 0.75rem;
            border-radius: 9999px;
            font-size: 0.85rem;
            font-weight: 600;
            display: inline-block;
        }}
        .status-borrowed {{
            color: #dc2626;
            background-color: #fee2e2;
            padding: 0.25rem 0.75rem;
            border-radius: 9999px;
            font-size: 0.85rem;
            font-weight: 600;
            display: inline-block;
        }}
        .btn-primary {{
            background-color: #4f46e5;
            color: white;
            border: none;
            padding: 0.5rem 1rem;
            border-radius: 6px;
            font-weight: 500;
        }}
        .btn-primary:hover {{
            background-color: #4338ca;
        }}
        </style>
    """, unsafe_allow_html=True)

def auth_request(method, endpoint, **kwargs):
    headers = {"Authorization": f"Bearer {st.session_state.token}"}
    try:
        func = getattr(requests, method.lower())
        res = func(f"{BASE_URL}{endpoint}", headers=headers, **kwargs)
        if res.status_code == 401:
            st.error("Session expired. Please login again.")
            st.session_state.token = st.session_state.user = None
            st.rerun()
        return res
    except requests.RequestException:
        st.error("Connection error")
        return None

def get_book_cover(title):
    return BOOK_COVERS.get(title, BOOK_COVERS["default"])

# Page components
def login_page():
    set_bg("login")
    with st.container():
        st.title("Library Login")
        with st.form("login_form"):
            email = st.text_input("Email")
            password = st.text_input("Password", type="password")
            if st.form_submit_button("Login", type="primary"):
                res = requests.post(
                    f"{BASE_URL}/login",
                    data={"username": email, "password": password, "grant_type": "password"}
                )
                if res.status_code == 200:
                    st.session_state.token = res.json()["access_token"]
                    user_res = auth_request("get", "/secure")
                    if user_res:
                        st.session_state.user = user_res.json()
                        st.session_state.page = "dashboard"
                        st.rerun()
                else:
                    st.error("Invalid credentials")
        st.button("Register", on_click=lambda: setattr(st.session_state, 'page', 'register'))

def register_page():
    set_bg("register")
    with st.container():
        st.title("Create Account")
        with st.form("register_form"):
            name = st.text_input("Full Name")
            email = st.text_input("Email")
            password = st.text_input("Password", type="password")
            role = st.selectbox("Account Type", ["user", "admin"])
            if st.form_submit_button("Register", type="primary"):
                res = requests.post(
                    f"{BASE_URL}/users",
                    json={"name": name, "email": email, "password": password, "role": role}
                )
                if res.status_code == 200:
                    st.success("Registration successful! Please login.")
                    st.session_state.page = "login"
                    st.rerun()
                else:
                    st.error(res.json().get("detail", "Registration failed"))
        st.button("Back to Login", on_click=lambda: setattr(st.session_state, 'page', 'login'))

def dashboard():
    set_bg("dashboard")
    user_data = st.session_state.get("user")
    if not user_data:
        st.error("No user data found. Please log in again.")
        st.stop()

    try:
        user = user_data['message'].split('!')[0].split(', ')[1]
    except (KeyError, IndexError):
        user = "User"
    is_admin = "admin" in user_data.get('message', '')

    with st.container():
        st.title(f"Welcome, {user}")

        books = auth_request("get", "/books").json()
        available_books = sum(1 for b in books if b['available'])

        col1, col2, col3 = st.columns(3)
        col1.metric("Available Books", available_books)
        col2.metric("Total Books", len(books))
        col3.metric("Your Borrowed", len(books) - available_books)

        st.subheader("Quick Actions")
        cols = st.columns(2)
        cols[0].button("Browse Library", on_click=lambda: setattr(st.session_state, 'page', 'browse'))

        if is_admin:
            with st.expander("➕ Add New Book"):
                with st.form("add_book_form_dashboard"):
                    book_id = st.number_input("Book ID", min_value=1, key="add_book_id")
                    title = st.text_input("Title", key="add_book_title")
                    author = st.text_input("Author", key="add_book_author")
                    if st.form_submit_button("Add Book", type="primary"):
                        res = auth_request("post", "/books", json={"id": book_id, "title": title, "author": author})
                        if res and res.status_code == 200:
                            st.success("Book added successfully!")
                            time.sleep(1)
                            st.rerun()

            with st.expander("🚤 Delete a Book"):
                book_titles = [f"{b['id']} - {b['title']}" for b in books]
                selected = st.selectbox("Select Book to Delete", options=book_titles, key="delete_book_select")
                if st.button("Delete Selected Book", type="primary"):
                    book_id_to_delete = int(selected.split(" - ")[0])
                    res = auth_request("delete", f"/books/{book_id_to_delete}")
                    if res and res.status_code == 204:
                        st.success("Book deleted successfully!")
                        time.sleep(1)
                        st.rerun()

        st.button("Logout", on_click=lambda: [setattr(st.session_state, k, None) for k in ['token', 'user']] or setattr(st.session_state, 'page', 'login'))

def browse_books():
    set_bg("browse")
    with st.container():
        st.title("📚 Browse Library")
        st.markdown("Discover our collection of books")

        books = auth_request("get", "/books").json()

        for book in books:
            with st.container():
                st.markdown(f"""
                    <div class="book-card">
                        <div style="display: flex; gap: 1.5rem;">
                            <div style="flex: 0 0 120px;">
                                <img src="{get_book_cover(book['title'])}" style="width: 100%; border-radius: 6px; height: 160px; object-fit: cover;">
                            </div>
                            <div style="flex: 1;">
                                <div class="book-title">{book['title']}</div>
                                <div class="book-author">by {book['author']}</div>
                                <span class="{'status-available' if book['available'] else 'status-borrowed'}">
                                    {'Available' if book['available'] else 'Borrowed'}
                                </span>
                            </div>
                        </div>
                    </div>
                """, unsafe_allow_html=True)

                if book['available']:
                    if st.button("Borrow Now", key=f"borrow_{book['id']}", type="primary"):
                        res = auth_request("post", f"/borrow/{book['id']}")
                        if res and res.status_code == 200:
                            st.success(res.json()["message"])
                            time.sleep(1)
                            st.rerun()
                else:
                    if st.button("Return Book", key=f"return_{book['id']}"):
                        res = auth_request("post", f"/return/{book['id']}")
                        if res and res.status_code == 200:
                            st.success(res.json()["message"])
                            time.sleep(1)
                            st.rerun()

        st.button("← Back to Dashboard", on_click=lambda: setattr(st.session_state, 'page', 'dashboard'))

# Main app
def main():
    st.set_page_config(
        page_title="Library Management System",
        page_icon="📚",
        layout="wide",
        initial_sidebar_state="collapsed"
    )

    if st.session_state.page == "login":
        login_page()
    elif st.session_state.page == "register":
        register_page()
    elif st.session_state.page == "dashboard":
        dashboard()
    elif st.session_state.page == "browse":
        browse_books()

if __name__ == "__main__":
    main()
