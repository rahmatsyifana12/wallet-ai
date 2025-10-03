# 💰 AI Wallet Assistant

An intelligent wallet web application with natural language chatbot functionality built with Python, Streamlit, and Google Gemini AI.

## Features

- 💬 **Natural Language Processing**: Add transactions using conversational language
- 🔐 **User Authentication**: Secure registration and login system
- 📊 **Real-time Dashboard**: View your financial status at a glance
- 📈 **Analytics & Insights**: Visualize spending patterns and get AI-powered insights
- 💸 **Expense Management**: Track and categorize your expenses
- 💰 **Income Tracking**: Monitor your income sources
- 🤖 **AI-Powered Categorization**: Automatic expense categorization

## Example Commands

- "I bought coffee for Rp25000 using cash"
- "I received salary Rp5000000 today"
- "Today I bought KFC for Rp100000 using debit card"
- "I got freelance payment Rp2000000"

## Tech Stack

- **Backend**: Python, SQLite
- **Frontend**: Streamlit
- **AI**: Google Gemini Pro
- **Visualization**: Plotly
- **Authentication**: bcrypt

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd wallet-ai
```

2. Create and activate virtual environment:
```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Get your Gemini API key:
   - Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
   - Create a new API key
   - Copy the key for use in the application

5. Run the application:
```bash
streamlit run main.py
```

## Deployment

### Deploy to Streamlit Cloud

1. **Push to GitHub**:
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git push origin main
   ```

2. **Deploy on Streamlit Cloud**:
   - Go to [share.streamlit.io](https://share.streamlit.io)
   - Connect your GitHub repository
   - Set main file: `main.py`
   - Add your Gemini API key in app secrets

3. **Configure Secrets**:
   ```toml
   GEMINI_API_KEY = "your_api_key_here"
   ```

For detailed deployment instructions, see [DEPLOYMENT.md](DEPLOYMENT.md).

## Usage

1. **Setup**: Enter your Gemini API key in the sidebar
2. **Register**: Create a new account or login with existing credentials
3. **Chat**: Use natural language to add transactions
4. **Dashboard**: View your financial overview
5. **Analytics**: Explore spending patterns and insights

## Project Structure

```
wallet-ai/
├── main.py              # Main Streamlit application
├── database.py          # Database models and operations
├── gemini_ai.py         # Gemini AI integration
├── requirements.txt     # Python dependencies
├── README.md           # Project documentation
└── wallet.db           # SQLite database (created automatically)
```

## Database Schema

### Users Table
- id (Primary Key)
- username (Unique)
- email (Unique)
- password_hash
- created_at

### Expenses Table
- id (Primary Key)
- user_id (Foreign Key)
- amount
- description
- category
- payment_method
- date
- created_at

### Income Table
- id (Primary Key)
- user_id (Foreign Key)
- amount
- description
- source
- date
- created_at

## API Key Security

⚠️ **Important**: Never commit your API keys to version control. The application stores the API key in session state for the duration of your session only.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is licensed under the MIT License.

## Support

If you encounter any issues or have questions, please create an issue in the repository.
