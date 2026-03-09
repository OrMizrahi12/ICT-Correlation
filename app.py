import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from scipy import stats
from io import BytesIO
import os
from datetime import timedelta

# ──────────────────────────────────────────────
# Page config
# ──────────────────────────────────────────────
st.set_page_config(
    page_title="מנתח קורלציית אירועים | ICT",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ──────────────────────────────────────────────
# Custom CSS for premium dark theme + RTL
# ──────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
@import url('https://fonts.googleapis.com/css2?family=Heebo:wght@300;400;500;600;700;800&display=swap');

:root {
    --bg-primary: #0a0e1a;
    --bg-secondary: #111827;
    --bg-card: #1a1f35;
    --bg-card-hover: #1f2847;
    --accent-blue: #3b82f6;
    --accent-cyan: #06b6d4;
    --accent-green: #10b981;
    --accent-red: #ef4444;
    --accent-amber: #f59e0b;
    --accent-purple: #8b5cf6;
    --text-primary: #f1f5f9;
    --text-secondary: #94a3b8;
    --text-muted: #64748b;
    --border-color: #1e293b;
    --gradient-1: linear-gradient(135deg, #3b82f6, #8b5cf6);
    --gradient-2: linear-gradient(135deg, #10b981, #06b6d4);
    --gradient-3: linear-gradient(135deg, #f59e0b, #ef4444);
}

.stApp {
    font-family: 'Heebo', 'Inter', sans-serif;
    direction: rtl;
}

/* Header */
.main-header {
    text-align: center;
    padding: 2rem 0 1rem 0;
    margin-bottom: 1.5rem;
    direction: rtl;
}
.main-header h1 {
    font-size: 2.4rem;
    font-weight: 800;
    background: linear-gradient(135deg, #3b82f6, #8b5cf6, #06b6d4);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 0.3rem;
    letter-spacing: -0.5px;
    font-family: 'Heebo', sans-serif;
}
.main-header p {
    color: var(--text-secondary);
    font-size: 1rem;
    font-weight: 300;
    font-family: 'Heebo', sans-serif;
}

/* Metric cards */
.metric-card {
    background: linear-gradient(145deg, #1a1f35, #151a2e);
    border: 1px solid rgba(59, 130, 246, 0.15);
    border-radius: 16px;
    padding: 1.3rem 1.5rem;
    text-align: center;
    transition: all 0.3s ease;
    position: relative;
    overflow: hidden;
    direction: rtl;
}
.metric-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
    background: var(--gradient-1);
    border-radius: 16px 16px 0 0;
}
.metric-card.green::before { background: var(--gradient-2); }
.metric-card.red::before { background: var(--gradient-3); }
.metric-card.purple::before { background: linear-gradient(135deg, #8b5cf6, #ec4899); }

.metric-card:hover {
    border-color: rgba(59, 130, 246, 0.35);
    transform: translateY(-2px);
    box-shadow: 0 8px 25px rgba(59, 130, 246, 0.1);
}
.metric-label {
    color: var(--text-secondary);
    font-size: 0.78rem;
    font-weight: 500;
    letter-spacing: 1px;
    margin-bottom: 0.4rem;
    font-family: 'Heebo', sans-serif;
}
.metric-value {
    font-size: 1.8rem;
    font-weight: 700;
    color: var(--text-primary);
    direction: ltr;
}
.metric-value.positive { color: #10b981; }
.metric-value.negative { color: #ef4444; }
.metric-value.neutral { color: #3b82f6; }

/* Section headers */
.section-header {
    font-size: 1.3rem;
    font-weight: 700;
    color: var(--text-primary);
    margin: 2rem 0 1rem 0;
    padding-bottom: 0.5rem;
    border-bottom: 2px solid rgba(59, 130, 246, 0.2);
    display: flex;
    align-items: center;
    gap: 0.5rem;
    direction: rtl;
    font-family: 'Heebo', sans-serif;
}

/* Event badge */
.event-badge {
    display: inline-block;
    padding: 0.25rem 0.75rem;
    border-radius: 20px;
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 0.5px;
}
.event-badge.nfp {
    background: rgba(245, 158, 11, 0.15);
    color: #f59e0b;
    border: 1px solid rgba(245, 158, 11, 0.3);
}
.event-badge.cpi {
    background: rgba(139, 92, 246, 0.15);
    color: #8b5cf6;
    border: 1px solid rgba(139, 92, 246, 0.3);
}

/* Info box */
.info-box {
    background: linear-gradient(145deg, rgba(59, 130, 246, 0.08), rgba(139, 92, 246, 0.05));
    border: 1px solid rgba(59, 130, 246, 0.2);
    border-radius: 12px;
    padding: 1rem 1.5rem;
    margin: 1rem 0;
    color: var(--text-secondary);
    font-size: 0.9rem;
    line-height: 1.6;
    direction: rtl;
    font-family: 'Heebo', sans-serif;
}

/* Stat comparison row */
.stat-compare {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 0.7rem 1rem;
    background: rgba(26, 31, 53, 0.6);
    border-radius: 10px;
    margin-bottom: 0.5rem;
    border: 1px solid rgba(30, 41, 59, 0.5);
    direction: rtl;
}
.stat-compare .label {
    color: var(--text-secondary);
    font-size: 0.85rem;
    font-weight: 500;
    font-family: 'Heebo', sans-serif;
}
.stat-compare .value {
    font-weight: 700;
    font-size: 0.95rem;
    direction: ltr;
}

/* Significance badge */
.sig-badge {
    display: inline-block;
    padding: 0.3rem 0.8rem;
    border-radius: 8px;
    font-size: 0.8rem;
    font-weight: 600;
    font-family: 'Heebo', sans-serif;
}
.sig-badge.significant {
    background: rgba(16, 185, 129, 0.15);
    color: #10b981;
    border: 1px solid rgba(16, 185, 129, 0.3);
}
.sig-badge.not-significant {
    background: rgba(100, 116, 139, 0.15);
    color: #94a3b8;
    border: 1px solid rgba(100, 116, 139, 0.3);
}

/* Upload area */
.upload-section {
    background: linear-gradient(145deg, #1a1f35, #151a2e);
    border: 2px dashed rgba(59, 130, 246, 0.25);
    border-radius: 16px;
    padding: 1.5rem;
    margin-bottom: 1rem;
    transition: all 0.3s ease;
}
.upload-section:hover {
    border-color: rgba(59, 130, 246, 0.5);
}

/* RTL fixes for Streamlit components */
.stTabs [data-baseweb="tab-list"] {
    direction: rtl;
}
.stSidebar {
    direction: rtl;
    font-family: 'Heebo', sans-serif;
}
.stSidebar .stMarkdown {
    direction: rtl;
}
</style>
""", unsafe_allow_html=True)


# ──────────────────────────────────────────────
# Helper functions
# ──────────────────────────────────────────────

def parse_money(val):
    """Parse money strings like '$420.00' or '($2000.00)' to float."""
    if pd.isna(val):
        return 0.0
    s = str(val).strip()
    negative = s.startswith("(") and s.endswith(")")
    s = s.replace("(", "").replace(")", "").replace("$", "").replace(",", "").strip()
    try:
        result = float(s)
        return -result if negative else result
    except ValueError:
        return 0.0


def load_events_file(uploaded_file):
    """Load the NFP/CPI events Excel file."""
    df = pd.read_excel(uploaded_file)
    # Normalize column names
    col_map = {}
    for c in df.columns:
        cl = str(c).strip()
        if 'תאריך' in cl or 'date' in cl.lower():
            col_map[c] = 'date'
        elif 'אירוע' in cl or 'event' in cl.lower():
            col_map[c] = 'event'
        elif 'שעה' in cl or 'time' in cl.lower():
            col_map[c] = 'time'
    df = df.rename(columns=col_map)
    df['date'] = pd.to_datetime(df['date']).dt.normalize()
    return df


def load_backtest_csv(uploaded_file):
    """Load a single backtest CSV file."""
    df = pd.read_csv(uploaded_file)
    # Parse the Period column as date
    df['trade_date'] = pd.to_datetime(df['Period'].str.strip(), format='mixed', dayfirst=False).dt.normalize()
    # Parse net profit
    df['net_profit'] = df['Net profit'].apply(parse_money)
    df['is_winner'] = df['net_profit'] > 0
    return df


def match_trades_to_events(trades_df, events_df, window_days=0):
    """
    Match trades to event dates.
    window_days: 0 = exact day, 1 = day before/after, etc.
    Returns the trades_df with added columns for event matching.
    """
    trades = trades_df.copy()
    trades['on_event_day'] = False
    trades['event_type'] = ''
    trades['matched_event_date'] = pd.NaT
    
    for _, event in events_df.iterrows():
        event_date = event['date']
        event_type = event['event']
        
        for d in range(-window_days, window_days + 1):
            check_date = event_date + timedelta(days=d)
            mask = trades['trade_date'] == check_date
            trades.loc[mask, 'on_event_day'] = True
            # If already matched, append event type
            already = trades.loc[mask, 'event_type'].str.len() > 0
            trades.loc[mask & already, 'event_type'] = trades.loc[mask & already, 'event_type'] + ' + ' + str(event_type)
            trades.loc[mask & ~already, 'event_type'] = str(event_type)
            trades.loc[mask, 'matched_event_date'] = event_date
    
    return trades


def compute_stats(df):
    """Compute summary statistics for a group of trades."""
    if len(df) == 0:
        return {
            'count': 0, 'winners': 0, 'losers': 0,
            'win_rate': 0, 'total_pnl': 0, 'avg_pnl': 0,
            'avg_winner': 0, 'avg_loser': 0,
            'max_winner': 0, 'max_loser': 0,
            'profit_factor': 0, 'std_pnl': 0,
            'median_pnl': 0,
        }
    winners = df[df['net_profit'] > 0]
    losers = df[df['net_profit'] <= 0]
    gross_profit = winners['net_profit'].sum() if len(winners) > 0 else 0
    gross_loss = abs(losers['net_profit'].sum()) if len(losers) > 0 else 0
    
    return {
        'count': len(df),
        'winners': len(winners),
        'losers': len(losers),
        'win_rate': len(winners) / len(df) * 100 if len(df) > 0 else 0,
        'total_pnl': df['net_profit'].sum(),
        'avg_pnl': df['net_profit'].mean(),
        'avg_winner': winners['net_profit'].mean() if len(winners) > 0 else 0,
        'avg_loser': losers['net_profit'].mean() if len(losers) > 0 else 0,
        'max_winner': df['net_profit'].max(),
        'max_loser': df['net_profit'].min(),
        'profit_factor': gross_profit / gross_loss if gross_loss > 0 else float('inf'),
        'std_pnl': df['net_profit'].std() if len(df) > 1 else 0,
        'median_pnl': df['net_profit'].median(),
    }


def render_metric_card(label, value, card_class="", value_class="neutral"):
    return f"""
    <div class="metric-card {card_class}">
        <div class="metric-label">{label}</div>
        <div class="metric-value {value_class}">{value}</div>
    </div>
    """


def create_comparison_chart(event_stats, non_event_stats, title="ימי אירוע מול ימים רגילים"):
    """Create a comparison bar chart."""
    metrics = ['אחוז ניצחון %', 'ממוצע רווח ($)', 'ממוצע מנצח ($)', 'ממוצע מפסיד ($)', 'Profit Factor']
    event_vals = [
        event_stats['win_rate'],
        event_stats['avg_pnl'],
        event_stats['avg_winner'],
        abs(event_stats['avg_loser']),
        min(event_stats['profit_factor'], 20)
    ]
    non_event_vals = [
        non_event_stats['win_rate'],
        non_event_stats['avg_pnl'],
        non_event_stats['avg_winner'],
        abs(non_event_stats['avg_loser']),
        min(non_event_stats['profit_factor'], 20)
    ]
    
    fig = go.Figure()
    fig.add_trace(go.Bar(
        name='📅 ימי אירוע',
        x=metrics, y=event_vals,
        marker_color='rgba(245, 158, 11, 0.8)',
        marker_line=dict(color='rgba(245, 158, 11, 1)', width=1.5),
        text=[f'{v:.1f}' for v in event_vals],
        textposition='outside',
        textfont=dict(color='#f59e0b', size=12, family='Inter')
    ))
    fig.add_trace(go.Bar(
        name='📆 ימים רגילים',
        x=metrics, y=non_event_vals,
        marker_color='rgba(59, 130, 246, 0.8)',
        marker_line=dict(color='rgba(59, 130, 246, 1)', width=1.5),
        text=[f'{v:.1f}' for v in non_event_vals],
        textposition='outside',
        textfont=dict(color='#3b82f6', size=12, family='Inter')
    ))
    
    fig.update_layout(
        title=dict(text=title, font=dict(size=18, color='#f1f5f9', family='Heebo'), x=0.5),
        barmode='group',
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#94a3b8', family='Heebo'),
        xaxis=dict(gridcolor='rgba(30,41,59,0.5)', title=''),
        yaxis=dict(gridcolor='rgba(30,41,59,0.3)', title=''),
        legend=dict(
            orientation='h', yanchor='bottom', y=1.02, xanchor='center', x=0.5,
            font=dict(size=13)
        ),
        margin=dict(t=80, b=40),
        height=420,
    )
    return fig


def create_pnl_distribution_chart(event_trades, non_event_trades):
    """Create overlaid histogram of P&L distribution."""
    fig = go.Figure()
    
    if len(non_event_trades) > 0:
        fig.add_trace(go.Histogram(
            x=non_event_trades['net_profit'],
            name='ימים רגילים',
            marker_color='rgba(59, 130, 246, 0.5)',
            marker_line=dict(color='rgba(59, 130, 246, 0.8)', width=1),
            opacity=0.7,
            nbinsx=30
        ))
    
    if len(event_trades) > 0:
        fig.add_trace(go.Histogram(
            x=event_trades['net_profit'],
            name='ימי אירוע',
            marker_color='rgba(245, 158, 11, 0.5)',
            marker_line=dict(color='rgba(245, 158, 11, 0.8)', width=1),
            opacity=0.7,
            nbinsx=20
        ))
    
    fig.update_layout(
        title=dict(text='התפלגות רווח/הפסד: ימי אירוע מול ימים רגילים', font=dict(size=18, color='#f1f5f9', family='Heebo'), x=0.5),
        barmode='overlay',
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#94a3b8', family='Heebo'),
        xaxis=dict(title='רווח נקי ($)', gridcolor='rgba(30,41,59,0.5)'),
        yaxis=dict(title='כמות', gridcolor='rgba(30,41,59,0.3)'),
        legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='center', x=0.5, font=dict(size=13)),
        height=380,
        margin=dict(t=80, b=50),
    )
    return fig


def create_timeline_chart(trades_df, events_df):
    """Create a timeline scatter showing trades and event markers."""
    fig = go.Figure()
    
    non_event = trades_df[~trades_df['on_event_day']]
    event = trades_df[trades_df['on_event_day']]
    
    if len(non_event) > 0:
        colors = ['#10b981' if p > 0 else '#ef4444' for p in non_event['net_profit']]
        fig.add_trace(go.Scatter(
            x=non_event['trade_date'], y=non_event['net_profit'],
            mode='markers',
            name='טריידים רגילים',
            marker=dict(color=colors, size=7, opacity=0.5, line=dict(width=0.5, color='rgba(255,255,255,0.2)')),
            hovertemplate='תאריך: %{x}<br>רווח: $%{y:,.0f}<extra></extra>'
        ))
    
    if len(event) > 0:
        colors_ev = ['#f59e0b' if p > 0 else '#ef4444' for p in event['net_profit']]
        fig.add_trace(go.Scatter(
            x=event['trade_date'], y=event['net_profit'],
            mode='markers',
            name='טריידים ביום אירוע',
            marker=dict(
                color=colors_ev, size=14, symbol='diamond',
                line=dict(width=2, color='rgba(255,255,255,0.6)')
            ),
            hovertemplate='תאריך: %{x}<br>רווח: $%{y:,.0f}<br>אירוע: %{text}<extra></extra>',
            text=event['event_type']
        ))
    
    # Add vertical lines for events
    for _, ev in events_df.iterrows():
        fig.add_vline(
            x=ev['date'], line_dash="dot",
            line_color="rgba(245,158,11,0.15)", line_width=1
        )
    
    fig.update_layout(
        title=dict(text='ציר זמן טריידים עם סימוני אירועים', font=dict(size=18, color='#f1f5f9', family='Heebo'), x=0.5),
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#94a3b8', family='Heebo'),
        xaxis=dict(title='תאריך', gridcolor='rgba(30,41,59,0.3)'),
        yaxis=dict(title='רווח נקי ($)', gridcolor='rgba(30,41,59,0.3)', zeroline=True, zerolinecolor='rgba(100,116,139,0.3)'),
        legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='center', x=0.5, font=dict(size=13)),
        height=450,
        margin=dict(t=80, b=50),
    )
    return fig


def create_monthly_heatmap(trades_df):
    """Create a monthly P&L heatmap."""
    trades = trades_df.copy()
    trades['year'] = trades['trade_date'].dt.year
    trades['month'] = trades['trade_date'].dt.month
    
    pivot = trades.groupby(['year', 'month'])['net_profit'].sum().reset_index()
    pivot_table = pivot.pivot(index='year', columns='month', values='net_profit').fillna(0)
    
    month_names = ["ינו'", "פבר'", "מרץ", "אפר'", "מאי", "יוני", "יולי", "אוג'", "ספט'", "אוק'", "נוב'", "דצמ'"]
    
    fig = go.Figure(data=go.Heatmap(
        z=pivot_table.values,
        x=[month_names[m-1] for m in pivot_table.columns],
        y=pivot_table.index.astype(str),
        colorscale=[
            [0, '#ef4444'],
            [0.35, '#fecaca'],
            [0.5, '#1e293b'],
            [0.65, '#bbf7d0'],
            [1, '#10b981']
        ],
        zmid=0,
        text=[[f'${v:,.0f}' for v in row] for row in pivot_table.values],
        texttemplate='%{text}',
        textfont=dict(size=11, color='white', family='Inter'),
        hovertemplate='שנה: %{y}<br>חודש: %{x}<br>רווח: %{text}<extra></extra>',
        colorbar=dict(title=dict(text='רווח ($)', font=dict(color='#94a3b8')), tickfont=dict(color='#94a3b8'))
    ))
    
    fig.update_layout(
        title=dict(text='מפת חום רווח חודשית', font=dict(size=18, color='#f1f5f9', family='Heebo'), x=0.5),
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#94a3b8', family='Heebo'),
        height=300,
        margin=dict(t=60, b=30),
        xaxis=dict(side='top'),
    )
    return fig


def create_win_rate_by_event_chart(trades_df):
    """Create win rate comparison by event type."""
    groups = {}
    for etype in ['NFP', 'CPI']:
        sub = trades_df[trades_df['event_type'].str.contains(etype, na=False)]
        if len(sub) > 0:
            groups[etype] = {
                'win_rate': (sub['net_profit'] > 0).mean() * 100,
                'count': len(sub),
                'avg_pnl': sub['net_profit'].mean()
            }
    
    non_event = trades_df[~trades_df['on_event_day']]
    if len(non_event) > 0:
        groups['ללא אירוע'] = {
            'win_rate': (non_event['net_profit'] > 0).mean() * 100,
            'count': len(non_event),
            'avg_pnl': non_event['net_profit'].mean()
        }
    
    if not groups:
        return None
    
    names = list(groups.keys())
    win_rates = [groups[n]['win_rate'] for n in names]
    counts = [groups[n]['count'] for n in names]
    avg_pnls = [groups[n]['avg_pnl'] for n in names]
    
    color_map = {'NFP': '#f59e0b', 'CPI': '#8b5cf6', 'ללא אירוע': '#3b82f6'}
    colors = [color_map.get(n, '#64748b') for n in names]
    
    fig = make_subplots(rows=1, cols=2, subplot_titles=('אחוז ניצחון לפי קטגוריה', 'ממוצע רווח לפי קטגוריה'),
                        horizontal_spacing=0.12)
    
    fig.add_trace(go.Bar(
        x=names, y=win_rates,
        marker_color=colors,
        text=[f'{v:.1f}%' for v in win_rates],
        textposition='outside',
        textfont=dict(size=13, family='Inter'),
        name='אחוז ניצחון',
        showlegend=False
    ), row=1, col=1)
    
    fig.add_trace(go.Bar(
        x=names, y=avg_pnls,
        marker_color=colors,
        text=[f'${v:,.0f}' for v in avg_pnls],
        textposition='outside',
        textfont=dict(size=13, family='Inter'),
        name='ממוצע רווח',
        showlegend=False
    ), row=1, col=2)
    
    fig.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#94a3b8', family='Heebo'),
        height=380,
        margin=dict(t=60, b=40),
    )
    fig.update_xaxes(gridcolor='rgba(30,41,59,0.3)')
    fig.update_yaxes(gridcolor='rgba(30,41,59,0.3)')
    fig.update_annotations(font=dict(size=15, color='#f1f5f9', family='Heebo'))
    
    return fig


def perform_statistical_tests(event_trades, non_event_trades):
    """Perform statistical significance tests."""
    results = {}
    
    if len(event_trades) < 2 or len(non_event_trades) < 2:
        return {'sufficient_data': False}
    
    results['sufficient_data'] = True
    
    # T-test for means
    t_stat, p_value = stats.ttest_ind(
        event_trades['net_profit'].values,
        non_event_trades['net_profit'].values,
        equal_var=False  # Welch's t-test
    )
    results['ttest'] = {'t_stat': t_stat, 'p_value': p_value}
    
    # Mann-Whitney U test (non-parametric)
    try:
        u_stat, p_value_mw = stats.mannwhitneyu(
            event_trades['net_profit'].values,
            non_event_trades['net_profit'].values,
            alternative='two-sided'
        )
        results['mannwhitney'] = {'u_stat': u_stat, 'p_value': p_value_mw}
    except Exception:
        results['mannwhitney'] = None
    
    # Chi-square test for win rates
    event_wins = (event_trades['net_profit'] > 0).sum()
    event_losses = (event_trades['net_profit'] <= 0).sum()
    non_event_wins = (non_event_trades['net_profit'] > 0).sum()
    non_event_losses = (non_event_trades['net_profit'] <= 0).sum()
    
    contingency = np.array([[event_wins, event_losses], [non_event_wins, non_event_losses]])
    if contingency.min() >= 0:
        try:
            chi2, p_chi, dof, expected = stats.chi2_contingency(contingency)
            results['chi2'] = {'chi2': chi2, 'p_value': p_chi, 'dof': dof}
        except Exception:
            results['chi2'] = None
    
    # Effect size (Cohen's d)
    pooled_std = np.sqrt(
        ((len(event_trades) - 1) * event_trades['net_profit'].std()**2 +
         (len(non_event_trades) - 1) * non_event_trades['net_profit'].std()**2) /
        (len(event_trades) + len(non_event_trades) - 2)
    )
    if pooled_std > 0:
        cohens_d = (event_trades['net_profit'].mean() - non_event_trades['net_profit'].mean()) / pooled_std
        results['cohens_d'] = cohens_d
    else:
        results['cohens_d'] = 0
    
    return results


def render_stat_test_results(test_results, significance_level=0.05):
    """Render statistical test results."""
    if not test_results.get('sufficient_data', False):
        st.warning("⚠️ אין מספיק נתונים לבדיקות סטטיסטיות (דרושים לפחות 2 טריידים בכל קבוצה)")
        return
    
    st.markdown('<div class="section-header">🔬 בדיקות מובהקות סטטיסטית</div>', unsafe_allow_html=True)
    
    # T-test
    if 'ttest' in test_results:
        tt = test_results['ttest']
        sig = tt['p_value'] < significance_level
        sig_class = "significant" if sig else "not-significant"
        sig_text = "✅ מובהק" if sig else "❌ לא מובהק"
        
        st.markdown(f"""
        <div class="stat-compare">
            <div>
                <span class="label">מבחן T של וולץ׳ (הפרש ממוצע רווח)</span>
            </div>
            <div>
                <span class="value" style="color: {'#10b981' if sig else '#94a3b8'}">
                    t = {tt['t_stat']:.3f} | p = {tt['p_value']:.4f}
                </span>
                <span class="sig-badge {sig_class}" style="margin-right: 10px">{sig_text}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    # Mann-Whitney
    if test_results.get('mannwhitney'):
        mw = test_results['mannwhitney']
        sig = mw['p_value'] < significance_level
        sig_class = "significant" if sig else "not-significant"
        sig_text = "✅ מובהק" if sig else "❌ לא מובהק"
        
        st.markdown(f"""
        <div class="stat-compare">
            <div>
                <span class="label">מבחן מאן-וויטני U (הפרש התפלגות)</span>
            </div>
            <div>
                <span class="value" style="color: {'#10b981' if sig else '#94a3b8'}">
                    U = {mw['u_stat']:.1f} | p = {mw['p_value']:.4f}
                </span>
                <span class="sig-badge {sig_class}" style="margin-right: 10px">{sig_text}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    # Chi-square
    if test_results.get('chi2'):
        chi = test_results['chi2']
        sig = chi['p_value'] < significance_level
        sig_class = "significant" if sig else "not-significant"
        sig_text = "✅ מובהק" if sig else "❌ לא מובהק"
        
        st.markdown(f"""
        <div class="stat-compare">
            <div>
                <span class="label">מבחן חי-בריבוע (הפרש אחוז ניצחון)</span>
            </div>
            <div>
                <span class="value" style="color: {'#10b981' if sig else '#94a3b8'}">
                    χ² = {chi['chi2']:.3f} | p = {chi['p_value']:.4f}
                </span>
                <span class="sig-badge {sig_class}" style="margin-right: 10px">{sig_text}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    # Cohen's d
    if 'cohens_d' in test_results:
        d = test_results['cohens_d']
        if abs(d) < 0.2:
            effect = "זניח"
            color = "#64748b"
        elif abs(d) < 0.5:
            effect = "קטן"
            color = "#f59e0b"
        elif abs(d) < 0.8:
            effect = "בינוני"
            color = "#f97316"
        else:
            effect = "גדול"
            color = "#ef4444"
        
        st.markdown(f"""
        <div class="stat-compare">
            <div>
                <span class="label">גודל אפקט (Cohen's d)</span>
            </div>
            <div>
                <span class="value" style="color: {color}">
                    d = {d:.3f} ({effect})
                </span>
            </div>
        </div>
        """, unsafe_allow_html=True)


def render_analysis_section(trades_df, events_df, section_title, key_prefix):
    """Render a full analysis section for a group of trades."""
    
    event_trades = trades_df[trades_df['on_event_day']]
    non_event_trades = trades_df[~trades_df['on_event_day']]
    
    event_stats = compute_stats(event_trades)
    non_event_stats = compute_stats(non_event_trades)
    all_stats = compute_stats(trades_df)
    
    # ── Summary Metrics ──
    st.markdown(f'<div class="section-header">📊 {section_title} — סיכום</div>', unsafe_allow_html=True)
    
    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        st.markdown(render_metric_card("סה״כ טריידים", f"{all_stats['count']}", value_class="neutral"), unsafe_allow_html=True)
    with c2:
        wr_class = "positive" if all_stats['win_rate'] >= 50 else "negative"
        st.markdown(render_metric_card("אחוז ניצחון", f"{all_stats['win_rate']:.1f}%", value_class=wr_class), unsafe_allow_html=True)
    with c3:
        pnl_class = "positive" if all_stats['total_pnl'] >= 0 else "negative"
        st.markdown(render_metric_card("סה״כ רווח", f"${all_stats['total_pnl']:,.0f}", "green" if all_stats['total_pnl'] >= 0 else "red", pnl_class), unsafe_allow_html=True)
    with c4:
        st.markdown(render_metric_card("טריידים ביום אירוע", f"{event_stats['count']}", value_class="neutral"), unsafe_allow_html=True)
    with c5:
        pct_event = event_stats['count'] / all_stats['count'] * 100 if all_stats['count'] > 0 else 0
        st.markdown(render_metric_card("% ימי אירוע", f"{pct_event:.1f}%", "purple", value_class="neutral"), unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # ── Event vs Non-Event Metrics ──
    col_left, col_right = st.columns(2)
    
    with col_left:
        st.markdown('<div class="section-header">📅 סטטיסטיקת ימי אירוע</div>', unsafe_allow_html=True)
        ec1, ec2, ec3 = st.columns(3)
        with ec1:
            wr_class = "positive" if event_stats['win_rate'] >= 50 else "negative"
            st.markdown(render_metric_card("אחוז ניצחון", f"{event_stats['win_rate']:.1f}%", value_class=wr_class), unsafe_allow_html=True)
        with ec2:
            pnl_class = "positive" if event_stats['avg_pnl'] >= 0 else "negative"
            st.markdown(render_metric_card("ממוצע רווח", f"${event_stats['avg_pnl']:,.0f}", value_class=pnl_class), unsafe_allow_html=True)
        with ec3:
            pf = event_stats['profit_factor']
            pf_display = f"{pf:.2f}" if pf != float('inf') else "∞"
            st.markdown(render_metric_card("Profit Factor", pf_display, value_class="positive" if pf > 1 else "negative"), unsafe_allow_html=True)
    
    with col_right:
        st.markdown('<div class="section-header">📆 סטטיסטיקת ימים רגילים</div>', unsafe_allow_html=True)
        nc1, nc2, nc3 = st.columns(3)
        with nc1:
            wr_class = "positive" if non_event_stats['win_rate'] >= 50 else "negative"
            st.markdown(render_metric_card("אחוז ניצחון", f"{non_event_stats['win_rate']:.1f}%", value_class=wr_class), unsafe_allow_html=True)
        with nc2:
            pnl_class = "positive" if non_event_stats['avg_pnl'] >= 0 else "negative"
            st.markdown(render_metric_card("ממוצע רווח", f"${non_event_stats['avg_pnl']:,.0f}", value_class=pnl_class), unsafe_allow_html=True)
        with nc3:
            pf = non_event_stats['profit_factor']
            pf_display = f"{pf:.2f}" if pf != float('inf') else "∞"
            st.markdown(render_metric_card("Profit Factor", pf_display, value_class="positive" if pf > 1 else "negative"), unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # ── Charts ──
    col_chart1, col_chart2 = st.columns(2)
    
    with col_chart1:
        fig_compare = create_comparison_chart(event_stats, non_event_stats, f'{section_title}: אירוע מול רגיל')
        st.plotly_chart(fig_compare, use_container_width=True, key=f"{key_prefix}_compare")
    
    with col_chart2:
        fig_dist = create_pnl_distribution_chart(event_trades, non_event_trades)
        st.plotly_chart(fig_dist, use_container_width=True, key=f"{key_prefix}_dist")
    
    # Win rate by event type
    fig_wr = create_win_rate_by_event_chart(trades_df)
    if fig_wr:
        st.plotly_chart(fig_wr, use_container_width=True, key=f"{key_prefix}_wr_event")
    
    # Timeline
    fig_timeline = create_timeline_chart(trades_df, events_df)
    st.plotly_chart(fig_timeline, use_container_width=True, key=f"{key_prefix}_timeline")
    
    # Heatmap
    if len(trades_df) > 5:
        fig_heatmap = create_monthly_heatmap(trades_df)
        st.plotly_chart(fig_heatmap, use_container_width=True, key=f"{key_prefix}_heatmap")
    
    # ── Statistical Tests ──
    test_results = perform_statistical_tests(event_trades, non_event_trades)
    render_stat_test_results(test_results)
    
    # ── Detailed Event Day Trades Table ──
    if len(event_trades) > 0:
        st.markdown('<div class="section-header">📋 פירוט טריידים בימי אירוע</div>', unsafe_allow_html=True)
        display_df = event_trades[['trade_date', 'event_type', 'net_profit']].copy()
        display_df.columns = ['תאריך טרייד', 'סוג אירוע', 'רווח נקי ($)']
        display_df['תאריך טרייד'] = display_df['תאריך טרייד'].dt.strftime('%Y-%m-%d')
        display_df['רווח נקי ($)'] = display_df['רווח נקי ($)'].apply(lambda x: f'${x:,.0f}')
        display_df = display_df.sort_values('תאריך טרייד', ascending=False)
        st.dataframe(display_df, use_container_width=True, hide_index=True, key=f"{key_prefix}_table")


# ──────────────────────────────────────────────
# MAIN APP
# ──────────────────────────────────────────────

# Header
st.markdown("""
<div class="main-header">
    <h1>📊 מנתח קורלציית אירועים | ICT</h1>
    <p>ניתוח סטטיסטי של הקשר בין אירועי NFP/CPI לביצועי אסטרטגיית המסחר שלך</p>
</div>
""", unsafe_allow_html=True)

# ── Sidebar ──
with st.sidebar:
    st.markdown("### ⚙️ הגדרות")
    
    st.markdown("---")
    st.markdown("#### 📅 טבלת אירועים")
    st.markdown('<div class="info-box">העלה את קובץ Excel של אירועי NFP/CPI עם עמודות: תאריך, אירוע, שעה</div>', unsafe_allow_html=True)
    events_file = st.file_uploader("העלאת טבלת אירועים (.xlsx)", type=['xlsx', 'xls'], key='events_upload')
    
    st.markdown("---")
    st.markdown("#### 📈 תוצאות בקטסט")
    st.markdown('<div class="info-box">העלה קובץ CSV אחד או יותר של תוצאות בקטסט. שם הקובץ = שם הנכס</div>', unsafe_allow_html=True)
    backtest_files = st.file_uploader("העלאת קבצי בקטסט (CSV)", type=['csv'], accept_multiple_files=True, key='backtest_upload')
    
    st.markdown("---")
    st.markdown("#### 🔧 פרמטרים")
    
    window_days = st.slider(
        "חלון אירוע (ימים ±)",
        min_value=0, max_value=5, value=0,
        help="0 = יום האירוע בלבד. 1 = כולל יום לפני ויום אחרי, וכו׳"
    )
    
    significance_level = st.select_slider(
        "רמת מובהקות (α)",
        options=[0.01, 0.05, 0.10],
        value=0.05,
        format_func=lambda x: f"{x:.2f}"
    )

# ── Main Content ──
if events_file is None or len(backtest_files) == 0:
    # Landing page
    st.markdown("""
    <div style="text-align: center; padding: 4rem 2rem; direction: rtl;">
        <div style="font-size: 4rem; margin-bottom: 1rem;">🎯</div>
        <h2 style="color: #f1f5f9; font-weight: 700; font-size: 1.8rem; margin-bottom: 1rem; font-family: 'Heebo', sans-serif;">
            העלה את הנתונים שלך כדי להתחיל
        </h2>
        <p style="color: #94a3b8; font-size: 1.1rem; max-width: 600px; margin: 0 auto; line-height: 1.7; font-family: 'Heebo', sans-serif;">
            העלה את <strong style="color: #f59e0b;">טבלת אירועי NFP/CPI</strong> ואת 
            <strong style="color: #3b82f6;">קבצי CSV של בקטסט</strong> בסיידבר
            כדי לגלות קורלציות סטטיסטיות בין אירועים כלכליים לביצועי המסחר.
        </p>
        <div style="display: flex; justify-content: center; gap: 2rem; margin-top: 2.5rem; flex-wrap: wrap;">
            <div style="background: linear-gradient(145deg, #1a1f35, #151a2e); border: 1px solid rgba(59,130,246,0.15);
                        border-radius: 16px; padding: 1.5rem 2rem; min-width: 200px;">
                <div style="font-size: 2rem; margin-bottom: 0.5rem;">📅</div>
                <div style="color: #f1f5f9; font-weight: 600; margin-bottom: 0.3rem; font-family: 'Heebo', sans-serif;">שלב 1</div>
                <div style="color: #94a3b8; font-size: 0.85rem; font-family: 'Heebo', sans-serif;">העלאת טבלת אירועים</div>
            </div>
            <div style="background: linear-gradient(145deg, #1a1f35, #151a2e); border: 1px solid rgba(59,130,246,0.15);
                        border-radius: 16px; padding: 1.5rem 2rem; min-width: 200px;">
                <div style="font-size: 2rem; margin-bottom: 0.5rem;">📈</div>
                <div style="color: #f1f5f9; font-weight: 600; margin-bottom: 0.3rem; font-family: 'Heebo', sans-serif;">שלב 2</div>
                <div style="color: #94a3b8; font-size: 0.85rem; font-family: 'Heebo', sans-serif;">העלאת קבצי בקטסט</div>
            </div>
            <div style="background: linear-gradient(145deg, #1a1f35, #151a2e); border: 1px solid rgba(59,130,246,0.15);
                        border-radius: 16px; padding: 1.5rem 2rem; min-width: 200px;">
                <div style="font-size: 2rem; margin-bottom: 0.5rem;">🔬</div>
                <div style="color: #f1f5f9; font-weight: 600; margin-bottom: 0.3rem; font-family: 'Heebo', sans-serif;">שלב 3</div>
                <div style="color: #94a3b8; font-size: 0.85rem; font-family: 'Heebo', sans-serif;">ניתוח קורלציות</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    st.stop()

# ── Load Data ──
try:
    events_df = load_events_file(events_file)
    st.sidebar.success(f"✅ נטענו {len(events_df)} אירועים")
except Exception as e:
    st.error(f"❌ שגיאה בטעינת קובץ אירועים: {e}")
    st.stop()

# Load all backtest files
all_trades = {}
for f in backtest_files:
    asset_name = os.path.splitext(f.name)[0]
    try:
        df = load_backtest_csv(f)
        df['asset'] = asset_name
        matched = match_trades_to_events(df, events_df, window_days=window_days)
        all_trades[asset_name] = matched
        st.sidebar.success(f"✅ {asset_name}: {len(df)} טריידים נטענו")
    except Exception as e:
        st.sidebar.error(f"❌ {asset_name}: {e}")

if not all_trades:
    st.error("לא נטענו קבצי בקטסט בהצלחה.")
    st.stop()

# Combine all trades
combined_df = pd.concat(all_trades.values(), ignore_index=True)

# ── Events summary ──
st.markdown('<div class="section-header">📅 סיכום אירועים שנטענו</div>', unsafe_allow_html=True)
ec1, ec2, ec3 = st.columns(3)
with ec1:
    st.markdown(render_metric_card("סה״כ אירועים", str(len(events_df)), value_class="neutral"), unsafe_allow_html=True)
with ec2:
    nfp_count = len(events_df[events_df['event'] == 'NFP'])
    st.markdown(render_metric_card("אירועי NFP", str(nfp_count), value_class="neutral"), unsafe_allow_html=True)
with ec3:
    cpi_count = len(events_df[events_df['event'] == 'CPI'])
    st.markdown(render_metric_card("אירועי CPI", str(cpi_count), "purple", value_class="neutral"), unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── TAB LAYOUT ──
asset_names = list(all_trades.keys())
tab_names = ["🌐 כל הנכסים"] + [f"📈 {name}" for name in asset_names]
tabs = st.tabs(tab_names)

# ── Combined Analysis ──
with tabs[0]:
    render_analysis_section(combined_df, events_df, "כל הנכסים משולב", "combined")
    
    # Extra: per-asset comparison
    if len(all_trades) > 1:
        st.markdown('<div class="section-header">🏆 השוואת ביצועים בין נכסים בימי אירוע</div>', unsafe_allow_html=True)
        
        asset_comparison = []
        for name, df in all_trades.items():
            ev = df[df['on_event_day']]
            nev = df[~df['on_event_day']]
            ev_stats = compute_stats(ev)
            nev_stats = compute_stats(nev)
            asset_comparison.append({
                'נכס': name,
                'סה״כ טריידים': len(df),
                'טריידים באירוע': ev_stats['count'],
                'ניצחון אירוע': f"{ev_stats['win_rate']:.1f}%",
                'ממוצע רווח אירוע': f"${ev_stats['avg_pnl']:,.0f}",
                'ניצחון רגיל': f"{nev_stats['win_rate']:.1f}%",
                'ממוצע רווח רגיל': f"${nev_stats['avg_pnl']:,.0f}",
                'הפרש ניצחון': f"{ev_stats['win_rate'] - nev_stats['win_rate']:+.1f}%",
                'הפרש ממוצע רווח': f"${ev_stats['avg_pnl'] - nev_stats['avg_pnl']:+,.0f}",
            })
        
        comparison_df = pd.DataFrame(asset_comparison)
        st.dataframe(comparison_df, use_container_width=True, hide_index=True, key="cross_asset_table")
        
        # Per-asset event day win rate chart
        fig_assets = go.Figure()
        ev_wr = []
        nev_wr = []
        for name, df in all_trades.items():
            ev = df[df['on_event_day']]
            nev = df[~df['on_event_day']]
            ev_wr.append((ev['net_profit'] > 0).mean() * 100 if len(ev) > 0 else 0)
            nev_wr.append((nev['net_profit'] > 0).mean() * 100 if len(nev) > 0 else 0)
        
        fig_assets.add_trace(go.Bar(
            name='ימי אירוע', x=asset_names, y=ev_wr,
            marker_color='rgba(245, 158, 11, 0.8)',
            text=[f'{v:.1f}%' for v in ev_wr],
            textposition='outside', textfont=dict(size=12, family='Inter')
        ))
        fig_assets.add_trace(go.Bar(
            name='ימים רגילים', x=asset_names, y=nev_wr,
            marker_color='rgba(59, 130, 246, 0.8)',
            text=[f'{v:.1f}%' for v in nev_wr],
            textposition='outside', textfont=dict(size=12, family='Inter')
        ))
        
        fig_assets.update_layout(
            title=dict(text='אחוז ניצחון לפי נכס: אירוע מול רגיל', font=dict(size=18, color='#f1f5f9', family='Heebo'), x=0.5),
            barmode='group',
            plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#94a3b8', family='Heebo'),
            xaxis=dict(gridcolor='rgba(30,41,59,0.3)'),
            yaxis=dict(gridcolor='rgba(30,41,59,0.3)', title='אחוז ניצחון (%)'),
            legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='center', x=0.5),
            height=400, margin=dict(t=80, b=40),
        )
        st.plotly_chart(fig_assets, use_container_width=True, key="cross_asset_wr_chart")

# ── Per-Asset Analysis ──
for i, asset_name in enumerate(asset_names):
    with tabs[i + 1]:
        render_analysis_section(all_trades[asset_name], events_df, asset_name, f"asset_{i}")

# ── Footer ──
st.markdown("---")
st.markdown("""
<div style="text-align: center; padding: 1rem 0; color: #64748b; font-size: 0.8rem; direction: rtl; font-family: 'Heebo', sans-serif;">
    מנתח קורלציית אירועים ICT • ניתוח סטטיסטי לקבלת החלטות מסחר מושכלות<br>
    <span style="color: #475569;">חלון: ±{} יום/ימים | מובהקות: α = {} | נכסים: {}</span>
</div>
""".format(window_days, significance_level, len(all_trades)), unsafe_allow_html=True)
