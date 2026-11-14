"""Readable scientific figures from preserved results and frozen follow-up runs.

No inference or experiments run here. Each figure has at most two panels, 9+ pt
text at a 4.85-inch manuscript width, explicit effect signs and uncertainty.
"""
import argparse
import csv
import gzip
import hashlib
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.ticker import PercentFormatter
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
OLD=ROOT/'artifacts/review_breaking_points'
OUT=ROOT/'artifacts/review_figure_followup'
BLUE='#0072B2'; ORANGE='#D55E00'; GREEN='#009E73'; GRAY='#60656B'; PURPLE='#CC79A7'
SOURCES=set()
FIGURES=[]


def read_json(path):
    SOURCES.add(path)
    return json.loads(path.read_text())


def read_csv(path):
    SOURCES.add(path)
    with (gzip.open(str(path),'rt') if path.suffix=='.gz' else path.open()) as f:
        result=list(csv.DictReader(f))
    for row in result:
        for k,v in row.items():
            try: row[k]=float(v)
            except (TypeError,ValueError):pass
    return result


def write_csv(name,rows):
    path=OUT/'plot_data'/name
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader();writer.writerows(rows)


def bootstrap(values,seed=771903,draws=2000):
    values=np.asarray(values,dtype=float)
    rng=np.random.RandomState(seed)
    estimates=values[rng.randint(0,len(values),(draws,len(values)))].mean(axis=1)
    lo,hi=np.percentile(estimates,[2.5,97.5])
    return dict(mean=float(values.mean()),ci_low=float(lo),ci_high=float(hi))


def style():
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,
        'axes.titlesize':10.5,'axes.titleweight':'bold','axes.labelsize':10,
        'xtick.labelsize':10,'ytick.labelsize':10,'legend.fontsize':10,
        'axes.spines.top':False,'axes.spines.right':False,'axes.axisbelow':True,
        'grid.color':'#DCE1E5','grid.linewidth':.55,'pdf.fonttype':42,
        'svg.fonttype':'none','lines.linewidth':1.7,'savefig.dpi':360})


def canvas(title,subtitle,height=6.3):
    fig,axes=plt.subplots(2,1,figsize=(4.85,height))
    fig.subplots_adjust(left=.185,right=.97,top=.805,bottom=.18,hspace=.65)
    fig.suptitle(title,fontsize=13,fontweight='bold',y=.985)
    fig.text(.5,.875,subtitle,ha='center',va='center',fontsize=9.5)
    for ax in axes:ax.grid(axis='y')
    return fig,axes


def panel(ax,letter,title):
    ax.set_title(letter+'  '+title,loc='left',pad=8)


def ribbon(ax,x,block,color,label,marker='o',ls='-'):
    mean=np.array([r['mean'] for r in block]);lo=[r['ci_low'] for r in block];hi=[r['ci_high'] for r in block]
    ax.fill_between(x,lo,hi,color=color,alpha=.16,lw=0)
    ax.plot(x,mean,marker=marker,ms=4,color=color,label=label,ls=ls)
    return mean


def zero(ax):
    ax.axhline(0,color=GRAY,lw=1,zorder=1)


def save(fig,name,caption,footer):
    folder=OUT/'figures';folder.mkdir(parents=True,exist_ok=True)
    fig.text(.185,.045,footer,ha='left',va='center',fontsize=9,linespacing=1.4)
    for ext in ('pdf','svg','png'):
        path=folder/(name+'.'+ext)
        fig.savefig(path,facecolor='white')
        if ext=='svg':path.write_text('\n'.join(s.rstrip() for s in path.read_text().splitlines())+'\n')
    (folder/(name+'.caption.txt')).write_text(caption+'\n')
    # Keep the figure alive for a vector PDF booklet, then close in main.
    FIGURES.append(dict(name=name,caption=caption,figure=fig))


def congestion():
    decl=read_json(OLD/'ab/confirmation_declaration.json')
    conditions=sorted([c for c in decl['conditions'] if c['family']=='A' and c['c']==.7 and c['h']==.1],key=lambda c:c['slack'])
    pairs=read_csv(OLD/'ab/paired.csv')
    effects=[];completion=[]
    for condition in conditions:
        cid=condition['condition_id'];slack=condition['slack']
        row=next(r for r in pairs if r['condition_id']==cid and r['admission']=='signed' and r['comparison']=='search_minus_greedy' and r['metric']=='loss')
        effects.append(dict(slack=slack,source='main_confirmation',mean=row['mean'],ci_low=row['ci_low'],ci_high=row['ci_high']))
        raw=read_csv(OLD/'ab/confirmation'/(cid+'.csv.gz'))
        for policy in ('search','greedy'):
            vals=[r['timely_reviews']/6 for r in raw if r['admission']=='signed' and r['policy']==policy]
            completion.append(dict(slack=slack,policy=policy,source='main_confirmation',**bootstrap(vals)))
    abundance=read_csv(OLD/'ab/abundance_control/raw.csv.gz')
    grouped={p:{r['seed']:r for r in abundance if r['policy']==p} for p in ('search','greedy')}
    delta=[grouped['search'][s]['loss']-grouped['greedy'][s]['loss'] for s in sorted(grouped['search'])]
    effects.append(dict(slack=24.,source='independent_abundance_control',**bootstrap(delta)))
    for policy in ('search','greedy'):
        completion.append(dict(slack=24.,policy=policy,source='independent_abundance_control',**bootstrap([r['timely_reviews']/6 for r in grouped[policy].values()])))
    write_csv('congestion_effect.csv',effects);write_csv('congestion_completion.csv',completion)
    fig,(ax,bx)=canvas('Ordering helps most\nwhen requests compete','Saved synthetic results · six requests, one reviewer')
    x=[r['slack'] for r in effects[:-1]]
    ribbon(ax,x,effects[:-1],BLUE,'Search − greedy')
    ax.errorbar(24,effects[-1]['mean'],yerr=[[effects[-1]['mean']-effects[-1]['ci_low']],[effects[-1]['ci_high']-effects[-1]['mean']]],fmt='D',color=PURPLE,ms=5)
    zero(ax);ax.set_ylabel('Search − greedy loss');ax.set_ylim(-.98,.16)
    ax.text(.03,.12,'Below zero: search helps',color=BLUE,transform=ax.transAxes,fontsize=9)
    panel(ax,'A','Gain peaks at intermediate slack')
    for p,color,ls in [('search',BLUE,'-'),('greedy',ORANGE,'--')]:
        block=[r for r in completion if r['policy']==p and r['slack']<24]
        ribbon(bx,x,block,color,p.capitalize(),ls=ls)
    bx.scatter([24],[1],marker='D',color=PURPLE,s=30,zorder=5,label='Abundance control')
    bx.set_ylabel('Reviews completed in time');bx.yaxis.set_major_formatter(PercentFormatter(1));bx.set_ylim(0,1.13)
    bx.legend(frameon=False,loc='upper left',bbox_to_anchor=(0,1.02),fontsize=10)
    panel(bx,'B','More requests finish as slack increases')
    for axis in (ax,bx):
        axis.set_xscale('log');axis.set_xlim(.65,29)
        axis.set_xticks([.75,1.5,3,6,18,24]);axis.set_xticklabels(['0.75','1.5','3','6','18','24'])
        axis.set_xticks([],minor=True)
        axis.axvspan(22,27,color=PURPLE,alpha=.07,zorder=-1)
    bx.set_xlabel('Deadline multiplier (more time →)')
    save(fig,'01_congestion',
      'Replot of the frozen primary A slice p=0.4,c=0.7,h=0.1, full authority and common signed admission. '
      'Loss is search minus development-selected greedy; negative favors search. Ribbons are pointwise 95% scenario-paired bootstrap intervals. '
      'There are 384 independent seeds reused across main settings. The diamond at 24 is the separately declared secondary abundance control with 384 different seeds; '
      'it is not connected to the main curve. Every review policy completes all 6 jobs and exactly ties there. '
      'Main setting 18 is not an all-order guarantee despite observed 100% search completion. Setting 0.75 has 10.7% timely completion; the policy tie is not zero review activity. '
      'No extra empirical source cases are created by this replot. Completion intervals are recomputed from saved scenario rows using 2000 draws and seed 771903.',
      'Ribbons: pointwise 95% paired intervals.\nDiamond: independent abundant-capacity control.')


def planning():
    timing=read_csv(OLD/'scaling/latency_summary.csv')
    pairs=read_csv(OLD/'scaling/paired_effects.csv')
    keep=[r for r in pairs if r['planner']=='exact' and r['metric']=='expected_loss' and r['seconds_per_tick'] in (0,.01,1)]
    write_csv('planning_effect.csv',keep)
    fig,(ax,bx)=canvas('A better plan can finish\ntoo late to help','Saved CPU benchmark · 32 paired queues per size')
    for policy,color,label in [('greedy',ORANGE,'Greedy'),('exact',BLUE,'Bounded exact search')]:
        block=sorted([r for r in timing if r['planner']==policy],key=lambda r:r['n'])
        x=[r['n'] for r in block];y=[r['median_seconds']*1000 for r in block]
        ax.plot(x,y,'o-',ms=4,color=color,label=label)
        ax.fill_between(x,y,[r['p95_seconds']*1000 for r in block],color=color,alpha=.15)
    ax.axhline(150,color=GRAY,ls=':',lw=1);ax.text(.98,.88,'150 ms search limit',ha='right',transform=ax.transAxes,fontsize=9)
    ax.set(xscale='log',yscale='log',ylabel='Planning time (ms)',xlabel='Requests in the queue')
    ax.set_xticks([4,8,12,24,48,96]);ax.set_xticklabels(['4','8','12','24','48','96']);ax.set_xticks([],minor=True)
    ax.legend(frameon=False,loc='upper right',bbox_to_anchor=(1,.86));panel(ax,'A','Search reaches its time limit')
    for mapping,color,label,ls in [(0,GRAY,'No planning delay','--'),(.01,ORANGE,'0.01 second / tick','-'),(1,BLUE,'1 second / tick','-')]:
        block=sorted([r for r in keep if r['seconds_per_tick']==mapping],key=lambda r:r['n'])
        values=[dict(mean=r['difference'],ci_low=r['ci_low'],ci_high=r['ci_high']) for r in block]
        ribbon(bx,[r['n'] for r in block],values,color,label,ls=ls)
    zero(bx);bx.set(xlabel='Requests in the queue',ylabel='Expected loss − greedy')
    bx.set_xticks([4,6,8,10,12]);bx.legend(frameon=False,loc='upper left')
    panel(bx,'B','Delay can reverse the scheduling gain')
    save(fig,'03_planning_delay',
      'Saved scaling confirmation on Intel Core i5-10400, one logical-CPU affinity, Python 3.8.10. '
      'Panel A shows measured median latency with shading to p95; these are distribution quantiles, not confidence bands. '
      'Search has a 150 ms cooperative wall cap and returns its incumbent on timeout: 0, 0, 0, 1, 24 timeouts at queue sizes 4, 6, 8, 10, 12, each out of 32. '
      'Panel B compares expected operational loss with greedy under three unit assumptions. All curves charge the relevant planner\'s own latency, except the dashed no-delay control. '
      'Shading is pointwise 95% paired bootstrap uncertainty. Units are assumptions, not observed human review times. '
      'Planning blocks dispatch once before any review starts; expired planned jobs are skipped. There are no future arrivals or ongoing reviews. '
      'The overhead crossover is hardware-, implementation- and workload-dependent; no exact optimality is claimed for timeouts.',
      'A shading: median to 95th percentile.\nB: paired 95% intervals; tick units are assumed.\nTimeouts return incumbents, not exact optima.')


def reviewers():
    old=read_json(OLD/'empirical/historical_summary.json')
    new=read_json(OLD/'reviewer/summary.json')['evaluation']
    data=[]
    for name,summary in [('Qwen',old),('Phi',new)]:
        for metric in ('correction','harm'):
            data.append(dict(reviewer=name,metric=metric,count=summary['counts'][metric],windows=54))
    write_csv('reviewer_transitions.csv',data)
    effects=[dict(reviewer=name,mean=s['g_net_gain']['estimate'],ci_low=s['g_net_gain']['low'],ci_high=s['g_net_gain']['high']) for name,s in [('Qwen',old),('Phi',new)]]
    write_csv('reviewer_net_gain.csv',effects)
    fig,(ax,bx)=canvas('The measured reviewers\nrarely repaired mistakes','Same 54 saved proposals · 18 days · one HVAC unit')
    x=np.arange(2);width=.32
    for offset,metric,color,label in [(-width/2,'correction',BLUE,'Corrected an error'),(width/2,'harm',ORANGE,'Damaged a correct proposal')]:
        values=[s['counts'][metric] for s in (old,new)]
        bars=ax.bar(x+offset,values,width,color=color,label=label)
        for bar,val in zip(bars,values):ax.text(bar.get_x()+bar.get_width()/2,val+.17,str(val),ha='center',fontsize=11,fontweight='bold',color=color)
    ax.set_xticks(x);ax.set_xticklabels(['Qwen reviewer','Phi reviewer']);ax.set_ylim(0,8.8);ax.set_yticks([0,2,4,6,8]);ax.set_ylabel('Observed changes (count)')
    ax.legend(frameon=False,loc='upper right',fontsize=10);panel(ax,'A','Observed corrections and harmful changes')
    for i,(row,color) in enumerate(zip(effects,[BLUE,PURPLE])):
        bx.errorbar(row['mean'],i,xerr=[[row['mean']-row['ci_low']],[row['ci_high']-row['mean']]],fmt='o',color=color,ms=6,capsize=4)
    bx.axvline(0,color=GRAY,lw=1);bx.set_yticks([0,1]);bx.set_yticklabels(['Qwen','Phi']);bx.set_ylim(1.6,-.6)
    bx.set_xlim(-.24,.045);bx.set_xticks([-.2,-.1,0]);bx.set_xlabel('Net accuracy gain over no review');bx.grid(axis='x');bx.grid(False,axis='y')
    bx.text(.03,.93,'Negative values mean worse outcomes',transform=bx.transAxes,fontsize=9,color=ORANGE)
    panel(bx,'B','Net gain and day-level uncertainty')
    save(fig,'04_reviewer_evidence',
      'Observed transition counts for the original Qwen reviewer and new Phi-3.5-mini reviewer on the same saved Qwen proposals. '
      'There are 35 initially incorrect and 19 initially correct proposals. Counts in panel A use the full 54-window denominator and should not be read as conditional probabilities. '
      'Qwen corrects 1 and harms 6; Phi corrects 0 and harms 1. Panel B shows net correct-count gain divided by 54 and mode-stratified day-block 95% percentile bootstrap intervals (5000 draws), '
      'not an equipment-population interval. The new Phi responses are retrospective case reuse with a development-frozen format adapter and a distinct BF16 runtime. '
      'Strict-parser sensitivity has the same transition counts. Zero observed Phi corrections does not establish zero population correction probability. '
      'Neither graph establishes a statistically confirmed model-family improvement, and neither changes the frozen proposal outcomes.',
      'Intervals resample whole days, not individual windows.\nPhi cases are retrospective; zero events ≠ zero risk.')


def duration():
    path=OUT/'duration_refinement'
    paired=read_csv(path/'paired.csv');summary=read_csv(path/'summary.csv')
    # Exact strings and metric names are validated against the experiment schema.
    loss=sorted([r for r in paired if r['comparison']=='search_minus_greedy' and r['metric']=='loss'],key=lambda r:r['ratio'])
    if not loss:raise ValueError('duration paired schema missing search_minus_greedy/loss')
    write_csv('duration_loss.csv',loss)
    fig,(ax,bx)=canvas('Duration errors can reverse\nthe value of search','Fresh synthetic confirmation · fixed truth across estimates')
    x=[r['ratio'] for r in loss]
    band=[dict(mean=r['mean'],ci_low=r['simultaneous_low'],ci_high=r['simultaneous_high']) for r in loss]
    ribbon(ax,x,band,BLUE,'Search − greedy')
    zero(ax);ax.axvline(1,color=GRAY,ls=':',lw=1);ax.axvline(.75,color=PURPLE,ls=':',lw=1)
    ax.set_ylabel('Search − greedy loss');panel(ax,'A','Above zero: search performs worse')
    for policy,color,ls in [('search',BLUE,'-'),('greedy',ORANGE,'--')]:
        block=sorted([r for r in summary if r['policy']==policy and r['metric']=='deadline_misses'],key=lambda r:r['ratio'])
        ribbon(bx,[r['ratio'] for r in block],block,color,policy.capitalize(),ls=ls)
    bx.axvline(1,color=GRAY,ls=':',lw=1);bx.axvline(.75,color=PURPLE,ls=':',lw=1)
    bx.set_ylabel('Late reviews per queue');bx.set_xlabel('Estimated duration / true duration')
    bx.legend(frameon=False,loc='upper right');panel(bx,'B','False feasibility causes late completions')
    for axis in (ax,bx):
        axis.set_xlim(min(x)-.03,max(x)+.03);axis.set_xticks([.5,.75,1,1.25])
    save(fig,'02_duration_estimates',
      'New follow-up using the unchanged six-job B truth generator and 1536 fresh independent scenario seeds at 13 duration-estimate ratios. All policies see the same estimated durations; p,c,h are accurate. '
      'Truth and potential outcomes are fixed across duration-estimate ratios. Negative search-minus-greedy loss favors search. '
      'The gray dotted line is accurate duration; the purple dotted line is ratio 0.75, the inclusive feasibility boundary for a true 2-tick job with a 1.5-tick cutoff. '
      'Panel A uses an approximate 95% fixed-standard-error max-t bootstrap simultaneous band across the 13 primary contrasts. Panel B uses pointwise 95% intervals. '
      'Dense grid settings locate a sign-change bracket, not an exact continuous threshold; the finite support of the constructed duration/deadline distributions can create steps. '
      'Panel B counts completed reviews that finish after their own cutoff, not all unreviewed opportunities. '
      'No planning-delay cost is charged here. The robust sign-change bracket is 0.75 to 0.9; 0.751 remains uncertain despite a sharp feasibility jump. '
      'Line segments join sampled settings for orientation and do not fit a continuous zero crossing.',
      'A: simultaneous 95% band over 13 tested ratios.\nB: pointwise intervals. Gray line: accurate duration.')


def joint():
    path=OUT/'joint_timing';data=read_csv(path/'summary.csv')
    # Implemented after the isolated joint-distribution experiment schema freezes.
    policy='marginal_admission'
    available=sorted({r['policy'] for r in data})
    if policy not in available:raise ValueError('joint policy schema: '+str(available))
    gain=sorted([r for r in data if r['policy']==policy and r['metric']=='gain'],key=lambda r:r['theta'])
    if not gain:raise ValueError('joint gain schema missing')
    fig,(ax,bx)=canvas('Identical averages can hide\nopposite review outcomes','New synthetic test · timing depends on review outcome')
    x=[r['theta'] for r in gain]
    ribbon(ax,x,gain,BLUE,'Simulated gain')
    ax.plot(x,[r['analytic'] for r in gain],color='black',ls=':',lw=1.2,label='Exact joint expectation')
    ax.axhline(.05,color=ORANGE,ls='--',lw=1.5,label='Independence assumption')
    zero(ax);ax.set_ylabel('Review gain per proposal');ax.legend(frameon=False,loc='upper left',fontsize=10)
    panel(ax,'A','Timely-review value crosses zero')
    for metric,color,label,ls in [('corrections',BLUE,'Timely corrections','-'),('harmful_changes',ORANGE,'Timely harmful changes','--')]:
        block=sorted([r for r in data if r['policy']==policy and r['metric']==metric],key=lambda r:r['theta'])
        ribbon(bx,[r['theta'] for r in block],block,color,label,ls=ls)
    bx.axhline(.25,color=GRAY,ls=':',lw=1.2,label='Same 25% timely probability')
    bx.set_ylim(-.012,.46)
    bx.set_yticks([0,.1,.2,.3,.4])
    bx.set_ylabel('Fraction of proposals');bx.yaxis.set_major_formatter(PercentFormatter(1));bx.legend(frameon=False,loc='upper left',fontsize=10)
    panel(bx,'B','Which reviews finish matters')
    for axis in (ax,bx):axis.set_xlim(-1.3,1.3);axis.set_xticks([-1,0,1]);axis.set_xticklabels(['Harms\nfinish early','Independent','Corrections\nfinish early'])
    save(fig,'05_timing_quality',
      'Constructed isolated-review experiment; there is no queue competition or learned policy. '
      'Initial error p=.5, conditional correction c=.6, conditional harm h=.2, and marginal completion probability .25 are fixed at every coupling. '
      'Review durations are .5 or 1.5 ticks, with mean 1.25 and inclusive deadline 1.25. Dependence alone changes which outcomes finish in time. '
      'The false independence product is .25*(.5*.6-.5*.2)=.05 at every setting; the correct joint expected gain varies from −.10 to +.25 and crosses zero at θ=−1/3. '
      'Points and pointwise scenario-bootstrap intervals use 2048 independent batches of 32 isolated trials, compared against exact analytical expectations. '
      'All trials share outcomes across coupling settings; batches, not individual pooled trials, are the replication units. '
      'This demonstrates a dependence mechanism, not a claim that empirical HVAC quality has that timing dependence.',
      'Error rate, correction/harm rates and duration\ndistribution stay fixed; only their dependence changes.')


def finish():
    folder=OUT/'figures'
    with PdfPages(folder/'figure_booklet.pdf') as pdf:
        for item in sorted(FIGURES,key=lambda x:x['name']):pdf.savefig(item['figure'])
        metadata=pdf.infodict();metadata['Title']='Review breaking points: readable findings';metadata['Author']='OverseeingManyLLMs research artifacts'
    catalog=[]
    for item in sorted(FIGURES,key=lambda x:x['name']):
        catalog.append(dict(name=item['name'],caption=item['caption'],width_inches=4.85,min_text_points=9))
        plt.close(item['figure'])
    sources={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(SOURCES)}
    manifest=dict(figures=catalog,sources_sha256=sources,python_plot_source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  numpy=np.__version__,matplotlib=matplotlib.__version__,png_dpi=360,
                  explanation='Derived plot-data tables and graphics only; original results are read-only. Bootstrap replot selection is explicit per caption.')
    (OUT/'figure_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--only',nargs='*',choices=['congestion','duration','planning','reviewers','joint']);args=parser.parse_args()
    style()
    for name in args.only or ['congestion','duration','planning','reviewers','joint']:globals()[name]()
    finish()

if __name__=='__main__':main()
