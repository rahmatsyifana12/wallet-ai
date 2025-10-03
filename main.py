import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import json

from database import Database
from gemini_ai import GeminiChatbot

# Page configuration
st.set_page_config(
    page_title="AI Wallet Assistant",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize database
@st.cache_resource
def init_database():
    return Database()

# Initialize Gemini chatbot
@st.cache_resource
def init_chatbot(api_key):
    if api_key:
        return GeminiChatbot(api_key)
    return None

def main():
    db = init_database()
    
    # Sidebar for navigation and settings
    with st.sidebar:
        st.title("💰 AI Wallet")
        
        # API Key input - check secrets first, then user input
        if 'gemini_api_key' not in st.session_state:
            # Try to get API key from secrets (for deployment)
            try:
                st.session_state.gemini_api_key = st.secrets.get("GEMINI_API_KEY", "")
            except:
                st.session_state.gemini_api_key = ""
        
        # Only show input if no API key in secrets
        if not st.session_state.gemini_api_key:
            api_key = st.text_input(
                "Gemini API Key", 
                value=st.session_state.gemini_api_key,
                type="password",
                help="Enter your Google Gemini API key"
            )
            
            if api_key != st.session_state.gemini_api_key:
                st.session_state.gemini_api_key = api_key
                st.rerun()
        else:
            api_key = st.session_state.gemini_api_key
            st.success("✅ API Key loaded from secrets")
        
        # Initialize chatbot
        chatbot = init_chatbot(api_key) if api_key else None
        
        if not api_key:
            st.warning("⚠️ Please enter your Gemini API key to use the chatbot features")
        
        st.divider()
        
        # Authentication state
        if 'user' not in st.session_state:
            st.session_state.user = None
        
        if st.session_state.user is None:
            # Login/Register forms
            auth_tab = st.radio("Choose action:", ["Login", "Register"])
            
            if auth_tab == "Login":
                with st.form("login_form"):
                    st.subheader("🔐 Login")
                    username = st.text_input("Username")
                    password = st.text_input("Password", type="password")
                    
                    if st.form_submit_button("Login"):
                        user = db.authenticate_user(username, password)
                        if user:
                            st.session_state.user = user
                            st.success("Login successful!")
                            st.rerun()
                        else:
                            st.error("Invalid credentials")
            
            else:  # Register
                with st.form("register_form"):
                    st.subheader("📝 Register")
                    username = st.text_input("Username")
                    email = st.text_input("Email")
                    password = st.text_input("Password", type="password")
                    confirm_password = st.text_input("Confirm Password", type="password")
                    
                    if st.form_submit_button("Register"):
                        if password != confirm_password:
                            st.error("Passwords don't match")
                        elif len(password) < 6:
                            st.error("Password must be at least 6 characters")
                        else:
                            if db.register_user(username, email, password):
                                st.success("Registration successful! Please login.")
                            else:
                                st.error("Username or email already exists")
        
        else:
            # User is logged in
            st.success(f"Welcome, {st.session_state.user['username']}!")
            
            if st.button("🚪 Logout"):
                st.session_state.user = None
                st.session_state.chat_history = []
                st.rerun()
            
            st.divider()
            
            # Navigation
            page = st.radio(
                "Navigate to:",
                ["💬 Chat Assistant", "📊 Dashboard", "📝 Manual Entry", "📈 Analytics"]
            )
    
    # Main content area
    if st.session_state.user is None:
        st.title("💰 AI Wallet Assistant")
        st.markdown("""
        Welcome to your intelligent wallet assistant! 
        
        **Features:**
        - 💬 Natural language transaction entry
        - 📊 Real-time financial dashboard
        - 📈 Spending analytics and insights
        - 🔐 Secure user authentication
        
        **Example commands:**
        - "I bought coffee for Rp25000 using cash"
        - "I received salary Rp5000000 today"
        - "Show me my spending this month"
        - "Delete my last grocery expense"
        
        Please login or register to get started!
        """)
        
        # Demo section
        st.subheader("🎯 How it works")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("""
            **1. Natural Language**
            
            Just type what you did:
            "Bought lunch Rp50000"
            """)
        
        with col2:
            st.markdown("""
            **2. AI Processing**
            
            Our AI understands and categorizes your transaction automatically
            """)
        
        with col3:
            st.markdown("""
            **3. Smart Insights**
            
            Get personalized financial insights and recommendations
            """)
    
    else:
        # User is logged in - show main app
        if 'page' not in locals():
            page = "💬 Chat Assistant"
        
        if page == "💬 Chat Assistant":
            show_chat_interface(db, chatbot)
        elif page == "📊 Dashboard":
            show_dashboard(db)
        elif page == "📝 Manual Entry":
            show_manual_entry(db)
        elif page == "📈 Analytics":
            show_analytics(db)

def show_chat_interface(db, chatbot):
    st.title("💬 AI Chat Assistant")
    
    if not chatbot:
        st.error("❌ Gemini API key required for chat functionality")
        return
    
    # Initialize chat history
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    
    # Get user data for context
    user_id = st.session_state.user['id']
    balance = db.get_balance(user_id)
    recent_expenses = db.get_expenses(user_id, limit=10)
    recent_income = db.get_income(user_id, limit=10)
    
    user_data = {
        'balance': balance,
        'recent_expenses': recent_expenses,
        'recent_income': recent_income
    }
    
    # Display current balance
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("💰 Balance", f"Rp{balance['balance']:,.0f}")
    with col2:
        st.metric("📈 Income", f"Rp{balance['total_income']:,.0f}")
    with col3:
        st.metric("📉 Expenses", f"Rp{balance['total_expenses']:,.0f}")
    
    st.divider()
    
    # Chat interface
    chat_container = st.container()
    
    # Display chat history
    with chat_container:
        for message in st.session_state.chat_history:
            if message['role'] == 'user':
                with st.chat_message("user"):
                    st.write(message['content'])
            else:
                with st.chat_message("assistant"):
                    st.write(message['content'])
    
    # Chat input
    user_input = st.chat_input("Type your message here... (e.g., 'I bought coffee for Rp25000')")
    
    if user_input:
        # Add user message to history
        st.session_state.chat_history.append({'role': 'user', 'content': user_input})
        
        # Process the input
        with st.spinner("Processing..."):
            # Try to parse as transaction first
            transaction_data = chatbot.parse_transaction(user_input)
            
            if transaction_data.get('confidence', 0) > 0.7:
                # High confidence transaction
                response = process_transaction(db, transaction_data, user_id)
            else:
                # General query
                response = chatbot.handle_user_query(user_input, user_data)
        
        # Add assistant response to history
        st.session_state.chat_history.append({'role': 'assistant', 'content': response})
        
        # Refresh the page to show new messages
        st.rerun()
    
    # Quick action buttons
    st.subheader("🚀 Quick Actions")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("💡 Get Insights"):
            with st.spinner("Generating insights..."):
                insights = chatbot.get_financial_insights(user_data)
                st.session_state.chat_history.append({'role': 'assistant', 'content': insights})
                st.rerun()
    
    with col2:
        if st.button("📊 Show Balance"):
            balance_msg = f"""
            **Your Current Financial Status:**
            
            💰 **Balance:** Rp{balance['balance']:,.0f}
            📈 **Total Income:** Rp{balance['total_income']:,.0f}
            📉 **Total Expenses:** Rp{balance['total_expenses']:,.0f}
            """
            st.session_state.chat_history.append({'role': 'assistant', 'content': balance_msg})
            st.rerun()
    
    with col3:
        if st.button("📝 Recent Transactions"):
            if recent_expenses or recent_income:
                recent_msg = "**Recent Transactions:**\n\n"
                
                if recent_expenses:
                    recent_msg += "**Latest Expenses:**\n"
                    for exp in recent_expenses[:3]:
                        recent_msg += f"• {exp['description']}: Rp{exp['amount']:,.0f} ({exp['date']})\n"
                
                if recent_income:
                    recent_msg += "\n**Latest Income:**\n"
                    for inc in recent_income[:3]:
                        recent_msg += f"• {inc['description']}: Rp{inc['amount']:,.0f} ({inc['date']})\n"
            else:
                recent_msg = "No recent transactions found. Start by adding some transactions!"
            
            st.session_state.chat_history.append({'role': 'assistant', 'content': recent_msg})
            st.rerun()
    
    with col4:
        if st.button("🗑️ Clear Chat"):
            st.session_state.chat_history = []
            st.rerun()

def process_transaction(db, transaction_data, user_id):
    """Process a parsed transaction"""
    try:
        action = transaction_data.get('action', 'add')
        transaction_type = transaction_data.get('type')
        
        if action == 'add':
            if transaction_type == 'expense':
                # Auto-categorize if no category provided
                category = transaction_data.get('category')
                if not category:
                    # You could use chatbot.categorize_expense here
                    category = "Other"
                
                success = db.add_expense(
                    user_id=user_id,
                    amount=transaction_data['amount'],
                    description=transaction_data['description'],
                    category=category,
                    payment_method=transaction_data.get('payment_method'),
                    date=transaction_data.get('date')
                )
                
                if success:
                    return f"✅ Added expense: {transaction_data['description']} - Rp{transaction_data['amount']:,.0f}"
                else:
                    return "❌ Failed to add expense. Please try again."
            
            elif transaction_type == 'income':
                success = db.add_income(
                    user_id=user_id,
                    amount=transaction_data['amount'],
                    description=transaction_data['description'],
                    source=transaction_data.get('source'),
                    date=transaction_data.get('date')
                )
                
                if success:
                    return f"✅ Added income: {transaction_data['description']} - Rp{transaction_data['amount']:,.0f}"
                else:
                    return "❌ Failed to add income. Please try again."
        
        elif action == 'delete':
            return "🔄 Delete functionality requires specifying which transaction to delete. Please be more specific."
        
        elif action == 'edit':
            return "🔄 Edit functionality requires specifying which transaction to edit. Please be more specific."
        
        else:
            return "❓ I couldn't understand what you want to do. Please try rephrasing your request."
    
    except Exception as e:
        return f"❌ Error processing transaction: {str(e)}"

def show_dashboard(db):
    st.title("📊 Financial Dashboard")
    
    user_id = st.session_state.user['id']
    balance = db.get_balance(user_id)
    expenses = db.get_expenses(user_id, limit=100)
    income = db.get_income(user_id, limit=100)
    
    # Summary cards
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "💰 Current Balance", 
            f"Rp{balance['balance']:,.0f}",
            delta=f"Rp{balance['balance']:,.0f}"
        )
    
    with col2:
        st.metric(
            "📈 Total Income", 
            f"Rp{balance['total_income']:,.0f}"
        )
    
    with col3:
        st.metric(
            "📉 Total Expenses", 
            f"Rp{balance['total_expenses']:,.0f}"
        )
    
    with col4:
        savings_rate = (balance['balance'] / balance['total_income'] * 100) if balance['total_income'] > 0 else 0
        st.metric(
            "💾 Savings Rate", 
            f"{savings_rate:.1f}%"
        )
    
    st.divider()
    
    # Tabbed interface for transactions
    tab1, tab2 = st.tabs(["💸 Expenses Management", "💰 Income Management"])
    
    with tab1:
        st.subheader("💸 Expenses")
        
        if expenses:
            # Create a more detailed dataframe for expenses
            df_expenses = pd.DataFrame(expenses)
            
            # Display expenses with action buttons
            for idx, expense in enumerate(expenses[:20]):  # Show top 20
                with st.container():
                    col1, col2, col3, col4, col5, col6 = st.columns([2, 2, 1.5, 1.5, 1, 1])
                    
                    with col1:
                        st.write(f"**{expense['description']}**")
                        st.caption(f"📅 {expense['date']}")
                    
                    with col2:
                        st.write(f"💰 Rp{expense['amount']:,.0f}")
                        st.caption(f"🏷️ {expense['category'] or 'No category'}")
                    
                    with col3:
                        st.caption(f"💳 {expense['payment_method'] or 'No method'}")
                    
                    with col4:
                        st.caption(f"ID: {expense['id']}")
                    
                    with col5:
                        if st.button("✏️", key=f"edit_exp_{expense['id']}", help="Edit expense"):
                            st.session_state[f'editing_expense_{expense["id"]}'] = True
                            st.rerun()
                    
                    with col6:
                        if st.button("🗑️", key=f"del_exp_{expense['id']}", help="Delete expense"):
                            if db.delete_expense(expense['id'], user_id):
                                st.success(f"Deleted expense: {expense['description']}")
                                st.rerun()
                            else:
                                st.error("Failed to delete expense")
                
                # Edit form for this expense
                if st.session_state.get(f'editing_expense_{expense["id"]}', False):
                    with st.expander(f"✏️ Edit: {expense['description']}", expanded=True):
                        with st.form(f"edit_expense_form_{expense['id']}"):
                            col1, col2 = st.columns(2)
                            
                            with col1:
                                new_amount = st.number_input(
                                    "Amount (Rp)", 
                                    value=float(expense['amount']), 
                                    min_value=0.0, 
                                    step=1000.0,
                                    key=f"edit_amt_exp_{expense['id']}"
                                )
                                new_description = st.text_input(
                                    "Description", 
                                    value=expense['description'],
                                    key=f"edit_desc_exp_{expense['id']}"
                                )
                            
                            with col2:
                                categories = ["Food & Dining", "Transportation", "Shopping", "Entertainment",
                                             "Bills & Utilities", "Healthcare", "Education", "Travel", "Other"]
                                try:
                                    category_index = categories.index(expense['category']) if expense['category'] else 0
                                except ValueError:
                                    category_index = 8  # Default to "Other"
                                
                                new_category = st.selectbox(
                                    "Category", 
                                    categories,
                                    index=category_index,
                                    key=f"edit_cat_exp_{expense['id']}"
                                )
                                payment_methods = ["Cash", "Debit Card", "Credit Card", "Bank Transfer", "E-Wallet", "Other"]
                                try:
                                    payment_index = payment_methods.index(expense['payment_method']) if expense['payment_method'] else 0
                                except ValueError:
                                    payment_index = 5  # Default to "Other"
                                
                                new_payment_method = st.selectbox(
                                    "Payment Method", 
                                    payment_methods,
                                    index=payment_index,
                                    key=f"edit_pay_exp_{expense['id']}"
                                )
                            
                            try:
                                date_value = datetime.strptime(expense['date'], '%Y-%m-%d').date()
                            except (ValueError, TypeError):
                                date_value = datetime.now().date()
                            
                            new_date = st.date_input(
                                "Date", 
                                value=date_value,
                                key=f"edit_date_exp_{expense['id']}"
                            )
                            
                            col_save, col_cancel = st.columns(2)
                            
                            with col_save:
                                if st.form_submit_button("💾 Save Changes", use_container_width=True):
                                    success = db.update_expense(
                                        expense['id'], 
                                        user_id,
                                        amount=new_amount,
                                        description=new_description,
                                        category=new_category,
                                        payment_method=new_payment_method,
                                        date=new_date.strftime('%Y-%m-%d')
                                    )
                                    
                                    if success:
                                        st.success("✅ Expense updated successfully!")
                                        st.session_state[f'editing_expense_{expense["id"]}'] = False
                                        st.rerun()
                                    else:
                                        st.error("❌ Failed to update expense")
                            
                            with col_cancel:
                                if st.form_submit_button("❌ Cancel", use_container_width=True):
                                    st.session_state[f'editing_expense_{expense["id"]}'] = False
                                    st.rerun()
                
                st.divider()
        else:
            st.info("No expenses recorded yet")
    
    with tab2:
        st.subheader("💰 Income")
        
        if income:
            # Display income with action buttons
            for idx, inc in enumerate(income[:20]):  # Show top 20
                with st.container():
                    col1, col2, col3, col4, col5, col6 = st.columns([2, 2, 1.5, 1.5, 1, 1])
                    
                    with col1:
                        st.write(f"**{inc['description']}**")
                        st.caption(f"📅 {inc['date']}")
                    
                    with col2:
                        st.write(f"💰 Rp{inc['amount']:,.0f}")
                        st.caption(f"🏢 {inc['source'] or 'No source'}")
                    
                    with col3:
                        st.caption(f"ID: {inc['id']}")
                    
                    with col4:
                        st.write("")  # Empty space
                    
                    with col5:
                        if st.button("✏️", key=f"edit_inc_{inc['id']}", help="Edit income"):
                            st.session_state[f'editing_income_{inc["id"]}'] = True
                            st.rerun()
                    
                    with col6:
                        if st.button("🗑️", key=f"del_inc_{inc['id']}", help="Delete income"):
                            if db.delete_income(inc['id'], user_id):
                                st.success(f"Deleted income: {inc['description']}")
                                st.rerun()
                            else:
                                st.error("Failed to delete income")
                
                # Edit form for this income
                if st.session_state.get(f'editing_income_{inc["id"]}', False):
                    with st.expander(f"✏️ Edit: {inc['description']}", expanded=True):
                        with st.form(f"edit_income_form_{inc['id']}"):
                            col1, col2 = st.columns(2)
                            
                            with col1:
                                new_amount = st.number_input(
                                    "Amount (Rp)", 
                                    value=float(inc['amount']), 
                                    min_value=0.0, 
                                    step=1000.0,
                                    key=f"edit_amt_inc_{inc['id']}"
                                )
                                new_description = st.text_input(
                                    "Description", 
                                    value=inc['description'],
                                    key=f"edit_desc_inc_{inc['id']}"
                                )
                            
                            with col2:
                                sources = ["Salary", "Freelance", "Business", "Investment", "Gift", "Other"]
                                try:
                                    source_index = sources.index(inc['source']) if inc['source'] else 0
                                except ValueError:
                                    source_index = 5  # Default to "Other"
                                
                                new_source = st.selectbox(
                                    "Source", 
                                    sources,
                                    index=source_index,
                                    key=f"edit_src_inc_{inc['id']}"
                                )
                            
                            try:
                                date_value = datetime.strptime(inc['date'], '%Y-%m-%d').date()
                            except (ValueError, TypeError):
                                date_value = datetime.now().date()
                            
                            new_date = st.date_input(
                                "Date", 
                                value=date_value,
                                key=f"edit_date_inc_{inc['id']}"
                            )
                            
                            col_save, col_cancel = st.columns(2)
                            
                            with col_save:
                                if st.form_submit_button("💾 Save Changes", use_container_width=True):
                                    success = db.update_income(
                                        inc['id'], 
                                        user_id,
                                        amount=new_amount,
                                        description=new_description,
                                        source=new_source,
                                        date=new_date.strftime('%Y-%m-%d')
                                    )
                                    
                                    if success:
                                        st.success("✅ Income updated successfully!")
                                        st.session_state[f'editing_income_{inc["id"]}'] = False
                                        st.rerun()
                                    else:
                                        st.error("❌ Failed to update income")
                            
                            with col_cancel:
                                if st.form_submit_button("❌ Cancel", use_container_width=True):
                                    st.session_state[f'editing_income_{inc["id"]}'] = False
                                    st.rerun()
                
                st.divider()
        else:
            st.info("No income recorded yet")

def show_manual_entry(db):
    st.title("📝 Manual Entry")
    
    user_id = st.session_state.user['id']
    
    tab1, tab2 = st.tabs(["💸 Add Expense", "💰 Add Income"])
    
    with tab1:
        with st.form("expense_form"):
            st.subheader("Add New Expense")
            
            col1, col2 = st.columns(2)
            with col1:
                amount = st.number_input("Amount (Rp)", min_value=0.0, step=1000.0)
                description = st.text_input("Description")
            
            with col2:
                category = st.selectbox("Category", [
                    "Food & Dining", "Transportation", "Shopping", "Entertainment",
                    "Bills & Utilities", "Healthcare", "Education", "Travel", "Other"
                ])
                payment_method = st.selectbox("Payment Method", [
                    "Cash", "Debit Card", "Credit Card", "Bank Transfer", "E-Wallet", "Other"
                ])
            
            date = st.date_input("Date", datetime.now())
            
            if st.form_submit_button("Add Expense"):
                if amount > 0 and description:
                    success = db.add_expense(
                        user_id=user_id,
                        amount=amount,
                        description=description,
                        category=category,
                        payment_method=payment_method,
                        date=date.strftime('%Y-%m-%d')
                    )
                    
                    if success:
                        st.success(f"✅ Added expense: {description} - Rp{amount:,.0f}")
                    else:
                        st.error("❌ Failed to add expense")
                else:
                    st.error("Please fill in all required fields")
    
    with tab2:
        with st.form("income_form"):
            st.subheader("Add New Income")
            
            col1, col2 = st.columns(2)
            with col1:
                amount = st.number_input("Amount (Rp)", min_value=0.0, step=1000.0, key="income_amount")
                description = st.text_input("Description", key="income_desc")
            
            with col2:
                source = st.selectbox("Source", [
                    "Salary", "Freelance", "Business", "Investment", "Gift", "Other"
                ])
            
            date = st.date_input("Date", datetime.now(), key="income_date")
            
            if st.form_submit_button("Add Income"):
                if amount > 0 and description:
                    success = db.add_income(
                        user_id=user_id,
                        amount=amount,
                        description=description,
                        source=source,
                        date=date.strftime('%Y-%m-%d')
                    )
                    
                    if success:
                        st.success(f"✅ Added income: {description} - Rp{amount:,.0f}")
                    else:
                        st.error("❌ Failed to add income")
                else:
                    st.error("Please fill in all required fields")

def show_analytics(db):
    st.title("📈 Financial Analytics")
    
    user_id = st.session_state.user['id']
    expenses = db.get_expenses(user_id, limit=1000)
    income = db.get_income(user_id, limit=1000)
    
    if not expenses and not income:
        st.info("No data available for analytics. Start by adding some transactions!")
        return
    
    # Expense analysis
    if expenses:
        st.subheader("💸 Expense Analysis")
        
        df_expenses = pd.DataFrame(expenses)
        df_expenses['date'] = pd.to_datetime(df_expenses['date'])
        
        # Category breakdown
        col1, col2 = st.columns(2)
        
        with col1:
            category_sum = df_expenses.groupby('category')['amount'].sum().reset_index()
            fig_pie = px.pie(category_sum, values='amount', names='category', 
                           title="Expenses by Category")
            st.plotly_chart(fig_pie, use_container_width=True)
        
        with col2:
            # Monthly trend
            df_expenses['month'] = df_expenses['date'].dt.to_period('M')
            monthly_expenses = df_expenses.groupby('month')['amount'].sum().reset_index()
            monthly_expenses['month'] = monthly_expenses['month'].astype(str)
            
            fig_line = px.line(monthly_expenses, x='month', y='amount', 
                             title="Monthly Expense Trend")
            st.plotly_chart(fig_line, use_container_width=True)
    
    # Income analysis
    if income:
        st.subheader("💰 Income Analysis")
        
        df_income = pd.DataFrame(income)
        df_income['date'] = pd.to_datetime(df_income['date'])
        
        # Source breakdown
        col1, col2 = st.columns(2)
        
        with col1:
            source_sum = df_income.groupby('source')['amount'].sum().reset_index()
            fig_pie_income = px.pie(source_sum, values='amount', names='source', 
                                  title="Income by Source")
            st.plotly_chart(fig_pie_income, use_container_width=True)
        
        with col2:
            # Monthly income trend
            df_income['month'] = df_income['date'].dt.to_period('M')
            monthly_income = df_income.groupby('month')['amount'].sum().reset_index()
            monthly_income['month'] = monthly_income['month'].astype(str)
            
            fig_line_income = px.line(monthly_income, x='month', y='amount', 
                                    title="Monthly Income Trend")
            st.plotly_chart(fig_line_income, use_container_width=True)

if __name__ == "__main__":
    main()