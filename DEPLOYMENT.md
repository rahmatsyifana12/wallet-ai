# 🚀 Deployment Guide - Streamlit Cloud

This guide will help you deploy your AI Wallet Assistant to Streamlit Cloud.

## Prerequisites

1. **GitHub Account**: You need a GitHub account
2. **Gemini API Key**: Get your API key from [Google AI Studio](https://makersuite.google.com/app/apikey)
3. **Streamlit Cloud Account**: Sign up at [share.streamlit.io](https://share.streamlit.io)

## Step-by-Step Deployment

### 1. Prepare Your Repository

1. **Create a GitHub Repository**:
   ```bash
   git init
   git add .
   git commit -m "Initial commit: AI Wallet Assistant"
   git branch -M main
   git remote add origin https://github.com/yourusername/wallet-ai.git
   git push -u origin main
   ```

2. **Ensure Required Files**:
   - ✅ `requirements.txt` - Dependencies
   - ✅ `main.py` - Main application
   - ✅ `database.py` - Database operations
   - ✅ `gemini_ai.py` - AI integration
   - ✅ `.streamlit/config.toml` - Streamlit configuration
   - ✅ `README.md` - Documentation

### 2. Deploy to Streamlit Cloud

1. **Go to Streamlit Cloud**:
   - Visit [share.streamlit.io](https://share.streamlit.io)
   - Sign in with your GitHub account

2. **Create New App**:
   - Click "New app"
   - Select your repository: `yourusername/wallet-ai`
   - Main file path: `main.py`
   - App URL: Choose a custom URL (optional)

3. **Configure Secrets**:
   - In your app dashboard, click "Settings" → "Secrets"
   - Add your secrets in TOML format:
   ```toml
   GEMINI_API_KEY = "your_actual_gemini_api_key_here"
   ```

4. **Deploy**:
   - Click "Deploy!"
   - Wait for the deployment to complete

### 3. Post-Deployment

1. **Test Your App**:
   - Visit your app URL
   - Test all features: registration, login, transactions, chatbot
   - Verify API key is loaded from secrets

2. **Monitor Logs**:
   - Check the deployment logs for any errors
   - Monitor app performance

## Important Notes

### 🔒 Security
- **Never commit API keys** to your repository
- **Use Streamlit secrets** for sensitive information
- **Database file** (`wallet.db`) will be recreated on each deployment

### 📊 Database Persistence
- **SQLite limitations**: Data will be lost on app restarts
- **For production**: Consider upgrading to PostgreSQL or other cloud database
- **Current setup**: Good for demo and testing purposes

### 🔧 Configuration Files

**`.streamlit/config.toml`**:
```toml
[theme]
primaryColor = "#FF6B6B"
backgroundColor = "#FFFFFF"
secondaryBackgroundColor = "#F0F2F6"
textColor = "#262730"

[server]
headless = true
port = 8501

[browser]
gatherUsageStats = false
```

### 📦 Dependencies
Make sure your `requirements.txt` includes:
```
streamlit>=1.28.0
google-generativeai>=0.3.0
pandas>=2.2.0
plotly>=5.17.0
python-dateutil>=2.8.0
bcrypt>=4.0.0
```

## Troubleshooting

### Common Issues:

1. **Import Errors**:
   - Check `requirements.txt` has all dependencies
   - Verify Python version compatibility

2. **API Key Issues**:
   - Ensure secrets are properly configured
   - Check API key format and validity

3. **Database Errors**:
   - SQLite will create new database on each deployment
   - Users need to re-register after redeployments

4. **Memory Issues**:
   - Streamlit Cloud has memory limits
   - Optimize data loading and caching

### Performance Tips:

1. **Use Caching**:
   - `@st.cache_resource` for database connections
   - `@st.cache_data` for data processing

2. **Optimize Queries**:
   - Limit database queries
   - Use pagination for large datasets

3. **Minimize Dependencies**:
   - Only include necessary packages
   - Use specific version ranges

## Updating Your App

1. **Push Changes**:
   ```bash
   git add .
   git commit -m "Update: description of changes"
   git push origin main
   ```

2. **Auto-Deploy**:
   - Streamlit Cloud automatically redeploys on git push
   - Monitor deployment status in dashboard

## Support

- **Streamlit Docs**: [docs.streamlit.io](https://docs.streamlit.io)
- **Community Forum**: [discuss.streamlit.io](https://discuss.streamlit.io)
- **GitHub Issues**: Create issues in your repository

---

🎉 **Your AI Wallet Assistant is now live and accessible to users worldwide!**
