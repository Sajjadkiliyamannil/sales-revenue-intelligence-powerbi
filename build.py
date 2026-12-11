import pandas as pd, numpy as np, warnings, sys
warnings.filterwarnings('ignore')
from scipy.optimize import minimize
src, out = sys.argv[1], sys.argv[2]
df = pd.read_csv(src, parse_dates=['order_date'])
df['order_month'] = df.order_date.dt.to_period('M').dt.to_timestamp()
df['gross_sales'] = df.unit_price*df.quantity
df['discount_amount'] = df.gross_sales-df.sales
df['age_group'] = pd.cut(df.age,[0,24,34,44,54,200],labels=['<25','25-34','35-44','45-54','55+']).astype(str)
df['is_returning_customer'] = (df.groupby('customer_id').order_date.rank(method='first')>1).astype(int)

# dim_date
d = pd.date_range('2023-01-01','2026-12-31')
dd = pd.DataFrame({'date':d})
dd['year']=dd.date.dt.year; dd['quarter']='Q'+dd.date.dt.quarter.astype(str)
dd['month_num']=dd.date.dt.month; dd['month_name']=dd.date.dt.strftime('%b')
dd['year_month']=dd.date.dt.strftime('%Y-%m'); dd['month_start']=dd.date.dt.to_period('M').dt.to_timestamp()
dd['weekday']=dd.date.dt.strftime('%a'); dd['is_festive_season']=dd.month_num.isin([10,11]).astype(int)
dd.to_csv(f'{out}/dim_date.csv',index=False)

fact = df.drop(columns=['order_month'])
fact.to_csv(f'{out}/fact_sales.csv',index=False)


def _hw_run(y, a, b, g, phi, m=12, h=0):
    n=len(y)
    l=y[:m].mean(); t=(y[m:2*m].mean()-y[:m].mean())/m if n>=2*m else 0.0
    sea=list(y[:m]/l)
    fitted=[]; sse=0
    for i in range(n):
        s_i=sea[i]
        f=(l+phi*t)*s_i
        fitted.append(f); sse+=(y[i]-f)**2
        ln=a*(y[i]/s_i)+(1-a)*(l+phi*t)
        t=b*(ln-l)+(1-b)*phi*t
        sea.append(g*(y[i]/ln)+(1-g)*s_i)
        l=ln
    fc=[(l+sum(phi**k for k in range(1,j+1))*t)*sea[n+j-1] for j in range(1,h+1)]
    return np.array(fitted), np.array(fc), sse
def hw(y, h):
    v=np.asarray(y,float)
    best=None
    for x0 in ([.3,.1,.3,.95],[.5,.05,.5,.9],[.2,.2,.1,.98]):
        r=minimize(lambda p:_hw_run(v,*p)[2],x0,bounds=[(.01,.99),(.001,.5),(.01,.99),(.8,1.0)],method='L-BFGS-B')
        if best is None or r.fun<best.fun: best=r
    fit,fc,_=_hw_run(v,*best.x,h=h)
    sd=np.std((v-fit)[12:])
    idx=pd.date_range(y.index[-1]+pd.offsets.MonthBegin(1),periods=h,freq='MS')
    return pd.Series(fc,index=idx), sd

def run(series, h=12):
    y = series.asfreq('MS').fillna(0).clip(lower=1)
    fc, sd = hw(y,h)
    idx = fc.index
    z=1.2816 # 80% interval
    return pd.DataFrame({'month_start':idx,'forecast':fc.values,'lower_80':np.maximum(fc.values-z*sd*np.sqrt(np.arange(1,h+1)**0.5),0),'upper_80':fc.values+z*sd*np.sqrt(np.arange(1,h+1)**0.5)})

rows=[]
for metric in ['sales','profit']:
    for dim in [None,'category','region','channel']:
        groups = [('All','All')] if dim is None else [(dim,v) for v in sorted(df[dim].unique())]
        for dname,val in groups:
            sub = df if dim is None else df[df[dim]==val]
            s = sub.groupby('order_month')[metric].sum()
            f = run(s)
            f['metric']=metric; f['dimension']='Total' if dim is None else dname; f['member']=val
            rows.append(f)
fc = pd.concat(rows)
fc['model']='Holt-Winters (damped trend, multiplicative seasonality)'
# actuals + forecast combined long table
act=[]
for metric in ['sales','profit']:
    for dim in [None,'category','region','channel']:
        groups = [('All','All')] if dim is None else [(dim,v) for v in sorted(df[dim].unique())]
        for dname,val in groups:
            sub = df if dim is None else df[df[dim]==val]
            s = sub.groupby('order_month')[metric].sum().reset_index().rename(columns={'order_month':'month_start',metric:'actual'})
            s['metric']=metric; s['dimension']='Total' if dim is None else dname; s['member']=val
            act.append(s)
act=pd.concat(act)
comb = pd.concat([act.assign(forecast=np.nan,lower_80=np.nan,upper_80=np.nan,type='Actual'),
  fc.drop(columns='model').assign(actual=np.nan,type='Forecast')])
comb['value']=comb.actual.fillna(comb.forecast)
comb.to_csv(f'{out}/forecast_monthly.csv',index=False)

# backtest: train 2023-24, test 2025 (total sales + by category)
bt=[]
for dim,val in [(None,'All')]+[('category',v) for v in sorted(df.category.unique())]+[('region',v) for v in sorted(df.region.unique())]:
    sub = df if dim is None else df[df[dim]==val]
    s = sub.groupby('order_month').sales.sum().asfreq('MS')
    tr, te = s[:'2024-12-01'], s['2025-01-01':]
    f,_ = hw(tr,12)
    mape = (abs(te.values-f.values)/te.values).mean()*100
    wape = abs(te.values-f.values).sum()/te.sum()*100
    # naive seasonal benchmark with YoY growth none
    nv = tr[-12:].values
    nm = (abs(te.values-nv)/te.values).mean()*100
    bt.append({'dimension':dim or 'Total','member':val,'MAPE_%':round(mape,1),'WAPE_%':round(wape,1),'SeasonalNaive_MAPE_%':round(nm,1)})
bt=pd.DataFrame(bt); bt.to_csv(f'{out}/model_backtest.csv',index=False)
print(bt.to_string())
t = fc[(fc.metric=='sales')&(fc.dimension=='Total')]
print(t[['month_start','forecast','lower_80','upper_80']].round(0).to_string())
y25=df[df.order_date.dt.year==2025]; y24=df[df.order_date.dt.year==2024]
print('2025 sales',y25.sales.sum(),'2024',y24.sales.sum(),'2026F',t.forecast.sum(),'profit25',y25.profit.sum())
print(fc[(fc.metric=='sales')&(fc.dimension=='category')].groupby('member').forecast.sum().round(0))
print('neg profit rows',(df.profit<0).sum(), df[df.profit<0].groupby('category').size().to_dict())
print(df.groupby('category')[['sales','profit']].sum().assign(m=lambda x:x.profit/x.sales).round(3))
print(df.groupby(df.order_date.dt.year)[['sales','profit']].sum().assign(m=lambda x:x.profit/x.sales).round(3))
