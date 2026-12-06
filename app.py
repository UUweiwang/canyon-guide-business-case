import streamlit as st
import pandas as pd
import altair as alt

st.set_page_config(page_title='Canyon Guide | Business Case', page_icon='📊', layout='wide')
NAVY, TEAL = '#173B4C', '#27877D'
st.markdown('''<style>
.block-container {max-width: 1250px; padding-top: 2rem;}
.hero {background:#173B4C;color:white;padding:28px 32px;border-radius:12px;margin-bottom:20px;}
.hero h1 {color:white;margin:8px 0;font-size:2.5rem;}
.hero p {color:#D4E6EB;margin:6px 0;}
[data-testid="stMetric"] {border:1px solid #D8E3E6;border-radius:10px;padding:14px;}
</style>''', unsafe_allow_html=True)

st.markdown('''<div class="hero"><p>CANYON HEALTH | AI CONSULTING PROJECT</p><h1>Canyon Guide</h1><p>Business Value &amp; Implementation Strategy</p><p>Executive Decision Support Tool · Victoria (Wei) Wang · Group 8</p></div>''', unsafe_allow_html=True)
st.caption('Academic prototype | Planning estimates, not validated financial outcomes. No employee records or live workflow connections.')

# All values other than case baselines are editable planning assumptions.
with st.sidebar:
    st.header('Planning assumptions')
    st.caption('Adjust the inputs to explore investment sensitivity.')
    volume = st.number_input('Monthly onboarding questions', min_value=0, max_value=100000, value=620, step=10)
    rate = st.slider('Effective AI resolution rate (%)', 0, 100, 40, 5)
    minutes = st.slider('Net staff time saved per question (min)', 0, 60, 10)
    wage = st.number_input('Loaded staff hourly cost ($)', min_value=0.0, value=35.0, step=5.0)
    setup = st.number_input('Initial implementation cost ($)', min_value=0.0, value=5000.0, step=500.0)
    running = st.number_input('Monthly operating cost ($)', min_value=0.0, value=300.0, step=50.0)
    months = st.slider('First-year benefit realization (months)', 0, 12, 12, help='Select 9 to model a three-month preparation and pilot period with no credited benefits.')
    st.caption('Operating costs are charged for all 12 months. Time savings are net of routine interaction support; recurring overhead is separate.')

def calculate(v, r, m, w, s, c, active):
    handled = v*r/100
    hours = handled*m/60
    monthly_value = hours*w
    benefit = monthly_value*active
    cost = s+12*c
    net = benefit-cost
    roi = net/cost*100 if cost else None
    payback = s/(monthly_value-c) if monthly_value>c else None
    denom = v*m/60*w*active
    breakeven = cost/denom*100 if denom>0 else None
    return dict(handled=handled,hours=hours,monthly_value=monthly_value,benefit=benefit,cost=cost,net=net,roi=roi,payback=payback,breakeven=breakeven)

def money(x): return f'${x:,.0f}' if x>=0 else f'-${abs(x):,.0f}'
def pct(x): return 'N/A' if x is None else f'{x:,.1f}%'
def pay(x): return 'Not reached' if x is None else f'{x:,.1f} months'

r=calculate(volume,rate,minutes,wage,setup,running,months)
st.header('01 | Current business performance')
for row in [[('Monthly onboarding volume','160'),('Monthly questions','620'),('Not ready by start date','29%')],[('Multiple follow-ups','34%'),('Unsure of next steps','41%'),('Average resolution time','1.8 days')]]:
    for col,(label,value) in zip(st.columns(3),row): col.metric(label,value)
st.caption('Source: Canyon Health Current Workflow, Operational Snapshot. Resolution time is in business days. Post-start access/training corrections: 9%.')
st.write('**Value proposition:** grounded guidance reduces repetitive questions; structured routing and human-reviewed referral drafts improve handoffs; audit records improve accountability. Existing systems and authorized staff retain approvals and final readiness decisions.')

st.header('02 | Interactive business value simulator')
st.caption('Change the inputs in the sidebar. Effective resolution is the share of all questions resolved without equivalent manual support, not AI answer accuracy.')
for row in [[('Monthly effective resolutions',f"{r['handled']:,.1f}"),('Monthly staff hours recovered',f"{r['hours']:,.1f}"),('First-year hours recovered',f"{r['hours']*months:,.1f}")],[('First-year capacity value',money(r['benefit'])),('First-year total cost',money(r['cost'])),('First-year net economic value',money(r['net']))],[('First-year economic ROI',pct(r['roi'])),('Steady-state simple payback',pay(r['payback'])),('First-year break-even resolution rate',pct(r['breakeven']))]]:
    for col,(label,value) in zip(st.columns(3),row): col.metric(label,value)
if r['breakeven'] is not None and r['breakeven']>100:
    st.warning('Break-even is not achievable through question resolution alone under these assumptions.')
if r['net']<0: st.warning('Projected first-year economic value is negative under these assumptions. Refine the proposal or consider simpler alternatives.')
else: st.info('Projected first-year economic value is non-negative. A controlled pilot is still required before any expansion decision.')
st.caption('Capacity value is not guaranteed cash savings. Simple payback assumes steady-state monthly benefits and excludes ramp-up. Additional savings from referral drafts and status monitoring are not monetized.')
with st.expander('Calculation methodology and cost assumptions'):
    st.markdown('''- Monthly hours = monthly questions × effective resolution rate × net minutes saved ÷ 60.
- First-year benefit = monthly hours × loaded hourly cost × benefit months.
- First-year cost = initial implementation + 12 × monthly operating cost.
- Economic ROI = (benefit − cost) ÷ cost × 100%.
- Simple payback = initial cost ÷ (steady-state monthly benefit − monthly operating cost), if positive.
- Break-even resolution rate = first-year cost ÷ potential first-year value at 100% resolution.

Default initial cost: $2,000 workflow/integration, $1,000 knowledge/governance, $1,000 testing/security, $1,000 training/change management. Default monthly cost: $100 platform/model usage, $100 maintenance/support, $100 monitoring/oversight. These are illustrative, not vendor quotations. Production privacy, identity and integration requirements may increase costs.''')

st.header('03 | Financial scenarios & sensitivity')
st.caption('Scenario rates and minutes are fixed to match the report; other inputs follow the sidebar. Default 12-month operation matches the report’s steady-state table.')
scenarios=[]
for name,rr,mm in [('Conservative',20,6),('Base case',40,10),('Optimistic',60,12)]:
    z=calculate(volume,rr,mm,wage,setup,running,months)
    scenarios.append({'Scenario':name,'Resolution rate':f'{rr}%','Minutes saved':mm,'Annual capacity value':z['benefit'],'First-year cost':z['cost'],'Net value':z['net'],'ROI':pct(z['roi']),'Payback':pay(z['payback'])})
df=pd.DataFrame(scenarios)
long=df.melt(id_vars='Scenario',value_vars=['Annual capacity value','First-year cost'],var_name='Measure',value_name='USD')
chart=alt.Chart(long).mark_bar(cornerRadiusTopLeft=3,cornerRadiusTopRight=3).encode(x=alt.X('Scenario:N',sort=['Conservative','Base case','Optimistic'],title=None),xOffset='Measure:N',y=alt.Y('USD:Q',axis=alt.Axis(format='$,.0f')),color=alt.Color('Measure:N',scale=alt.Scale(domain=['Annual capacity value','First-year cost'],range=[TEAL,'#91A5B6'])),tooltip=['Scenario','Measure',alt.Tooltip('USD:Q',format='$,.0f')]).properties(height=280)
st.altair_chart(chart,use_container_width=True)
st.dataframe(df,hide_index=True,use_container_width=True,column_config={c:st.column_config.NumberColumn(format='$%,.0f') for c in ['Annual capacity value','First-year cost','Net value']})
sens=pd.DataFrame({'Resolution rate (%)':list(range(101))})
sens['Net economic value']=sens['Resolution rate (%)'].map(lambda x:calculate(volume,x,minutes,wage,setup,running,months)['net'])
line=alt.Chart(sens).mark_line(color=TEAL,strokeWidth=3).encode(x='Resolution rate (%):Q',y=alt.Y('Net economic value:Q',axis=alt.Axis(format='$,.0f')),tooltip=['Resolution rate (%)',alt.Tooltip('Net economic value:Q',format='$,.0f')])
zero=alt.Chart(pd.DataFrame({'zero':[0]})).mark_rule(color='#8797A7',strokeDash=[5,4]).encode(y='zero:Q')
point=alt.Chart(pd.DataFrame({'Resolution rate (%)':[rate],'Net economic value':[r['net']]})).mark_circle(size=100,color=NAVY).encode(x='Resolution rate (%):Q',y='Net economic value:Q',tooltip=['Resolution rate (%)','Net economic value'])
st.altair_chart((line+zero+point).properties(height=250),use_container_width=True)

st.header('04 | Organizational readiness')
st.caption('Qualitative assessment based on the project report. These are prerequisites, not verified production readiness scores.')
readiness=[('Business process','Process and roles documented','Confirm HR ownership and escalation SLAs'),('Technology','n8n prototype developed','Approved hosting, identity and enterprise integration'),('Knowledge','Approved policy filtering demonstrated','Assign owners and review schedule'),('People','Stakeholder roles identified','Train users and human reviewers'),('Governance','Draft-only referrals and audit design','Privacy screening, access controls and retention approval'),('Change management','Business need identified','Validate adoption and communicate limits')]
st.dataframe(pd.DataFrame(readiness,columns=['Dimension','Current evidence','Required before deployment']),hide_index=True,use_container_width=True)

st.header('05 | 90-day bounded pilot')
phases=[('1 · Preparation & governance',1,15,'HR / IT / Security & Privacy','Approve scope, owners, baseline and controls'),('2 · Technical validation',16,30,'IT / HR / Policy owners','Validate routing, privacy, drafts, audit and failure paths'),('3 · Controlled pilot',31,60,'HR pilot manager / Reviewers','Measure adoption, handling time, accuracy and risk'),('4 · Evaluation & decision',61,90,'Leadership / Finance / IT','Compare alternatives; scale, refine, extend or stop')]
pdf=pd.DataFrame(phases,columns=['Phase','Start','End','Owner','Decision gate'])
pdf['End boundary']=pdf['End']+1
roadmap=alt.Chart(pdf).mark_bar(cornerRadius=4,size=24,color=TEAL).encode(x=alt.X('Start:Q',title='Pilot day',scale=alt.Scale(domain=[1,91])),x2='End boundary:Q',y=alt.Y('Phase:N',sort=[p[0] for p in phases],title=None),tooltip=['Phase','Start','End','Owner','Decision gate']).properties(height=180)
st.altair_chart(roadmap,use_container_width=True)
st.dataframe(pdf.drop(columns='End boundary'),hide_index=True,use_container_width=True)
a,b=st.columns(2); a.metric('Proposed initial pilot scope','10%'); b.metric('Approximate pilot participants','16')
st.caption('Approximately 16 employees over one month, based on 160 monthly cases. Extend the pilot if evidence is insufficient; this sample cannot establish organization-wide causal effects.')

st.header('06 | Success metrics & governance')
st.caption('Proposed targets, not achieved results. Compare similar cases and track handling time separately from elapsed resolution time.')
metrics=[('Not ready by start date','29%','≤23%'),('Multiple follow-ups','34%','≤27%'),('Unsure of next steps','41%','≤30%'),('Question resolution time','1.8 business days','≤1.2 business days'),('Post-start corrections','9%','≤7%'),('Effective AI resolution','Not measured','≥40%'),('Net staff time saved per resolved question','Not measured','≥10 minutes'),('Employee satisfaction','Not measured','≥4/5'),('Grounded answer accuracy','Not established','≥95%'),('Correct and applicable citations','Not established','≥95%'),('Sensitive request escalation','Not established','100%'),('Workflow execution success','Not established','≥98%'),('Required audit completeness','Not established','100%'),('Unauthorized actions / sending / data exposure','Not established','0 incidents')]
st.dataframe(pd.DataFrame(metrics,columns=['Metric','Baseline','Pilot target']),hide_index=True,use_container_width=True)
st.warning('Stopping rules: pause affected workflow for missed sensitive escalation, sensitive data exposure, unauthorized sending or modification, prohibited policy use, or critical routing/audit failure. Investigate, correct and retest before resuming.')

st.header('07 | Executive recommendation')
st.markdown('**Approve a limited 90-day pilot, not immediate full-scale deployment.** The financial model is a planning tool; actual adoption, net handling time, costs and control performance must be measured.')
for col,title,desc in zip(st.columns(3),['Scale','Refine or extend','Stop'],['Verified controls, acceptable technical performance and economic evidence supporting expansion.','Promising value but insufficient evidence, adoption or reliability.','Unresolved critical controls or inadequate value compared with simpler alternatives.']):
    with col: st.subheader(title); st.write(desc)
st.markdown('**Future priorities:** approved enterprise integrations with least privilege, validated status monitoring, continuous knowledge management, expanded evaluation and responsible expansion. Compare with improved FAQs, checklists and deterministic workflows before scaling.')
st.divider()
st.caption('Victoria (Wei) Wang | University of Utah MSBA | Group 8 · Academic consulting project. Source: team Final Project report, Sections 2, 4–6 and proposed Section 7. All financial assumptions and targets are illustrative.')
