import json
import random
import string
from pathlib import Path
import streamlit as st

# --- Page Configuration ---
st.set_page_config(
    page_title="SecureBank",
    page_icon="🏦",
    layout="centered"
)

# --- Custom CSS for styling ---
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #1E3A5F;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1rem;
        color: #6B7280;
        text-align: center;
        margin-bottom: 2rem;
    }
    .success-box {
        padding: 1rem;
        background-color: #D1FAE5;
        border-left: 4px solid #10B981;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    .error-box {
        padding: 1rem;
        background-color: #FEE2E2;
        border-left: 4px solid #EF4444;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    .info-card {
        padding: 1.5rem;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 1rem;
        color: white;
        margin: 1rem 0;
    }
    .balance-display {
        font-size: 2rem;
        font-weight: 700;
        color: #10B981;
    }
    .stButton > button {
        width: 100%;
        border-radius: 0.5rem;
        padding: 0.75rem;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)


# --- Bank Class ---
class Bank:
    database = "database.json"
    data = []

    if Path(database).exists():
        with open(database) as fs:
            content = fs.read()
            if content.strip():
                data = json.loads(content)

    @classmethod
    def _update(cls):
        with open(cls.database, 'w') as fs:
            fs.write(json.dumps(cls.data, indent=2))

    @classmethod
    def _generate_account_number(cls):
        alpha = random.choices(string.ascii_uppercase, k=4)
        num = random.choices(string.digits, k=8)
        acc = alpha + num
        random.shuffle(acc)
        return "".join(acc)

    @classmethod
    def create_user(cls, name, age, email, pin):
        if age < 12:
            return False, "Age must be 12 or above."
        if len(str(pin)) != 4:
            return False, "PIN must be exactly 4 digits."
        
        account_no = cls._generate_account_number()
        info = {
            "name": name,
            "age": age,
            "email": email,
            "AccountNo.": account_no,
            "pin": pin,
            "balance": 0
        }
        cls.data.append(info)
        cls._update()
        return True, account_no

    @classmethod
    def get_user(cls, accno, pin):
        for user in cls.data:
            if user['AccountNo.'] == accno and user['pin'] == pin:
                return user
        return None

    @classmethod
    def deposit_money(cls, accno, pin, amount):
        user = cls.get_user(accno, pin)
        if not user:
            return False, "Invalid account number or PIN."
        if amount <= 0:
            return False, "Amount must be positive."
        user['balance'] += amount
        cls._update()
        return True, user['balance']

    @classmethod
    def withdraw_money(cls, accno, pin, amount):
        user = cls.get_user(accno, pin)
        if not user:
            return False, "Invalid account number or PIN."
        if amount <= 0:
            return False, "Amount must be positive."
        if amount > user['balance']:
            return False, "Insufficient balance."
        user['balance'] -= amount
        cls._update()
        return True, user['balance']

    @classmethod
    def update_details(cls, accno, pin, new_name=None, new_email=None, new_pin=None):
        user = cls.get_user(accno, pin)
        if not user:
            return False, "Invalid account number or PIN."
        if new_name:
            user['name'] = new_name
        if new_email:
            user['email'] = new_email
        if new_pin and len(str(new_pin)) == 4:
            user['pin'] = new_pin
        cls._update()
        return True, "Details updated successfully."

    @classmethod
    def delete_account(cls, accno, pin):
        user = cls.get_user(accno, pin)
        if not user:
            return False, "Invalid account number or PIN."
        cls.data.remove(user)
        cls._update()
        return True, "Account deleted successfully."


# --- UI Components ---
def show_header():
    st.markdown('<p class="main-header">🏦 SecureBank</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Your trusted digital banking partner</p>', unsafe_allow_html=True)


def create_account_page():
    st.header("📝 Create New Account")
    
    with st.form("create_account_form"):
        name = st.text_input("Full Name", placeholder="John Doe")
        col1, col2 = st.columns(2)
        with col1:
            age = st.number_input("Age", min_value=1, max_value=120, value=18)
        with col2:
            pin = st.number_input("4-Digit PIN", min_value=1000, max_value=9999, value=1234)
        email = st.text_input("Email Address", placeholder="john@example.com")
        
        submitted = st.form_submit_button("Create Account", type="primary")
        
        if submitted:
            if not name or not email:
                st.error("Please fill in all fields.")
            else:
                success, result = Bank.create_user(name, age, email, pin)
                if success:
                    st.success(f"Account created successfully!")
                    st.markdown(f"""
                    <div class="info-card">
                        <h3>🎉 Welcome, {name}!</h3>
                        <p>Your account number is:</p>
                        <h2 style="letter-spacing: 2px;">{result}</h2>
                        <p style="font-size: 0.9rem; opacity: 0.8;">Please save this number securely.</p>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.error(result)


def deposit_page():
    st.header("💰 Deposit Money")
    
    with st.form("deposit_form"):
        accno = st.text_input("Account Number", placeholder="Enter your account number")
        pin = st.number_input("PIN", min_value=1000, max_value=9999, value=1000)
        amount = st.number_input("Amount to Deposit ($)", min_value=1, value=100)
        
        submitted = st.form_submit_button("Deposit", type="primary")
        
        if submitted:
            success, result = Bank.deposit_money(accno, pin, amount)
            if success:
                st.success(f"Deposit successful!")
                st.markdown(f'<p class="balance-display">New Balance: ${result:,.2f}</p>', unsafe_allow_html=True)
            else:
                st.error(result)


def withdraw_page():
    st.header("💸 Withdraw Money")
    
    with st.form("withdraw_form"):
        accno = st.text_input("Account Number", placeholder="Enter your account number")
        pin = st.number_input("PIN", min_value=1000, max_value=9999, value=1000)
        amount = st.number_input("Amount to Withdraw ($)", min_value=1, value=100)
        
        submitted = st.form_submit_button("Withdraw", type="primary")
        
        if submitted:
            success, result = Bank.withdraw_money(accno, pin, amount)
            if success:
                st.success(f"Withdrawal successful!")
                st.markdown(f'<p class="balance-display">Remaining Balance: ${result:,.2f}</p>', unsafe_allow_html=True)
            else:
                st.error(result)


def account_details_page():
    st.header("👤 Account Details")
    
    with st.form("details_form"):
        accno = st.text_input("Account Number", placeholder="Enter your account number")
        pin = st.number_input("PIN", min_value=1000, max_value=9999, value=1000)
        
        submitted = st.form_submit_button("View Details", type="primary")
        
        if submitted:
            user = Bank.get_user(accno, pin)
            if user:
                st.markdown(f"""
                <div class="info-card">
                    <h2>👋 Hello, {user['name']}!</h2>
                </div>
                """, unsafe_allow_html=True)
                
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Account Number", user['AccountNo.'])
                    st.metric("Age", user['age'])
                with col2:
                    st.metric("Balance", f"${user['balance']:,.2f}")
                    st.metric("Email", user['email'])
            else:
                st.error("Invalid account number or PIN.")


def update_details_page():
    st.header("✏️ Update Details")
    
    st.info("You can update your name, email, and PIN. Account number, age, and balance cannot be changed.")
    
    with st.form("update_form"):
        accno = st.text_input("Account Number", placeholder="Enter your account number")
        pin = st.number_input("Current PIN", min_value=1000, max_value=9999, value=1000)
        
        st.divider()
        st.subheader("New Details (leave blank to keep current)")
        
        new_name = st.text_input("New Name", placeholder="Leave blank to keep current")
        new_email = st.text_input("New Email", placeholder="Leave blank to keep current")
        new_pin = st.text_input("New PIN (4 digits)", placeholder="Leave blank to keep current")
        
        submitted = st.form_submit_button("Update Details", type="primary")
        
        if submitted:
            new_pin_int = int(new_pin) if new_pin and new_pin.isdigit() and len(new_pin) == 4 else None
            success, result = Bank.update_details(
                accno, pin,
                new_name if new_name else None,
                new_email if new_email else None,
                new_pin_int
            )
            if success:
                st.success(result)
            else:
                st.error(result)


def delete_account_page():
    st.header("🗑️ Delete Account")
    
    st.warning("⚠️ This action is irreversible. Your account and all data will be permanently deleted.")
    
    with st.form("delete_form"):
        accno = st.text_input("Account Number", placeholder="Enter your account number")
        pin = st.number_input("PIN", min_value=1000, max_value=9999, value=1000)
        confirm = st.checkbox("I understand this action cannot be undone")
        
        submitted = st.form_submit_button("Delete Account", type="primary")
        
        if submitted:
            if not confirm:
                st.error("Please confirm that you understand this action cannot be undone.")
            else:
                success, result = Bank.delete_account(accno, pin)
                if success:
                    st.success(result)
                else:
                    st.error(result)


# --- Main App ---
def main():
    show_header()
    
    # Sidebar navigation
    st.sidebar.title("Navigation")
    page = st.sidebar.radio(
        "Select an option:",
        [
            "🏠 Home",
            "📝 Create Account",
            "💰 Deposit",
            "💸 Withdraw",
            "👤 Account Details",
            "✏️ Update Details",
            "🗑️ Delete Account"
        ]
    )
    
    st.sidebar.divider()
    st.sidebar.markdown("---")
    st.sidebar.markdown("**SecureBank** v1.0")
    st.sidebar.markdown("Built with ❤️ using Streamlit")
    
    # Page routing
    if page == "🏠 Home":
        st.markdown("""
        ### Welcome to SecureBank! 👋
        
        Use the sidebar to navigate through different banking operations:
        
        - **Create Account** - Open a new bank account
        - **Deposit** - Add money to your account
        - **Withdraw** - Take money from your account
        - **Account Details** - View your account information
        - **Update Details** - Modify your profile
        - **Delete Account** - Close your account
        """)
        
        # Quick stats
        total_accounts = len(Bank.data)
        total_balance = sum(user['balance'] for user in Bank.data)
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Total Accounts", total_accounts)
        with col2:
            st.metric("Total Deposits", f"${total_balance:,.2f}")
            
    elif page == "📝 Create Account":
        create_account_page()
    elif page == "💰 Deposit":
        deposit_page()
    elif page == "💸 Withdraw":
        withdraw_page()
    elif page == "👤 Account Details":
        account_details_page()
    elif page == "✏️ Update Details":
        update_details_page()
    elif page == "🗑️ Delete Account":
        delete_account_page()


if __name__ == "__main__":
    main()