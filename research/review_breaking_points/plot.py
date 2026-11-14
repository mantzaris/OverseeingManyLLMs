"""Publication-size figures from saved data only; never launches experiments."""
import argparse
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / 'artifacts/review_breaking_points'
COLORS = {'search':'#0072B2', 'exact':'#0072B2', 'greedy':'#D55E00',
          'edf':'#009E73', 'beam_0.001':'#CC79A7', 'beam_0.01':'#E69F00',
          'beam_0.05':'#56B4E9', 'random':'#777777', 'no_review':'#333333'}
plt.rcParams.update({'font.family':'DejaVu Sans', 'font.size':7,
    'axes.titlesize':7.5,'axes.labelsize':7,'xtick.labelsize':6.5,'ytick.labelsize':6.5,
    'legend.fontsize':6, 'axes.spines.top':False,'axes.spines.right':False,
    'pdf.fonttype':42, 'ps.fonttype':42,'svg.fonttype':'none',
    'savefig.dpi':400, 'lines.linewidth':1.2})


def rows(path):
    with path.open() as stream:
        data = list(csv.DictReader(stream))
    for row in data:
        for k,v in row.items():
            try: row[k] = float(v)
            except (TypeError,ValueError): pass
    return data


def save(fig, name, caption, out):
    out.mkdir(parents=True, exist_ok=True)
    for ext in ('pdf','svg','png'):
        fig.savefig(out/f'{name}.{ext}', facecolor='white')
        if ext=='svg':
            path=out/f'{name}.{ext}'
            path.write_text('\n'.join(line.rstrip() for line in path.read_text().splitlines())+'\n')
    (out/f'{name}.caption.txt').write_text(caption+'\n')
    plt.close(fig)


def panel(ax, letter, title):
    ax.set_title(f'({letter}) {title}', loc='left', pad=5)


def scaling(base, out):
    path = base/'scaling'
    timing = rows(path/'latency_summary.csv')
    effects = rows(path/'paired_effects.csv')
    quality = rows(path/'solution_quality.csv')
    fig, axes = plt.subplots(2,2,figsize=(4.85,4.35))
    ax=axes[0,0]
    for policy in ('edf','greedy','exact','beam_0.05'):
        block=sorted([r for r in timing if r['planner']==policy],key=lambda r:r['n'])
        x=[r['n'] for r in block]; y=[1000*r['median_seconds'] for r in block]
        high=[1000*r['p95_seconds'] for r in block]
        ax.plot(x,y,'o-',ms=2.5,color=COLORS[policy],label={'exact':'exact / incumbent','beam_0.05':'beam, 50 ms'}.get(policy,policy))
        ax.fill_between(x,y,high,color=COLORS[policy],alpha=.15,lw=0)
    ax.set(xscale='log',yscale='log',xlabel='Queue size',ylabel='Planning latency (ms)')
    ax.set_xticks([4,8,24,96]);ax.set_xticklabels(['4','8','24','96'])
    ax.legend(loc='upper left',frameon=False)
    panel(ax,'a','Median and 95th percentile')
    ax=axes[0,1]
    largest=max(r['n'] for r in quality)
    for color,n in zip(['#000000','#E69F00','#009E73','#0072B2','#CC79A7'], sorted({r['n'] for r in quality})):
        block=sorted([r for r in quality if r['n']==n and str(r['planner']).startswith('beam_')],key=lambda r:float(r['planner'].split('_')[1]))
        if not block: continue
        x=[1000*float(r['planner'].split('_')[1]) for r in block]
        y=[r['objective_gap'] for r in block]
        ax.plot(x,y,'o-',ms=2.5,color=color,label=f'q={int(n)}, n={int(block[0]["finished_exact_reference_scenarios"])}')
        ax.fill_between(x,[r['ci_low'] for r in block],[r['ci_high'] for r in block],alpha=.12,lw=0,color=color)
    ax.set(xscale='log',xlabel='Beam time budget (ms)',ylabel='Objective gap to exact')
    ax.set_xticks([1,10,50]);ax.set_xticklabels(['1','10','50']);ax.legend(frameon=False)
    panel(ax,'b','Only completed exact references')
    ax=axes[1,0]
    for policy,style,label in [('exact','-','exact: overhead'),('beam_0.05','-','beam: overhead'),('exact','--','exact: no overhead'),('beam_0.05','--','beam: no overhead')]:
        mapping=.01 if style=='-' else 0
        block=sorted([r for r in effects if r['planner']==policy and r['seconds_per_tick']==mapping and r['metric']=='expected_loss'],key=lambda r:r['n'])
        x=[r['n'] for r in block]
        ax.plot(x,[r['difference'] for r in block],style,color=COLORS[policy],label=label)
        ax.fill_between(x,[r['ci_low'] for r in block],[r['ci_high'] for r in block],alpha=.1,color=COLORS[policy],lw=0)
    ax.axhline(0,color='.4',lw=.7);ax.set(xscale='log',xlabel='Queue size',ylabel='Expected loss − greedy')
    ax.set_xticks([4,8,12,24,96]);ax.set_xticklabels(['4','8','12','24','96'])
    ax.legend(frameon=False);panel(ax,'c','Dispatch cost: 0.01 s per tick')
    ax=axes[1,1]
    exact_sizes={r['n'] for r in timing if r['planner']=='exact'}
    chosen=max(exact_sizes)
    for policy in ('exact','beam_0.05'):
        block=sorted([r for r in effects if r['planner']==policy and r['n']==chosen and r['seconds_per_tick']>0 and r['metric']=='realized_loss'],key=lambda r:r['seconds_per_tick'])
        x=[r['seconds_per_tick'] for r in block]
        ax.plot(x,[r['difference'] for r in block],'o-',ms=2.5,color=COLORS[policy],label=policy.replace('beam_0.05','beam, 50 ms'))
        ax.fill_between(x,[r['ci_low'] for r in block],[r['ci_high'] for r in block],alpha=.15,color=COLORS[policy],lw=0)
    ax.axhline(0,color='.4',lw=.7);ax.set(xscale='log',xlabel='Assumed seconds per tick',ylabel='Realized loss − greedy')
    ax.legend(frameon=False);panel(ax,'d',f'Unit sensitivity, q={int(chosen)}')
    fig.tight_layout(pad=.8,w_pad=.8,h_pad=1.5)
    save(fig,'scaling',
        'Synthetic static queues, 32 independent scenarios per size. Exact is an incumbent after its 150 ms wall-time cap, not an exact reference. '
        'Panel a shading spans median to p95 measured latency. Panel b includes only scenarios where exact finishes, with pointwise paired 95% bootstrap intervals. '
        'Panels c/d show paired differences from greedy; positive is worse. Dashed curves omit overhead; solid curves charge measured planning once before first dispatch. '
        'No review is ongoing during planning. Newly infeasible planned jobs are skipped. Tick mappings are assumptions, not measured review times. '
        'All other shaded intervals are scenario-paired 95% bootstrap summaries, not simultaneous bands. CPU and implementation are recorded in scaling/run_started.json. '
        'Figure canvas is 4.85 inches wide; PDF/SVG are vector and PNG is 400 dpi.',out)


def empirical(base,out):
    stats=json.loads((base/'empirical/historical_summary.json').read_text())
    new_path=base/'reviewer/summary.json'
    new=json.loads(new_path.read_text())['evaluation'] if new_path.exists() else None
    fig,axes=plt.subplots(2,2,figsize=(4.85,4.15))
    ax=axes[0,0]
    items=[('p_error','Initial error'),('c_correction_given_error','Correction | error'),('h_harm_given_correct','Harm | correct')]
    for i,(key,label) in enumerate(items):
        val=stats[key]
        ax.errorbar(val['estimate'],i-.08,xerr=[[val['estimate']-val['low']],[val['high']-val['estimate']]],fmt='o',ms=3,color='#0072B2',capsize=2,label='Qwen' if i==0 else None)
        if new is not None:
            v=new[key]
            if key=='c_correction_given_error':
                ax.plot(v['estimate'],i+.10,'s',ms=3,color='#D55E00',mfc='white',clip_on=False)
                ax.text(.07,i+.17,'0/35*',fontsize=5.5,color='#D55E00')
            else:
                ax.errorbar(v['estimate'],i+.10,xerr=[[v['estimate']-v['low']],[v['high']-v['estimate']]],fmt='s',ms=3,color='#D55E00',capsize=2,label='Phi' if i==0 else None)
    ax.set_yticks(range(3));ax.set_yticklabels([s[1] for s in items]);ax.set(xlim=(0,1),ylim=(2.6,-.6),xlabel='Probability (day-block intervals)')
    ax.legend(frameon=False,loc='lower right')
    panel(ax,'a','Same proposals; two reviewers')
    ax=axes[0,1]
    data=np.load(base/'empirical/hvac_grouped_bootstrap.npz')
    values=data[data.files[0]]
    # The archive schema is recorded by empirical.py: p, c, h, g, accuracy.
    x=values[:,0]*values[:,1];y=(1-values[:,0])*values[:,2]
    mask=np.isfinite(x)&np.isfinite(y)
    ax.scatter(x[mask],y[mask],s=2,alpha=.04,color='#0072B2',edgecolors='none',rasterized=True)
    p=stats['p_error']['estimate'];c=stats['c_correction_given_error']['estimate'];h=stats['h_harm_given_correct']['estimate']
    ax.scatter([p*c],[(1-p)*h],s=20,color='#0072B2',edgecolor='white',lw=.5,zorder=4,label='Qwen')
    if new is not None:
        samples=np.load(base/'reviewer/evaluation_grouped_bootstrap.npz')['samples']
        nx=samples[:,0]*samples[:,1];ny=(1-samples[:,0])*samples[:,2]
        good=np.isfinite(nx)&np.isfinite(ny)
        ax.scatter(nx[good],ny[good],s=3,alpha=.03,color='#D55E00',edgecolors='none',rasterized=True)
        np_=new['p_error']['estimate'];nc=new['c_correction_given_error']['estimate'];nh=new['h_harm_given_correct']['estimate']
        ax.scatter([np_*nc],[(1-np_)*nh],s=20,marker='s',color='#D55E00',edgecolor='white',lw=.5,zorder=4,label='Phi')
    limit=max(.28,float(np.quantile(y[mask],.99)))
    ax.plot([0,limit],[0,limit],ls='--',color='.3',lw=.8)
    ax.set(xlim=(-.005,limit),ylim=(-.005,limit),xlabel='Correction mass, p c',ylabel='Harm mass, (1 − p) h')
    ax.text(.03,.92,'Harm exceeds correction',transform=ax.transAxes,fontsize=6)
    ax.legend(frameon=False,loc='lower right')
    panel(ax,'b','Joint empirical uncertainty')
    examples=json.loads((base/'ab/counterexamples.json').read_text())
    for ax,example,letter,policies,title in [
        (axes[1,0],examples[0],'c',('greedy','search'),'Constructed: greedy loses'),
        (axes[1,1],examples[1],'d',('edf','search'),'Constructed: EDF loses')]:
        by_id={r['request_id']:r for r in example['public']}
        for index,policy in enumerate(policies):
            for event in example['runs'][policy]['events']:
                if event['event']!='start':continue
                job=by_id[event['request_id']]
                color='#0072B2' if job['request_id']=='a' else '#E69F00'
                ax.barh(index,event['finish']-event['time'],left=event['time'],height=.4,color=color)
                ax.text((event['finish']+event['time'])/2,index,
                        f'{job["request_id"]}: w={job["weight"]:g}',ha='center',va='center',fontsize=6,
                        color='white' if color=='#0072B2' else 'black')
            ax.plot(0,index,marker='>',color='black',ms=4,clip_on=False)
        for job in by_id.values():
            ax.axvline(job['deadline'],ls=':',lw=.7,color='.3')
            ax.text(job['deadline'],1.45,'d'+job['request_id'],fontsize=6,ha='center')
        labels=[f'{p}\nloss={example["runs"][p]["loss"]:g}' for p in policies]
        ax.set_yticks([0,1]);ax.set_yticklabels(labels)
        ax.set(xlim=(0,2.15),ylim=(-.55,1.75),xlabel='Ticks; both arrivals at 0')
        ax.set_xticks([0,1,2]);panel(ax,letter,title)
    fig.tight_layout(pad=.8,w_pad=1.,h_pad=1.7)
    save(fig,'empirical_region',
        'Retrospective saved Qwen review of 54 windows from 18 day blocks on one laboratory apparatus. '
        'Pointwise 95% intervals and the joint cloud resample whole days within control mode (5,000 draws). '
        'These are conditional resampling summaries, not equipment-population confidence regions; windows are not independent. '
        'The diagonal pc=(1-p)h is the full-authority, timely terminal-review zero-benefit boundary. '
        'This coordinate system accounts for uncertainty in p instead of placing empirical c/h on a synthetic fixed-p boundary. '
        'Harm includes a change from a correct proposal to abstention. Phi uses new retrospective reviewer generations with the same saved Qwen proposals, '
        'a development-frozen leading-JSON parser, and a separate BF16 Transformers runtime. *Zero Phi corrections among 35 initial errors causes a degenerate '
        'bootstrap; the hollow point is an observed zero, not a confidence assertion that correction probability is zero. '
        'Panels c/d are the predeclared minimal two-job constructed witnesses, not selected empirical cases: all proposals are wrong and review is perfect. '
        'Bars show actual review intervals; dotted lines are job deadlines, triangles are arrivals, and labels give consequence weights. '
        'Their source is ab/counterexamples.json; exhaustive small-grid confirmation is separate.',out)


def ab(base,out):
    path=base/'ab'
    declaration=json.loads((path/'confirmation_declaration.json').read_text())
    conditions=declaration['conditions']
    simple=declaration['selected_simple']
    summaries=rows(path/'summary.csv');paired=rows(path/'paired.csv')
    means={(r['condition_id'],r['admission'],r['policy']):r for r in summaries}
    contrasts={(r['condition_id'],r['admission'],r['comparison'],r['metric']):r for r in paired}
    grid=[c for c in conditions if c['family']=='A' and c['h']==.25]
    cs=sorted({c['c'] for c in grid});slacks=sorted({c['slack'] for c in grid})
    fig,axes=plt.subplots(2,2,figsize=(4.85,4.45))
    titles=['Review gain: harm ignored','Search loss − '+simple,'Timely fraction (signed)','Harm fraction (harm ignored)']
    values=[np.zeros((len(cs),len(slacks))) for _ in range(4)]
    uncertain=[np.zeros_like(values[0],dtype=bool) for _ in range(2)]
    for condition in grid:
        i,j=cs.index(condition['c']),slacks.index(condition['slack'])
        cid=condition['condition_id']
        a=contrasts[cid,'risk','search_minus_no_review','loss']
        b=contrasts[cid,'signed','search_minus_'+simple,'loss']
        signed=means[cid,'signed','search'];risk=means[cid,'risk','search']
        values[0][i,j]=-a['mean']; values[1][i,j]=b['mean']
        values[2][i,j]=signed['timely_reviews']/condition['n']
        values[3][i,j]=risk['harmful_changes']/risk['timely_reviews'] if risk['timely_reviews'] else np.nan
        uncertain[0][i,j]=a['ci_low']<=0<=a['ci_high']
        uncertain[1][i,j]=b['ci_low']<=0<=b['ci_high']
    for k,ax in enumerate(axes.flat):
        if k<2:
            limit=max(float(np.nanmax(np.abs(values[k]))),.01)
            im=ax.imshow(values[k],origin='lower',aspect='auto',cmap='PuOr_r' if k==0 else 'PuOr',vmin=-limit,vmax=limit)
            ii,jj=np.where(uncertain[k]);ax.scatter(jj,ii,marker='x',s=9,lw=.5,color='.3')
        else:
            im=ax.imshow(values[k],origin='lower',aspect='auto',cmap='cividis',vmin=0,vmax=1 if k==2 else max(.2,np.nanmax(values[k])))
        # This categorical display spaces sampled settings evenly. Interpolation
        # places only the analytical boundary; heatmap cells are never interpolated.
        boundary=np.interp((1-.4)*.25/.4,cs,np.arange(len(cs)))
        ax.axhline(boundary,color='black',ls='--',lw=.8)
        ax.set_xticks(range(len(slacks)));ax.set_xticklabels([f'{x:g}' for x in slacks])
        ax.set_yticks(range(len(cs)));ax.set_yticklabels([f'{x:g}' for x in cs])
        ax.set(xlabel='Deadline slack multiplier',ylabel='Correction probability c')
        panel(ax,chr(97+k),titles[k])
        fig.colorbar(im,ax=ax,fraction=.045,pad=.025)
    fig.tight_layout(pad=.8,w_pad=.8,h_pad=1.3)
    save(fig,'regime_map',
        f'Synthetic six-job queues, p=0.4, h=0.25, one reviewer, full authority. This is a declared slice of the full c×h×slack grid. '
        f'Panel a is no-review loss minus search loss with harm ignored in admission/objective; positive is beneficial. '
        f'Panel b is search minus development-selected {simple} loss under common signed admission; negative favors search. '
        'Crosses mark pointwise paired 95% bootstrap intervals containing zero, including mechanical ties; they do not establish equivalence. '
        'Panel c is timely reviews divided by six. Panel d is harmful changes divided by timely reviews (blank means no timely reviews). '
        'Dashed lines mark the analytical timely zero-gain threshold c=0.375. '
        'Axes show categorical sampled values with equal spacing, not interpolation. Each cell uses 384 independent scenarios, paired across policies. '
        'No cell is a new empirical HVAC/retail observation; the empirical uncertainty region is plotted separately. '
        'The displayed h=0.25 slice is secondary; the frozen primary congestion slice uses c=0.7,h=0.1.',out)
    fig,axes=plt.subplots(3,2,figsize=(4.85,5.9))
    specs=[('rank_reversal','Reversal parameter λ'),
           ('risk_bias','Error estimate bias'),
           ('correction_bias','Correction estimate bias'),
           ('harm_bias','Harm estimate bias'),
           ('duration_bias','Relative duration bias'),
           ('duration_safety','Assumed duration / true mean')]
    for k,(ax,(axis,xlabel)) in enumerate(zip(axes.flat,specs)):
        block=sorted([c for c in conditions if c['family']=='B' and c['axis']==axis],key=lambda c:c['level'])
        for comparison,color,label in [('search_minus_'+simple,'#0072B2','search − '+simple),
            ('search_minus_no_review','#D55E00','search − no review')]:
            effect=[contrasts[c['condition_id'],'signed',comparison,'loss'] for c in block]
            x=[c['level'] for c in block]
            ax.plot(x,[r['mean'] for r in effect],'o-',ms=2.3,color=color,label=label)
            ax.fill_between(x,[r['ci_low'] for r in effect],[r['ci_high'] for r in effect],color=color,alpha=.15,lw=0)
        ax.axhline(0,color='.4',lw=.7)
        ax.set(xlabel=xlabel,ylabel='Realized loss difference')
        panel(ax,chr(97+k),axis.replace('_',' ').capitalize())
        if k==0: ax.legend(frameon=False)
    fig.tight_layout(pad=.8,w_pad=.8,h_pad=1.4)
    save(fig,'estimation_boundaries',
        f'Fixed synthetic truth while scheduler beliefs change. Lines compare search with development-selected {simple} and no review; positive is worse. '
        'Each point contains 384 independent scenarios paired across policies and perturbation levels; shading is pointwise 95% paired bootstrap uncertainty, not simultaneous bands. '
        'Only rank reversal contrasts are primary in B. Estimated p=(1−λ)p+λ(1−p), so λ=0.5 is uninformative; '
        'ranks are exactly preserved below 0.5 and exactly reversed above it while calibration changes continuously. '
        'A separately declared permutation diagnostic preserves the risk multiset. Panels b–d add the shown bias to estimated probabilities and clip to [0,1]. '
        'Panel f uses a fixed bounded two-point duration distribution: 0.5 times mean with probability 0.9, 5.5 times mean with probability 0.1. '
        'At multiplier 1 the scheduler has the exactly correct mean, but does not know future realized durations. '
        'This bounded mixture is not a mathematically heavy-tailed law; a separately declared Pareto diagnostic is reported in the supplement data. '
        'The true-information references and estimated/conditional-mean objectives are retained in the saved tables; these panels show realized loss.',out)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--base',type=Path,default=BASE)
    parser.add_argument('--only',choices=['scaling','empirical','ab'])
    args=parser.parse_args()
    out=args.base/'figures'
    selected=[args.only] if args.only else ['scaling','empirical','ab']
    for name in selected:
        globals()[name](args.base,out)

if __name__=='__main__':main()
