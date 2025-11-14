import mysql.connector
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime

plt.style.use('seaborn-v0_8')
sns.set_palette("husl")

def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="retail_analytics"
    )

def perform_comprehensive_analysis():
    conn = get_db_connection()
    
    print("📈 ========== RETAIL ANALYTICS DASHBOARD ==========\n")

    print("1. 📊 SALES PERFORMANCE OVERVIEW")
    overview_query = """
    SELECT 
        COUNT(*) as total_transactions,
        SUM(total_amount) as total_revenue,
        AVG(total_amount) as average_order_value,
        MIN(sale_date) as first_sale,
        MAX(sale_date) as last_sale
    FROM sales
    """
    overview_df = pd.read_sql(overview_query, conn)
    print(overview_df.to_string(index=False))

    print("\n2. 🏷️ SALES BY PRODUCT CATEGORY")
    category_query = """
    SELECT 
        p.category,
        COUNT(s.sale_id) as transaction_count,
        SUM(s.total_amount) as total_revenue,
        AVG(s.total_amount) as avg_revenue_per_sale
    FROM sales s
    JOIN products p ON s.product_id = p.product_id
    GROUP BY p.category
    ORDER BY total_revenue DESC
    """
    category_df = pd.read_sql(category_query, conn)
    print(category_df.to_string(index=False))
    
    print("\n3. 🏆 TOP 5 SELLING PRODUCTS")
    top_products_query = """
    SELECT 
        p.product_name,
        p.category,
        COUNT(s.sale_id) as times_sold,
        SUM(s.quantity) as total_quantity,
        SUM(s.total_amount) as total_revenue
    FROM sales s
    JOIN products p ON s.product_id = p.product_id
    GROUP BY p.product_id, p.product_name, p.category
    ORDER BY total_revenue DESC
    LIMIT 5
    """
    top_products_df = pd.read_sql(top_products_query, conn)
    print(top_products_df.to_string(index=False))
   
    print("\n4. 👥 CUSTOMER BEHAVIOR ANALYSIS")
    customer_query = """
    SELECT 
        c.region,
        COUNT(DISTINCT s.customer_id) as unique_customers,
        COUNT(s.sale_id) as total_orders,
        SUM(s.total_amount) as total_revenue,
        AVG(s.total_amount) as avg_order_value
    FROM sales s
    JOIN customers c ON s.customer_id = c.customer_id
    GROUP BY c.region
    ORDER BY total_revenue DESC
    """
    customer_df = pd.read_sql(customer_query, conn)
    print(customer_df.to_string(index=False))
    
    conn.close()
    return category_df, top_products_df, customer_df

def create_visualizations(category_data, top_products, customer_data):
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    fig.suptitle('Retail Analytics Dashboard', fontsize=16, fontweight='bold')
   
    axes[0, 0].pie(category_data['total_revenue'], labels=category_data['category'], autopct='%1.1f%%', startangle=90)
    axes[0, 0].set_title('Revenue Distribution by Category')
    
    axes[0, 1].barh(top_products['product_name'], top_products['total_revenue'])
    axes[0, 1].set_title('Top 5 Products by Revenue')
    axes[0, 1].set_xlabel('Revenue ($)')
    
    axes[1, 0].bar(customer_data['region'], customer_data['total_revenue'])
    axes[1, 0].set_title('Revenue by Customer Region')
    axes[1, 0].set_ylabel('Revenue ($)')
    axes[1, 0].tick_params(axis='x', rotation=45)
    
    axes[1, 1].bar(category_data['category'], category_data['transaction_count'])
    axes[1, 1].set_title('Transaction Count by Category')
    axes[1, 1].set_ylabel('Number of Transactions')
    axes[1, 1].tick_params(axis='x', rotation=45)
    
    plt.tight_layout()
    plt.savefig('retail_analytics_dashboard.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    print("✅ Visualizations saved as 'retail_analytics_dashboard.png'")

if __name__ == "__main__":
    print("🚀 Starting Retail Data Analysis...")
    
    category_data, top_products, customer_data = perform_comprehensive_analysis()
    
    create_visualizations(category_data, top_products, customer_data)
    
    print("🎉 Analysis completed! Check:")
    print("   - Terminal for data insights")
    print("   - Generated 'retail_analytics_dashboard.png' for charts")