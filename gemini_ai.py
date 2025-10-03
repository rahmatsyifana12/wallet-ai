import google.generativeai as genai
import json
import re
from datetime import datetime
from typing import Dict, Any, Optional

class GeminiChatbot:
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-2.5-flash')
        
    def parse_transaction(self, user_input: str) -> Dict[str, Any]:
        """Parse natural language input into structured transaction data"""
        
        prompt = f"""
        You are a financial assistant that parses natural language into structured transaction data.
        
        Parse the following user input into a JSON structure. Determine if it's an expense or income transaction.
        
        User input: "{user_input}"
        
        Return ONLY a valid JSON object with this structure:
        {{
            "type": "expense" or "income",
            "amount": numeric_value,
            "description": "brief description",
            "category": "category if expense" or null,
            "source": "source if income" or null,
            "payment_method": "payment method if expense" or null,
            "date": "YYYY-MM-DD" or "today" if not specified,
            "action": "add", "edit", or "delete",
            "confidence": 0.0 to 1.0
        }}
        
        Examples:
        - "I bought KFC for Rp100000 using debit card" → expense
        - "I received salary Rp5000000" → income
        - "Delete my last coffee expense" → action: delete
        - "Update my grocery expense to Rp150000" → action: edit
        
        If the input is unclear or not transaction-related, set confidence to 0.0.
        For Indonesian Rupiah, extract numeric value (remove "Rp" and commas).
        """
        
        try:
            response = self.model.generate_content(prompt)
            
            # Extract JSON from response
            json_match = re.search(r'\{.*\}', response.text, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
                
                # Process date
                if result.get('date') == 'today':
                    result['date'] = datetime.now().strftime('%Y-%m-%d')
                
                return result
            else:
                return {"confidence": 0.0, "error": "Could not parse response"}
                
        except Exception as e:
            return {"confidence": 0.0, "error": str(e)}
    
    def handle_user_query(self, user_input: str, user_data: Dict[str, Any]) -> str:
        """Handle general user queries about their finances"""
        
        # Get recent transactions for context
        recent_expenses = user_data.get('recent_expenses', [])
        recent_income = user_data.get('recent_income', [])
        balance = user_data.get('balance', {})
        
        context = f"""
        User's financial context:
        - Current balance: Rp{balance.get('balance', 0):,.0f}
        - Total income: Rp{balance.get('total_income', 0):,.0f}
        - Total expenses: Rp{balance.get('total_expenses', 0):,.0f}
        
        Recent expenses (last 5):
        {json.dumps(recent_expenses[:5], indent=2) if recent_expenses else "No recent expenses"}
        
        Recent income (last 5):
        {json.dumps(recent_income[:5], indent=2) if recent_income else "No recent income"}
        """
        
        prompt = f"""
        You are a helpful financial assistant. Answer the user's question based on their financial data.
        Be conversational, helpful, and provide insights when appropriate.
        
        {context}
        
        User question: "{user_input}"
        
        Provide a helpful response in a conversational tone. If the user is asking about adding/editing/deleting transactions, 
        let them know they can use natural language like "I bought coffee for Rp25000" or "I received bonus Rp1000000".
        """
        
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            return f"Sorry, I encountered an error: {str(e)}"
    
    def get_financial_insights(self, user_data: Dict[str, Any]) -> str:
        """Generate financial insights and recommendations"""
        
        balance = user_data.get('balance', {})
        recent_expenses = user_data.get('recent_expenses', [])
        recent_income = user_data.get('recent_income', [])
        
        prompt = f"""
        Analyze the following financial data and provide insights and recommendations:
        
        Balance Summary:
        - Current balance: Rp{balance.get('balance', 0):,.0f}
        - Total income: Rp{balance.get('total_income', 0):,.0f}
        - Total expenses: Rp{balance.get('total_expenses', 0):,.0f}
        
        Recent transactions:
        Expenses: {json.dumps(recent_expenses[:10], indent=2) if recent_expenses else "No expenses"}
        Income: {json.dumps(recent_income[:10], indent=2) if recent_income else "No income"}
        
        Provide:
        1. Financial health assessment
        2. Spending pattern analysis
        3. Practical recommendations
        4. Areas for improvement
        
        Keep it concise and actionable.
        """
        
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            return f"Unable to generate insights: {str(e)}"
    
    def categorize_expense(self, description: str) -> str:
        """Automatically categorize an expense based on description"""
        
        prompt = f"""
        Categorize this expense description into one of these categories:
        - Food & Dining
        - Transportation
        - Shopping
        - Entertainment
        - Bills & Utilities
        - Healthcare
        - Education
        - Travel
        - Other
        
        Description: "{description}"
        
        Return only the category name.
        """
        
        try:
            response = self.model.generate_content(prompt)
            category = response.text.strip()
            
            # Validate category
            valid_categories = [
                "Food & Dining", "Transportation", "Shopping", "Entertainment",
                "Bills & Utilities", "Healthcare", "Education", "Travel", "Other"
            ]
            
            if category in valid_categories:
                return category
            else:
                return "Other"
                
        except Exception:
            return "Other"
