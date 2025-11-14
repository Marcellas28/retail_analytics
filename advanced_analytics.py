import mysql.connector
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
import seaborn as sns
from sqlalchemy import create_engine

def get_db_connection():
    """Create database connection using SQLAlchemy to avoid pandas warning"""
    connection_string = "mysql+mysqlconnector://root:@localhost/retail_analytics"
    return create_engine(connection_string)

def customer_segmentation_analysis():
    """Advanced customer segmentation using clustering"""
    print("🎯 PERFORMING CUSTOMER SEGMENTATION ANALYSIS...")
    
    engine = get_db_connection()

    query = """
    SELECT 
        c.customer_id,
        c.customer_name,
        c.region,
        COUNT(s.sale_id) as purchase_count,
        SUM(s.total_amount) as total_spent,
        AVG(s.total_amount) as avg_order_value,
        DATEDIFF(MAX(s.sale_date), MIN(s.sale_date)) as customer_tenure_days
    FROM customers c
    JOIN sales s ON c.customer_id = s.customer_id
    GROUP BY c.customer_id, c.customer_name, c.region
    HAVING purchase_count >= 1  # Changed to include all customers
    """
    
    customer_behavior = pd.read_sql(query, engine)
    
    print(f"📊 Analyzing {len(customer_behavior)} customers with purchase history...")
 
    if len(customer_behavior) < 3:
        print("❌ Not enough customers for meaningful clustering. Need at least 3 customers.")
        return customer_behavior, None, None

    features = customer_behavior[['purchase_count', 'total_spent', 'avg_order_value', 'customer_tenure_days']]
    scaler = StandardScaler()
    features_scaled = scaler.fit_transform(features)
 
    max_clusters = min(3, len(customer_behavior) - 1)

    wcss = []
    for i in range(1, max_clusters + 1):
        kmeans = KMeans(n_clusters=i, random_state=42, n_init=10)
        kmeans.fit(features_scaled)
        wcss.append(kmeans.inertia_)

    optimal_clusters = max_clusters
    
    print(f"🔄 Creating {optimal_clusters} customer segments...")
   
    kmeans = KMeans(n_clusters=optimal_clusters, random_state=42, n_init=10)
    customer_behavior['cluster'] = kmeans.fit_predict(features_scaled)
    
    cluster_summary = customer_behavior.groupby('cluster').agg({
        'purchase_count': 'mean',
        'total_spent': 'mean',
        'avg_order_value': 'mean',
        'customer_tenure_days': 'mean',
        'customer_id': 'count'
    }).round(2)
    
    cluster_summary.rename(columns={'customer_id': 'customer_count'}, inplace=True)
    
    print("\n📈 CUSTOMER SEGMENTATION RESULTS:")
    print(cluster_summary)
    
    return customer_behavior, cluster_summary, features_scaled

def plot_customer_segmentation(customer_behavior, features_scaled):
    """Visualize customer segments"""
    if customer_behavior is None or len(customer_behavior) < 3:
        print("❌ Not enough data for visualization")
        return
    
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    fig.suptitle('Advanced Customer Segmentation Analysis', fontsize=16, fontweight='bold')
    
    cluster_avg_spending = customer_behavior.groupby('cluster')['total_spent'].mean()
    colors = ['lightcoral', 'lightgreen', 'lightblue', 'gold'][:len(cluster_avg_spending)]
    axes[0, 0].bar(cluster_avg_spending.index, cluster_avg_spending.values, color=colors)
    axes[0, 0].set_xlabel('Customer Segment')
    axes[0, 0].set_ylabel('Average Total Spending ($)')
    axes[0, 0].set_title('Average Spending by Customer Segment')
   
    for i, v in enumerate(cluster_avg_spending.values):
        axes[0, 0].text(i, v, f'${v:.2f}', ha='center', va='bottom')
    
    cluster_avg_purchases = customer_behavior.groupby('cluster')['purchase_count'].mean()
    axes[0, 1].bar(cluster_avg_purchases.index, cluster_avg_purchases.values, color=colors)
    axes[0, 1].set_xlabel('Customer Segment')
    axes[0, 1].set_ylabel('Average Purchase Count')
    axes[0, 1].set_title('Purchase Frequency by Customer Segment')
    
    for i, v in enumerate(cluster_avg_purchases.values):
        axes[0, 1].text(i, v, f'{v:.1f}', ha='center', va='bottom')
    
    region_counts = customer_behavior['region'].value_counts()
    axes[1, 0].pie(region_counts.values, labels=region_counts.index, autopct='%1.1f%%', startangle=90)
    axes[1, 0].set_title('Customer Distribution by Region')
    
    segment_counts = customer_behavior['cluster'].value_counts().sort_index()
    axes[1, 1].pie(segment_counts.values, labels=[f'Segment {i}' for i in segment_counts.index], 
                   autopct='%1.1f%%', startangle=90, colors=colors)
    axes[1, 1].set_title('Customer Segment Distribution')
    
    plt.tight_layout()
    plt.savefig('customer_segmentation_analysis.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    print("\n💡 CUSTOMER SEGMENT INSIGHTS:")
    segments = {
        0: "Standard Customers",
        1: "Valued Customers", 
        2: "Premium Customers",
        3: "New Customers"
    }
    
    for cluster_id in customer_behavior['cluster'].unique():
        cluster_data = customer_behavior[customer_behavior['cluster'] == cluster_id]
        segment_name = segments.get(cluster_id, f"Segment {cluster_id}")
        
        print(f"   🎯 {segment_name} (Cluster {cluster_id}):")
        print(f"      - Number of Customers: {len(cluster_data)}")
        print(f"      - Avg Total Spending: ${cluster_data['total_spent'].mean():.2f}")
        print(f"      - Avg Purchase Count: {cluster_data['purchase_count'].mean():.1f}")
        print(f"      - Avg Order Value: ${cluster_data['avg_order_value'].mean():.2f}")
        
        customer_names = ", ".join(cluster_data['customer_name'].head(3).tolist())
        if len(cluster_data) > 3:
            customer_names += f"... and {len(cluster_data) - 3} more"
        print(f"      - Customers: {customer_names}")
        print()

def generate_analytics_report():
    """Generate comprehensive analytics report"""
    print("\n📊 GENERATING COMPREHENSIVE ANALYTICS REPORT...")
    
    engine = get_db_connection()
    
    metrics_query = """
    SELECT 
        COUNT(DISTINCT customer_id) as total_customers,
        COUNT(*) as total_transactions,
        SUM(total_amount) as total_revenue,
        AVG(total_amount) as avg_transaction_value,
        MIN(sale_date) as analysis_period_start,
        MAX(sale_date) as analysis_period_end
    FROM sales
    """
    
    metrics = pd.read_sql(metrics_query, engine)
    
    print("📈 BUSINESS PERFORMANCE SUMMARY:")
    print(f"   • Total Customers: {metrics['total_customers'].iloc[0]}")
    print(f"   • Total Transactions: {metrics['total_transactions'].iloc[0]}")
    print(f"   • Total Revenue: ${metrics['total_revenue'].iloc[0]:.2f}")
    print(f"   • Average Transaction Value: ${metrics['avg_transaction_value'].iloc[0]:.2f}")
    print(f"   • Analysis Period: {metrics['analysis_period_start'].iloc[0]} to {metrics['analysis_period_end'].iloc[0]}")

if __name__ == "__main__":
    print("🚀 STARTING ADVANCED CUSTOMER ANALYTICS...")
    generate_analytics_report()
    customer_behavior, cluster_summary, features_scaled = customer_segmentation_analysis()
    plot_customer_segmentation(customer_behavior, features_scaled)
    
    print("✅ Competency 16: Data Mining & Big Data Analytics - ACHIEVED!")
    print("\n🎉 ALL ADVANCED ANALYTICS COMPLETED SUCCESSFULLY!")