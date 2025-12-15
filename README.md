# DecisioAI - Your AI-Powered CFO

DecisioAI is a next-generation financial intelligence platform designed to replace static dashboards with a proactive, agentic AI CFO. It helps business owners track finances, simulate decisions, and receive real-time alerts without needing a finance degree.

## 🚀 Key Features

### 1. **AI-Driven Dashboard**
- **Real-Time Metrics**: Automatically calculates Revenue, Expenses, Net Profit, and Cash Runway.
- **AI Insights**: Context-aware analysis of your financial health (e.g., "Your runway is critical (< 30 days)").
- **Smart Visuals**: Severity-based color coding for immediate attention.

### 2. **Proactive Alert System**
- **Automatic Monitoring**: The AI CFO watches your data 24/7.
- **Instant Alerts**:
    - 🚨 **Low Cash Runway**: Triggers when cash < 30 days.
    - 📉 **Negative Profit**: Warns when running at a loss.
    - ℹ️ **Expense Spikes**: Detects unusual spending anomalies.
- **Acknowledge Flow**: Dismiss alerts directly from the dashboard.

### 3. **Financial Simulator**
- **"What-If" Analysis**: Simulate business decisions before making them.
- **Scenarios**:
    - "What if I raise prices by 10%?"
    - "Can I afford to hire a new developer?"
    - "What happens if I cut marketing spend?"
- **Risk Assessment**: AI predicts the outcome and assigns a Risk Score (Low, Medium, High).

### 4. **AI Business Advisor**
- **Chat Interface**: Ask complex financial questions in plain English.
- **Contextual Awareness**: The AI knows your specific business context, industry, and recent transactions.

## 🛠️ Tech Stack

### Backend
- **FastAPI**: High-performance Python framework.
- **SQLAlchemy & SQLite**: Robust ORM and database.
- **Pandas**: Advanced data analytics and runway calculation.
- **Google Gemini 1.5 Flash**: The brain behind the AI insights and simulations.

### Frontend
- **Next.js 14**: React framework for production-grade UI.
- **Tailwind CSS**: Modern styling with clean, professional aesthetics.
- **Recharts**: Interactive financial charts.
- **Clerk**: Secure authentication and user management.

## 📦 Installation

### Prerequisites
- Python 3.9+
- Node.js 18+
- Google Gemini API Key

### Backend Setup
```bash
cd backend
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate
pip install -r requirements.txt
# Create .env file with DATABASE_URL, GEMINI_API_KEY, CLERK_ISSUER
uvicorn app.main:app --reload
```

### Frontend Setup
```bash
cd frontend
npm install
# Create .env.local with NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY
npm run dev
```

## 🛡️ License
MIT
