import mysql.connector
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from datetime import datetime, timedelta

def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="retail_analytics"
    )

def prepare_ml_data():
    """Prepare data for machine learning"""
    conn = get_db_connection()
    
    query = """
    SELECT 
        s.sale_date,
        DAYOFWEEK(s.sale_date) as day_of_week,
        MONTH(s.sale_date) as month,
        p.category,
        p.price,
        c.region,
        s.quantity,
        s.total_amount
    FROM sales s
    JOIN products p ON s.product_id = p.product_id
    JOIN customers c ON s.customer_id = c.customer_id
    ORDER BY s.sale_date
    """
    
    df = pd.read_sql(query, conn)
    conn.close()
    
    df['sale_date'] = pd.to_datetime(df['sale_date'])
    
    daily_sales = df.groupby('sale_date').agg({
        'total_amount': 'sum',
        'quantity': 'sum'
    }).reset_index()
    
    daily_sales['day_of_week'] = daily_sales['sale_date'].dt.dayofweek
    daily_sales['day_of_month'] = daily_sales['sale_date'].dt.day
    daily_sales['month'] = daily_sales['sale_date'].dt.month
    
    return daily_sales, df

def sales_prediction_model(daily_sales):
    """Build sales prediction model"""
    print("🤖 BUILDING SALES PREDICTION MODEL...")
    
    features = ['day_of_week', 'day_of_month', 'month']
    X = daily_sales[features]
    y = daily_sales['total_amount']
   
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
   
    models = {
        'Linear Regression': LinearRegression(),
        'Random Forest': RandomForestRegressor(n_estimators=100, random_state=42)
    }
    
    results = {}
    
    for name, model in models.items():
        print(f"\n📊 Training {name}...")

        model.fit(X_train, y_train)
  
        y_pred = model.predict(X_test)
     
        mae = mean_absolute_error(y_test, y_pred)
        mse = mean_squared_error(y_test, y_pred)
        r2 = r2_score(y_test, y_pred)
        
        results[name] = {
            'model': model,
            'mae': mae,
            'mse': mse,
            'r2': r2,
            'predictions': y_pred
        }
        
        print(f"✅ {name} Results:")
        print(f"   - Mean Absolute Error: ${mae:.2f}")
        print(f"   - Mean Squared Error: ${mse:.2f}")
        print(f"   - R² Score: {r2:.4f}")
    
    return results, X_test, y_test

def plot_predictions(results, X_test, y_test, daily_sales):
    """Visualize prediction results"""
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    fig.suptitle('Machine Learning: Sales Prediction Results', fontsize=16, fontweight='bold')
    
    lr_pred = results['Linear Regression']['predictions']
    axes[0, 0].scatter(y_test, lr_pred, alpha=0.7)
    axes[0, 0].plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], 'r--', lw=2)
    axes[0, 0].set_xlabel('Actual Sales ($)')
    axes[0, 0].set_ylabel('Predicted Sales ($)')
    axes[0, 0].set_title('Linear Regression: Actual vs Predicted')
   
    rf_pred = results['Random Forest']['predictions']
    axes[0, 1].scatter(y_test, rf_pred, alpha=0.7, color='green')
    axes[0, 1].plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], 'r--', lw=2)
    axes[0, 1].set_xlabel('Actual Sales ($)')
    axes[0, 1].set_ylabel('Predicted Sales ($)')
    axes[0, 1].set_title('Random Forest: Actual vs Predicted')
    
    model_names = list(results.keys())
    r2_scores = [results[name]['r2'] for name in model_names]
    axes[1, 0].bar(model_names, r2_scores, color=['blue', 'green'])
    axes[1, 0].set_ylabel('R² Score')
    axes[1, 0].set_title('Model Performance Comparison (R² Score)')
    axes[1, 0].set_ylim(0, 1)
   
    axes[1, 1].plot(daily_sales['sale_date'], daily_sales['total_amount'], marker='o')
    axes[1, 1].set_xlabel('Date')
    axes[1, 1].set_ylabel('Daily Sales ($)')
    axes[1, 1].set_title('Daily Sales Trend')
    axes[1, 1].tick_params(axis='x', rotation=45)
    
    plt.tight_layout()
    plt.savefig('ml_sales_prediction.png', dpi=300, bbox_inches='tight')
    plt.show()

if __name__ == "__main__":
    print("🚀 STARTING MACHINE LEARNING ANALYSIS...")
   
    daily_sales, raw_data = prepare_ml_data()
    
    print(f"📊 Dataset Overview:")
    print(f"   - Total daily records: {len(daily_sales)}")
    print(f"   - Date range: {daily_sales['sale_date'].min()} to {daily_sales['sale_date'].max()}")
    print(f"   - Average daily sales: ${daily_sales['total_amount'].mean():.2f}")
    
    results, X_test, y_test = sales_prediction_model(daily_sales)
    
    plot_predictions(results, X_test, y_test, daily_sales)
    
    print("\n🎉 MACHINE LEARNING COMPLETED!")
    print("✅ Competency 15: Machine Learning Application - ACHIEVED!")