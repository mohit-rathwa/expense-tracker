import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import os
import pdfplumber
import tempfile

# Must be first Streamlit command
st.set_page_config(page_title="Jeb Kharacha - your expense tracker", page_icon="💵💵💵", layout="centered", initial_sidebar_state="expanded")

# Custom CSS for smooth transitions and better look
st.markdown("""
<style>
    /* Smooth transitions */
    .stApp {
        transition: all 0.3s ease;
    }
    
    /* Better card styling */
    div[data-testid="stMetricValue"] {
        font-size: 1.8rem;
        transition: all 0.2s ease;
    }
    
    /* Hover effects */
    div[data-testid="stMetricValue"]:hover {
        transform: scale(1.02);
        color: #00a67e;
    }
    
    /* Smooth tab transitions */
    button[data-baseweb="tab"] {
        transition: all 0.2s ease;
    }
    
    /* Better spacing */
    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 1.5rem;
    }
    
    /* Smooth sidebar */
    section[data-testid="stSidebar"] {
        transition: width 0.3s ease;
    }
    
    /* Chart containers */
    .stPlotlyChart {
        transition: all 0.3s ease;
        border-radius: 10px;
        background: white;
        padding: 0.5rem;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
    }
    
    /* Better buttons */
    .stButton button {
        transition: all 0.2s ease;
        border-radius: 20px;
    }
    
    .stButton button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0,166,126,0.2);
    }
    
    /* Dataframe styling */
    .stDataFrame {
        border-radius: 10px;
        overflow: hidden;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
    }
</style>
""", unsafe_allow_html=True)

# Initialize with INR as default
if 'currency' not in st.session_state:
    st.session_state.currency = 'INR (₹)'
    st.session_state.symbol = '₹'
if 'df' not in st.session_state:
    st.session_state.df = pd.DataFrame(columns=['date', 'description', 'amount', 'category'])

# Load/Save data
def load_data():
    if os.path.exists('expenses.csv'):
        df = pd.read_csv('expenses.csv')
        if 'date' in df.columns:
            df['date'] = pd.to_datetime(df['date'])
        return df
    return pd.DataFrame(columns=['date', 'description', 'amount', 'category'])

def save_data(df):
    df.to_csv('expenses.csv', index=False)
    st.session_state.df = df

# Load initial data
if st.session_state.df.empty:
    st.session_state.df = load_data()

# Header with smooth animation
st.markdown("""
<div style='text-align: center; animation: fadeIn 0.8s ease;'>
    <h1 style='margin-bottom: 0;'>💰 money</h1>
    <p style='color: #666; margin-top: 0;'>track. understand. save.</p>
</div>

<style>
@keyframes fadeIn {
    from { opacity: 0; transform: translateY(-10px); }
    to { opacity: 1; transform: translateY(0); }
}
</style>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown("### ⚙️ settings")
    
    # Currency selector with INR default
    currencies = {
        'INR (₹)': '₹',  # Default first
        'USD ($)': '$',
        'EUR (€)': '€',
        'GBP (£)': '£'
    }
    
    selected = st.selectbox(
        "currency", 
        list(currencies.keys()), 
        index=0,  # INR is first
        label_visibility="collapsed"
    )
    
    if selected != st.session_state.currency:
        st.session_state.currency = selected
        st.session_state.symbol = currencies[selected]
        st.rerun()
    
    st.divider()
    
    # Quick add - smooth form
    st.markdown("### ➕ add")
    with st.form("add", clear_on_submit=True):
        desc = st.text_input("what", placeholder="coffee, uber...", label_visibility="collapsed")
        
        col1, col2 = st.columns(2)
        with col1:
            amt = st.number_input(
                f"amount ({st.session_state.symbol})", 
                min_value=0.0, 
                step=1.0, 
                format="%.2f", 
                label_visibility="collapsed",
                placeholder="0.00"
            )
        with col2:
            cat = st.selectbox(
                "category", 
                ["food", "transport", "shopping", "bills", "fun", "other"], 
                label_visibility="collapsed"
            )
        
        if st.form_submit_button("➕ add", use_container_width=True, type="primary") and desc and amt > 0:
            new = pd.DataFrame([{
                'date': datetime.now(),
                'description': desc,
                'amount': amt,
                'category': cat
            }])
            df = pd.concat([st.session_state.df, new], ignore_index=True)
            save_data(df)
            st.success("✅ added!")
            st.rerun()
    
    st.divider()
    
    # PDF Import - PRIORITY FEATURE
    st.markdown("### 📄 import pdf")
    
    uploaded_file = st.file_uploader(
        "upload statement", 
        type=['pdf'], 
        label_visibility="collapsed",
        help="Upload your bank statement PDF"
    )
    
    if uploaded_file:
        with st.spinner("reading pdf..."):
            with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
                tmp_file.write(uploaded_file.getvalue())
                tmp_path = tmp_file.name
            
            try:
                text = ""
                with pdfplumber.open(tmp_path) as pdf:
                    for page in pdf.pages:
                        page_text = page.extract_text()
                        if page_text:
                            text += page_text + "\n"
                
                # Parse transactions (customize this for your bank)
                lines = text.split('\n')
                imported = []
                
                for line in lines:
                    parts = line.split()
                    for part in parts:
                        # Look for Indian Rupee symbol or other currencies
                        if any(sym in part for sym in ['₹', '$', '€', '£']):
                            amount = part.replace('₹', '').replace('$', '').replace('€', '').replace('£', '').strip()
                            try:
                                amount = float(amount)
                                # Basic description from first few words
                                desc_words = [p for p in parts if not any(s in p for s in ['₹', '$', '€', '£'])][:3]
                                imported.append({
                                    'date': datetime.now(),
                                    'description': ' '.join(desc_words) or 'imported',
                                    'amount': amount,
                                    'category': 'other'  # Default category
                                })
                                break
                            except:
                                pass
                
                if imported:
                    new_df = pd.DataFrame(imported)
                    df = pd.concat([st.session_state.df, new_df], ignore_index=True)
                    save_data(df)
                    st.success(f"✅ imported {len(imported)} transactions")
                    st.balloons()  # Fun animation!
                    st.rerun()
                else:
                    st.warning("no transactions found")
            
            except Exception as e:
                st.error(f"error: {str(e)[:100]}")
            finally:
                os.unlink(tmp_path)

# Main content
df = st.session_state.df

if not df.empty:
    # Quick stats with smooth animation
    cols = st.columns(4)
    
    total = df['amount'].sum()
    with cols[0]:
        st.metric("total", f"{st.session_state.symbol}{total:,.0f}")
    
    with cols[1]:
        st.metric("txns", len(df))
    
    with cols[2]:
        avg = df['amount'].mean()
        st.metric("avg", f"{st.session_state.symbol}{avg:.0f}")
    
    with cols[3]:
        st.metric("categories", df['category'].nunique())
    
    st.divider()
    
    # Time-based columns
    if 'date' in df.columns:
        df['hour'] = df['date'].dt.hour
        df['day'] = df['date'].dt.day_name()
        df['day_type'] = df['day'].apply(lambda x: 'weekend' if x in ['Saturday', 'Sunday'] else 'weekday')
    
    # CHARTS WITH BETTER LAYOUT - NOT CROWDED
    st.markdown("### 📊 insights")
    
    # Use expanders to keep things clean
    with st.expander("⏰ when you spend", expanded=True):
        tab1, tab2, tab3 = st.tabs(["📅 by day", "⏰ by hour", "📈 trends"])
        
        with tab1:
            # Day of week - horizontal bar chart (cleaner)
            day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
            day_spend = df.groupby('day')['amount'].sum().reindex(day_order).dropna()
            
            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=day_spend.values,
                y=day_spend.index,
                orientation='h',
                marker=dict(
                    color=['#ff9999' if d in ['Saturday', 'Sunday'] else '#66b3ff' for d in day_spend.index],
                    line=dict(color='rgba(0,0,0,0.1)', width=1)
                ),
                text=[f"{st.session_state.symbol}{x:,.0f}" for x in day_spend.values],
                textposition='outside'
            ))
            
            fig.update_layout(
                height=300,
                margin=dict(l=100, r=20, t=10, b=10),
                xaxis_title=f"amount ({st.session_state.symbol})",
                yaxis_title="",
                showlegend=False,
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)'
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        with tab2:
            # Hourly - area chart (smooth)
            hour_spend = df.groupby('hour')['amount'].sum()
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=hour_spend.index,
                y=hour_spend.values,
                fill='tozeroy',
                mode='lines+markers',
                line=dict(color='#00a67e', width=3),
                marker=dict(size=8),
                fillcolor='rgba(0,166,126,0.1)'
            ))
            
            # Highlight peak hour
            peak_hour = hour_spend.idxmax()
            fig.add_vline(x=peak_hour, line_dash="dash", line_color="red", opacity=0.5)
            
            fig.update_layout(
                height=250,
                margin=dict(l=40, r=20, t=10, b=30),
                xaxis=dict(
                    title="hour of day",
                    tickmode='linear',
                    tick0=0,
                    dtick=2
                ),
                yaxis_title=f"amount ({st.session_state.symbol})",
                showlegend=False,
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)'
            )
            
            st.plotly_chart(fig, use_container_width=True)
            
            # Simple peak hour insight
            am_pm = "AM" if peak_hour < 12 else "PM"
            hour_display = f"{peak_hour % 12 or 12}{am_pm}"
            st.info(f"⏰ **Peak time:** {hour_display} ({st.session_state.symbol}{hour_spend.max():,.0f})")
        
        with tab3:
            # Daily trend - line chart
            daily = df.groupby(df['date'].dt.date)['amount'].sum().reset_index()
            daily.columns = ['date', 'amount']
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=daily['date'],
                y=daily['amount'],
                mode='lines+markers',
                line=dict(color='#ff9933', width=2),
                marker=dict(size=4),
                fill='tozeroy',
                fillcolor='rgba(255,153,51,0.1)'
            ))
            
            fig.update_layout(
                height=250,
                margin=dict(l=40, r=20, t=10, b=30),
                xaxis_title="date",
                yaxis_title=f"amount ({st.session_state.symbol})",
                showlegend=False,
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)'
            )
            
            st.plotly_chart(fig, use_container_width=True)
    
    # Categories - NOT CROWDED
    with st.expander("📂 categories", expanded=True):
        col1, col2 = st.columns([1, 1])
        
        with col1:
            # Category breakdown - donut chart with fewer, cleaner segments
            cat_spend = df.groupby('category')['amount'].sum().sort_values(ascending=False)
            
            # If too many categories, group small ones as "other"
            if len(cat_spend) > 5:
                top_cats = cat_spend.head(4)
                other_sum = cat_spend.iloc[4:].sum()
                plot_data = pd.concat([top_cats, pd.Series({'other': other_sum})])
            else:
                plot_data = cat_spend
            
            fig = go.Figure(data=[go.Pie(
                labels=plot_data.index,
                values=plot_data.values,
                hole=0.5,
                textinfo='percent',
                textposition='inside',
                insidetextorientation='radial',
                marker=dict(colors=px.colors.qualitative.Set3)
            )])
            
            fig.update_layout(
                height=250,
                margin=dict(t=0, b=0, l=0, r=0),
                showlegend=False,
                paper_bgcolor='rgba(0,0,0,0)'
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Top categories as simple metrics
            top_3 = cat_spend.head(3)
            for cat, amt in top_3.items():
                pct = (amt / total * 100)
                st.metric(
                    cat.title(), 
                    f"{st.session_state.symbol}{amt:,.0f}",
                    f"{pct:.1f}%"
                )
    
    # Weekend vs Weekday insight
    if 'day_type' in df.columns:
        with st.expander("📅 weekend vs weekday", expanded=False):
            weekend = df[df['day_type'] == 'weekend']['amount'].sum()
            weekday = df[df['day_type'] == 'weekday']['amount'].sum()
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("weekend", f"{st.session_state.symbol}{weekend:,.0f}")
            with col2:
                st.metric("weekday", f"{st.session_state.symbol}{weekday:,.0f}")
            with col3:
                weekend_pct = (weekend / (weekend + weekday) * 100)
                st.metric("weekend %", f"{weekend_pct:.0f}%")
    
    st.divider()
    
    # Recent transactions - clean table
    st.markdown("### 📋 recent")
    recent = df.sort_values('date', ascending=False).head(10).copy()
    recent['date'] = recent['date'].dt.strftime('%d %b %H:%M')
    recent['amount'] = recent['amount'].apply(lambda x: f"{st.session_state.symbol}{x:.2f}")
    
    st.dataframe(
        recent[['date', 'description', 'category', 'amount']], 
        hide_index=True, 
        use_container_width=True,
        column_config={
            'date': 'when',
            'description': 'what',
            'category': 'cat',
            'amount': '₹'
        }
    )
    
    # Export buttons
    col1, col2, col3 = st.columns([1,1,2])
    with col1:
        if st.button("📥 csv", use_container_width=True):
            csv = df.to_csv(index=False)
            st.download_button("download", csv, "money.csv", "text/csv", key="download")
    with col2:
        if st.button("🗑️ clear", use_container_width=True):
            if st.session_state.df is not None:
                empty_df = pd.DataFrame(columns=['date', 'description', 'amount', 'category'])
                save_data(empty_df)
                st.rerun()

else:
    # Empty state with nice illustration
    st.info("""
    👋 **no expenses yet**
    
    add your first expense from the sidebar →
    or import a PDF statement
    """)

# Smooth footer
st.markdown("""
<div style='text-align: center; color: #999; font-size: 0.8rem; margin-top: 2rem; opacity: 0.8; transition: opacity 0.3s ease;' 
     onmouseover="this.style.opacity='1'" 
     onmouseout="this.style.opacity='0.8'">
    ✨ smooth • clean • yours
</div>
""", unsafe_allow_html=True)