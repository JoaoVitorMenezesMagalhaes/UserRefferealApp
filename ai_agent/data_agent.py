import os
import pandas as pd
import google.generativeai as genai
from sqlalchemy import create_engine, text
from datetime import datetime, timedelta
import numpy as np
from dotenv import load_dotenv

load_dotenv()

class ReferralDataAgent:
    def __init__(self):
        # Configure Gemini API
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            raise ValueError("GEMINI_API_KEY environment variable is required")
        
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-2.5-pro')
        
        # Database connection
        self.db_url = "postgresql://postgres:password@localhost:5432/referral_db"
        self.engine = create_engine(self.db_url)
    
    def get_data(self):
        """Fetch data from PostgreSQL database"""
        query = """
        SELECT 
            u.id as user_id,
            u.email,
            u.referral_code,
            u.created_at as signup_date,
            COUNT(r.id) as referral_count,
            r.timestamp as referral_date
        FROM users u
        LEFT JOIN referrals r ON u.id = r.referrer_id
        GROUP BY u.id, u.email, u.referral_code, u.created_at, r.timestamp
        ORDER BY u.created_at
        """
        
        return pd.read_sql(query, self.engine)
    
    def calculate_metrics(self, df):
        """Calculate key referral metrics"""
        metrics = {}
        
        # Basic counts
        total_users = len(df['user_id'].unique())
        total_referrals = df['referral_count'].sum()
        
        # Conversion rate
        users_with_referrals = len(df[df['referral_count'] > 0]['user_id'].unique())
        conversion_rate = (users_with_referrals / total_users * 100) if total_users > 0 else 0
        
        # Average referrals per user
        avg_referrals = total_referrals / total_users if total_users > 0 else 0
        
        # Recent activity (last 30 days)
        thirty_days_ago = datetime.now() - timedelta(days=30)
        recent_referrals = df[df['referral_date'] >= thirty_days_ago]['referral_count'].sum()
        
        # Growth trend (simple linear regression)
        if len(df) > 1:
            df_sorted = df.sort_values('signup_date')
            df_sorted['days_since_start'] = (df_sorted['signup_date'] - df_sorted['signup_date'].min()).dt.days
            x = df_sorted['days_since_start'].values
            y = df_sorted['referral_count'].cumsum().values

            # Remove NaN/inf values
            mask = np.isfinite(x) & np.isfinite(y)
            x, y = x[mask], y[mask]
            
            if len(x) > 1 and np.std(x) > 0 and np.std(y) > 0:
                slope = np.polyfit(x, y, 1)[0]
                growth_rate = slope * 30
            else:
                growth_rate = 0
        else:
            growth_rate = 0
        
        # Churn risk (users who signed up but never made referrals)
        users_without_referrals = len(df[df['referral_count'] == 0])
        churn_risk = (users_without_referrals / total_users * 100) if total_users > 0 else 0
        
        metrics = {
            'total_users': total_users,
            'total_referrals': total_referrals,
            'conversion_rate': round(conversion_rate, 2),
            'avg_referrals_per_user': round(avg_referrals, 2),
            'recent_referrals_30d': recent_referrals,
            'monthly_growth_rate': round(growth_rate, 2),
            'churn_risk_percentage': round(churn_risk, 2)
        }
        
        return metrics
    
    def generate_forecast(self, metrics):
        """Generate simple forecast for next month"""
        current_referrals = metrics['total_referrals']
        growth_rate = metrics['monthly_growth_rate']
        
        next_month_forecast = current_referrals + growth_rate
        
        return {
            'current_referrals': current_referrals,
            'next_month_forecast': round(next_month_forecast, 0),
            'growth_rate': growth_rate
        }
    
    def ask_question(self, question: str):
        """Answer natural language questions about referral data"""
        try:
            # Get data and calculate metrics
            df = self.get_data()
            metrics = self.calculate_metrics(df)
            forecast = self.generate_forecast(metrics)
            
            # Prepare context for AI
            context = f"""
            Referral Program Analytics Data:
            
            Current Metrics:
            - Total Users: {metrics['total_users']}
            - Total Referrals: {metrics['total_referrals']}
            - Conversion Rate: {metrics['conversion_rate']}%
            - Average Referrals per User: {metrics['avg_referrals_per_user']}
            - Recent Referrals (30 days): {metrics['recent_referrals_30d']}
            - Monthly Growth Rate: {metrics['monthly_growth_rate']} referrals/month
            - Churn Risk: {metrics['churn_risk_percentage']}% of users haven't made referrals
            
            Forecast:
            - Current Referrals: {forecast['current_referrals']}
            - Next Month Forecast: {forecast['next_month_forecast']}
            - Growth Rate: {forecast['growth_rate']} referrals/month
            
            Question: {question}
            
            Please provide a concise, data-driven answer based on the metrics above.
            """
            
            response = self.model.generate_content(context)
            return response.text
            
        except Exception as e:
            return f"Error analyzing data: {str(e)}"
    
    def get_summary_report(self):
        """Generate a comprehensive summary report"""
        df = self.get_data()
        metrics = self.calculate_metrics(df)
        forecast = self.generate_forecast(metrics)
        
        report = f"""
        📊 REFERRAL PROGRAM ANALYTICS REPORT
        =====================================
        
        📈 KEY METRICS:
        • Total Users: {metrics['total_users']}
        • Total Referrals: {metrics['total_referrals']}
        • Conversion Rate: {metrics['conversion_rate']}%
        • Average Referrals per User: {metrics['avg_referrals_per_user']}
        
        📅 RECENT ACTIVITY:
        • Referrals in Last 30 Days: {metrics['recent_referrals_30d']}
        • Monthly Growth Rate: {metrics['monthly_growth_rate']} referrals/month
        
        🎯 PERFORMANCE INSIGHTS:
        • Churn Risk: {metrics['churn_risk_percentage']}% of users haven't made referrals
        • Next Month Forecast: {forecast['next_month_forecast']} total referrals
        
        💡 RECOMMENDATIONS:
        """
        
        # Add AI-generated recommendations
        recommendations = self.ask_question(
            "Based on these metrics, what are 3 specific recommendations to improve referral performance?"
        )
        
        report += f"\n{recommendations}"
        
        return report

def main():
    """Interactive CLI for the data agent"""
    agent = ReferralDataAgent()
    
    print("🤖 Referral Data Agent")
    print("=" * 50)
    print("Ask questions about your referral program data!")
    print("Type 'report' for a full summary, 'quit' to exit.")
    print()
    
    while True:
        try:
            question = input("❓ Your question: ").strip()
            
            if question.lower() in ['quit', 'exit', 'q']:
                print("👋 Goodbye!")
                break
            elif question.lower() == 'report':
                print("\n" + agent.get_summary_report())
            elif question:
                answer = agent.ask_question(question)
                print(f"\n🤖 Answer: {answer}")
            else:
                print("Please enter a question or command.")
            
            print("\n" + "-" * 50 + "\n")
            
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    main()
