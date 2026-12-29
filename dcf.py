"""Reproducible Visa FY2026 unlevered DCF. All money amounts in USD millions."""
from pathlib import Path
import csv, json
ROOT = Path(__file__).resolve().parent

def load():
    with (ROOT/'data/actuals.csv').open() as f:
        actuals = {int(r['year']): {k: float(v) for k,v in r.items() if k!='year' and v} for r in csv.DictReader(f)}
    return actuals, json.loads((ROOT/'data/assumptions.json').read_text())

def nwc(a):
    return a['receivables']+a['current_incentive_asset']+a['prepaids']-a['payables']-a['accrued_compensation']-a['current_incentive_liability']

def wacc(a, p):
    equity=a['shares']*a['price']
    debt=a['debt']
    cost_equity=p['risk_free']+p['beta']*p['erp']
    return (equity*cost_equity+debt*p['cost_debt']*(1-p['tax']))/(equity+debt)

def forecast(a,p,s):
    revenue=a['revenue']; working=nwc(a); rows=[]
    for i,growth in enumerate(s['growth'],1):
        revenue*=1+growth
        ebit=revenue*s['margin'][i-1]
        nopat=ebit*(1-p['tax'])
        da=revenue*p['da_ratio']; capex=revenue*p['capex_ratio']
        new_working=revenue*p['nwc_ratio']; delta=new_working-working
        rows.append(dict(year=2026+i,revenue=revenue,growth=growth,ebit=ebit,nopat=nopat,da=da,capex=capex,nwc=new_working,delta_nwc=delta,fcff=nopat+da-capex-delta))
        working=new_working
    return rows

def value(a,rows,rate,g):
    if not 0<=g<rate: raise ValueError('Require 0 <= terminal growth < WACC')
    pv=sum(r['fcff']/(1+rate)**i for i,r in enumerate(rows,1))
    terminal=rows[-1]['fcff']*(1+g)/(rate-g)
    pv_terminal=terminal/(1+rate)**len(rows)
    ev=pv+pv_terminal
    equity=ev+a['cash']+a['current_investments']+a['long_term_investments']-a['debt']
    return dict(wacc=rate,terminal_growth=g,pv_fcff=pv,pv_terminal=pv_terminal,enterprise_value=ev,equity_value=equity,value_per_share=equity/a['shares'],terminal_share=pv_terminal/ev)

def write_csv(path,rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

def main():
    actual,p=load(); a=actual[2026]; rate=wacc(a,p)
    out=ROOT/'results'; out.mkdir(exist_ok=True)
    summary=[]
    for label,s in p['scenarios'].items():
        rows=forecast(a,p,s); v=value(a,rows,rate,s['terminal_growth'])
        summary.append({'scenario':label,**v}); write_csv(out/f'{label.lower()}_forecast.csv',rows)
    write_csv(out/'scenarios.csv',summary)
    rows=forecast(a,p,p['scenarios']['Base'])
    rates=[rate+d for d in [-.02,-.01,0,.01,.02]]
    growths=[.015,.02,.025,.03,.035]
    sensitivity=[{'wacc':r,**{f'g_{g:.3f}':value(a,rows,r,g)['value_per_share'] for g in growths}} for r in rates]
    write_csv(out/'sensitivity.csv',sensitivity)
    try:
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        plt.style.use('seaborn-v0_8-whitegrid')
        fig,ax=plt.subplots(figsize=(8.8,4.8))
        for label,s in p['scenarios'].items():
            rs=forecast(a,p,s); ax.plot([r['year'] for r in rs],[r['fcff']/1000 for r in rs],marker='o',label=label)
        ax.set(title='Visa | projected unlevered free cash flow',ylabel='USD billions',xlabel='Fiscal year')
        ax.legend(frameon=False); ax.set_xticks(range(2027,2032)); fig.tight_layout(); fig.savefig(out/'fcff_scenarios.png',dpi=180); plt.close(fig)
        fig,ax=plt.subplots(figsize=(8.8,4.8))
        grid=[[value(a,rows,r,g)['value_per_share'] for g in growths] for r in rates]
        im=ax.imshow(grid,cmap='YlGnBu',aspect='auto')
        for i,row in enumerate(grid):
            for j,v in enumerate(row): ax.text(j,i,f'${v:,.0f}',ha='center',va='center',color='white' if v>350 else '#12243c')
        ax.set_xticks(range(5),[f'{g:.1%}' for g in growths]); ax.set_yticks(range(5),[f'{r:.2%}' for r in rates])
        ax.set(title='Visa | Base case value per share',xlabel='Terminal growth',ylabel='WACC')
        fig.colorbar(im,ax=ax); fig.tight_layout(); fig.savefig(out/'sensitivity.png',dpi=180); plt.close(fig)
    except ImportError: pass
    for row in summary: print(f"{row['scenario']}: ${row['value_per_share']:,.2f}/share | WACC {row['wacc']:.2%}")

if __name__=='__main__': main()
