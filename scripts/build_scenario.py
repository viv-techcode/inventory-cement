"""Rebuild the fixed-seed, date-priced construction planning scenario."""
import csv
import json
import math
from collections import defaultdict, deque
from datetime import date, timedelta
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
rng = np.random.default_rng(20261214)
START, END = date(2024, 4, 1), date(2026, 6, 30)
VOLUME_FACTOR = 0.0348
MAX_LEDGER_ROWS = 3000
SITES = ['Clement Town, Dehradun', 'GMS Road, Dehradun', 'ISBT-Transport Nagar, Dehradun', 'Jakhan, Dehradun', 'Paltan Bazaar, Dehradun', 'Sahastradhara Road, Dehradun']
# name, unit, cost, daily scale, pack, supplier lead
MATERIALS = [('Clay Bricks', 'piece', 7.3, 440, 500, 5), ('OPC Cement', '50 kg bag', 370, 34, 20, 6), ('TMT Fe500D 12 mm', 'kg', 58, 190, 100, 9), ('River Sand', 'm3', 2800, 3.6, 5, 4), ('Aggregate 20 mm', 'm3', 1750, 4.8, 5, 4)]
SUPPLIERS = ['Shivalik Building Products', 'Uttarakhand Cement & Trade Co', 'North Plains Steel Distributors', 'Ganga Valley Minerals', 'Doon Valley Aggregates']
CUSTOMERS = ['Doon Valley Contractors', 'Garhwal Civil Works', 'Hillview Developers', 'Doon Habitat Projects', 'Valley Stoneworks', 'Rajpur Road Builders']
PROJECT_TYPE = ['Individual house', 'Apartment development', 'School building', 'Hospital building', 'Office / commercial building']
SITE_PROJECT_MIX = [
    ['Individual house', 'Apartment development', 'School building'],
    ['Apartment development', 'Office / commercial building', 'Individual house'],
    ['Office / commercial building', 'Apartment development', 'Hospital building'],
    ['Individual house', 'Apartment development', 'Individual house'],
    ['Individual house', 'School building', 'Office / commercial building'],
    ['Apartment development', 'Hospital building', 'Individual house'],
]
PROJECT_SIZE = {
    'Individual house': 0.55,
    'Apartment development': 1.35,
    'School building': 1.05,
    'Hospital building': 1.15,
    'Office / commercial building': 1.10,
}
STAGE_USE = {
    0: {'Groundworks': .15, 'Structure': .38, 'Masonry': 1.00, 'Finishing': .20},  # bricks
    1: {'Groundworks': .82, 'Structure': 1.00, 'Masonry': .78, 'Finishing': .35}, # cement
    2: {'Groundworks': .48, 'Structure': 1.00, 'Masonry': .34, 'Finishing': .05}, # TMT
    3: {'Groundworks': .82, 'Structure': .65, 'Masonry': .78, 'Finishing': .20}, # sand
    4: {'Groundworks': .95, 'Structure': 1.00, 'Masonry': .44, 'Finishing': .08}, # aggregate
}
# Annual all-India WPI relatives for cement and steel use published annual
# averages. Bricks and bulk aggregates use conservative scenario indices until
# a dated Dehradun supplier quote is available; these are not retail invoices.
WPI_FACTOR = {
    'cement': {2024: 1.0, 2025: 134 / 137, 2026: 132 / 137},
    'steel': {2024: 1.0, 2025: 136 / 138, 2026: 132 / 138},
    'clay': {2024: 1.0, 2025: 1.025, 2026: 1.040},
    'bulk': {2024: 1.0, 2025: 1.025, 2026: 1.050},
}
PRICE_CATEGORY = ['clay', 'cement', 'steel', 'bulk', 'bulk']

def dated_price_factor(material_index: int, day: date) -> float:
    """Return a date-specific benchmark relative to the 2024-04 scenario anchor."""
    category = PRICE_CATEGORY[material_index]
    anchor = date(2024, 4, 1)
    first = date(2025, 4, 1)
    second = date(2026, 4, 1)
    if day < first:
        fraction = max(0.0, (day-anchor).days / (first-anchor).days)
        return WPI_FACTOR[category][2024] + fraction * (WPI_FACTOR[category][2025]-WPI_FACTOR[category][2024])
    if day < second:
        fraction = (day-first).days / (second-first).days
        return WPI_FACTOR[category][2025] + fraction * (WPI_FACTOR[category][2026]-WPI_FACTOR[category][2025])
    return WPI_FACTOR[category][2026]

def phase_name(progress: float) -> str:
    if progress < .16: return 'Groundworks'
    if progress < .62: return 'Structure'
    if progress < .88: return 'Masonry'
    return 'Finishing'

events, daily, orders = [], [], {}
stock, avg_cost, recent, pending = {}, {}, {}, defaultdict(list)
project_age = rng.integers(0, 180, (6, 3)).astype(float)
project_duration = rng.integers(140, 245, (6, 3))
project_types = np.array(SITE_PROJECT_MIX, dtype=object)
site_scale = [1.0, 1.18, 1.5, .83, .58, 1.12]
shock = np.ones(6)
price_shock = np.zeros(5)
sequence = 0

def emit(day, site, mat, kind, qty, price, cost, ref, party):
    events.append(dict(date=day.isoformat(), site=site, material=mat[0], unit=mat[1], quantity=round(qty,2), unit_price=round(price,2), unit_cost=round(cost,4), document_reference=ref, counterparty=party, event_type=kind))

for s, site in enumerate(SITES):
    for m, mat in enumerate(MATERIALS):
        key=(s,m)
        qty=math.ceil(mat[3]*VOLUME_FACTOR*site_scale[s]*12/mat[4])*mat[4]
        stock[key]=float(qty); avg_cost[key]=mat[2]; recent[key]=deque([mat[3]*VOLUME_FACTOR*site_scale[s]]*21,maxlen=21)
        emit(START,site,mat,'opening_balance',qty,mat[2]*1.12,mat[2],f'OPEN-{s+1}-{m+1}','Verified simulated opening count')

for t in range((END-START).days+1):
    day=START+timedelta(days=t)
    month=day.month
    rainy = rng.random() < ({6:.40,7:.72,8:.76,9:.45}.get(month,.12))
    rain = float(rng.gamma(1.8,18 if month in (7,8) else 7)) if rainy else 0.0
    # Simulated holiday/labour windows, not claims about exact festival dates.
    labour = .48 if ((month==11 and day.day<=7) or (month==3 and 10<=day.day<=14)) else 1.0
    seasonal={1:.90,2:1.02,3:1.12,4:1.14,5:1.22,6:.88,7:.58,8:.57,9:.86,10:1.21,11:1.04,12:.98}[month]
    if day.weekday()==0:
        price_shock=.88*price_shock+rng.normal(0,.006,5)
        # A modestly smoother weekly demand multiplier suits steady mid-size
        # trade while retaining independent site and daily variability.
        shock=.72*shock+.28*rng.lognormal(-.035,.22,6)
    for s,site in enumerate(SITES):
        if day.weekday()!=6 and rng.random()>.12:
            project_age[s] += max(.2, 1-rain/90)*labour
        for p in range(3):
            if project_age[s,p]>project_duration[s,p]:
                project_age[s,p]=-rng.integers(5,28)
                project_duration[s,p]=rng.integers(140,245)
                project_types[s,p]=rng.choice(SITE_PROJECT_MIX[s])
        phases=np.clip(project_age[s]/project_duration[s],0,1)
        active=project_age[s]>=0
        project_stages=[phase_name(float(value)) for value in phases]
        stage_counts={stage:sum(bool(active[p]) and project_stages[p]==stage for p in range(3)) for stage in ('Groundworks','Structure','Masonry','Finishing')}
        phase=max(stage_counts,key=stage_counts.get) if any(active) else 'Mobilization'
        active_project_types=[str(project_types[s,p]) for p in range(3) if active[p]]
        project_type_counts={kind:active_project_types.count(kind) for kind in set(active_project_types)}
        dominant_project_type=max(project_type_counts,key=project_type_counts.get) if project_type_counts else 'Mobilization'
        project_mix='; '.join(f'{kind}: {count}' for kind,count in sorted(project_type_counts.items())) or 'No active project'
        frame=stage_counts['Structure']
        foundation=stage_counts['Groundworks']
        pour=1+rng.binomial(1,.15 if frame else .04)*rng.uniform(1.1,2.8)
        common=VOLUME_FACTOR*site_scale[s]*seasonal*labour*shock[s]*max(.12,1-rain/95)*(.18 if day.weekday()==6 else 1)*rng.lognormal(-.025,.23)
        for m,mat in enumerate(MATERIALS):
            key=(s,m)
            name,unit,base,scale,pack,lead=mat
            received=0.0
            for shipment in list(pending[key]):
                if shipment['arrival']==day:
                    qty,cost=shipment['qty'],shipment['cost']
                    avg_cost[key]=(stock[key]*avg_cost[key]+qty*cost)/(stock[key]+qty)
                    stock[key]+=qty; received+=qty
                    emit(day,site,mat,'purchase_receipt',qty,cost,cost,shipment['number']+'/GRN-'+shipment['number'][3:],SUPPLIERS[m])
                    pending[key].remove(shipment)
            phase_factor=sum(
                PROJECT_SIZE[str(project_types[s,p])] * STAGE_USE[m][project_stages[p]]
                for p in range(3) if active[p]
            ) / max(1, int(active.sum()))
            work=pour if m in (1,3,4) else (1+rng.binomial(1,.11)*2 if m==2 else 1)
            demand=scale*common*phase_factor*work*rng.lognormal(-.025,.17)
            if rng.random()<(.13 if m in (0,2) else .04): demand=0
            demand=round(demand,2) if unit=='m3' else float(round(demand))
            cost=base*dated_price_factor(m,day)*math.exp(price_shock[m])*(1+(.08 if m in (3,4) and month in (7,8) else 0))
            available=stock[key]
            served=min(demand,available)
            if unit!='m3': served=math.floor(served)
            served=round(served,2)
            stockout=demand>served+.01
            emergency=False
            if stockout and rng.random()<.22:
                sequence+=1; number=f'PO-{sequence:06d}'
                qty=math.ceil((demand-served)/pack)*pack
                emergency_cost=cost*1.14
                orders[number]={'order_date':day.isoformat(),'expected_delivery_date':day.isoformat(),'actual_lead_days':0,'emergency':True}
                avg_cost[key]=(stock[key]*avg_cost[key]+qty*emergency_cost)/(stock[key]+qty)
                stock[key]+=qty; received+=qty
                emit(day,site,mat,'purchase_receipt',qty,emergency_cost,emergency_cost,number+'/GRN-'+number[3:],SUPPLIERS[m])
                served=demand; emergency=True
            if served>0:
                discount=.025 if served>scale*2.5 else 0
                price=cost*(1+(0.07 if m in (1,2) else .15)-discount+rng.normal(0,.009))
                # Repeated customer account, one daily invoice with material lines.
                emit(day,site,mat,'sale',served,price,avg_cost[key],f'INV-{day:%y%m%d}-{s+1:02d}',CUSTOMERS[(s+t//40)%6])
                stock[key]=round(stock[key]-served,2)
            waste=0.0; returned=0.0
            if served>0 and rng.random()<.09:
                waste=min(stock[key],served*rng.uniform(.002,.018 if m!=0 else .035))
                waste=round(waste,2) if unit=='m3' else float(math.floor(waste))
                if waste>0:
                    emit(day,site,mat,'adjustment',-waste,cost,avg_cost[key],f'WASTE-{t:04d}-{s+1}-{m+1}','Handling damage / site wastage')
                    stock[key]=round(stock[key]-waste,2)
            if served>0 and rng.random()<.012:
                returned=round(served*rng.uniform(.02,.09),2) if unit=='m3' else float(round(served*rng.uniform(.02,.09)))
                if returned>0:
                    emit(day,site,mat,'adjustment',returned,cost,avg_cost[key],f'RETURN-{t:04d}-{s+1}-{m+1}','Unused site material returned')
                    stock[key]=round(stock[key]+returned,2)
            recent[key].append(demand)
            mean=float(np.mean(recent[key])); pipeline=sum(x['qty'] for x in pending[key])
            if stock[key]+pipeline<mean*(lead+3) and len(pending[key])<2:
                qty=max(pack,math.ceil((mean*(lead+12)-stock[key]-pipeline)/pack)*pack)
                actual=max(1,int(round(lead+rng.normal(0,1.6)+(rng.integers(2,8) if rainy and rng.random()<.26 else 0))))
                sequence+=1; number=f'PO-{sequence:06d}'
                arrival=day+timedelta(days=actual)
                bulk=.018 if qty>scale*15 else 0
                supplier_factor=rng.uniform(.978,1.025)
                pending[key].append(dict(number=number,arrival=arrival,qty=qty,cost=round(cost*(1-bulk)*supplier_factor,4)))
                orders[number]={'order_date':day.isoformat(),'expected_delivery_date':(day+timedelta(days=lead)).isoformat(),'actual_lead_days':actual,'emergency':False}
            daily.append(dict(date=day.isoformat(),site=site,material=name,unit=unit,requested_qty=demand,fulfilled_qty=served,unfilled_qty=round(demand-served,2),wastage_qty=waste,returned_qty=returned,closing_stock=round(stock[key],2),rain_mm=round(rain,1),labour_factor=labour,project_phase=phase,dominant_project_type=dominant_project_type,active_project_count=int(active.sum()),project_mix=project_mix,stockout=int(stockout),emergency_purchase=int(emergency)))

# Consolidate high-frequency movement into dated half-month customer invoices and
# monthly site adjustments. Daily source data remains intact for weekly ML history.
from calendar import monthrange
from collections import defaultdict

rolled = []
grouped = defaultdict(list)
for row in events:
    day = date.fromisoformat(row['date'])
    if row['event_type'] == 'sale':
        period_end = min(date(day.year, day.month, monthrange(day.year, day.month)[1]), END)
        grouped[('sale', row['site'], row['material'], period_end, day.month)].append(row)
    elif row['event_type'] == 'adjustment':
        period_end = min(date(day.year, 12, 31), END)
        grouped[('adjustment', row['site'], row['material'], period_end, 'damage' if float(row['quantity']) < 0 else 'return')].append(row)
    else:
        rolled.append(row)

for key, rows in grouped.items():
    kind, site, material, period_end, bucket = key
    absolute_qty = sum(abs(float(row['quantity'])) for row in rows)
    signed_qty = sum(float(row['quantity']) for row in rows)
    if absolute_qty <= 0:
        continue
    unit_price = sum(abs(float(row['quantity'])) * float(row['unit_price']) for row in rows) / absolute_qty
    unit_cost = sum(abs(float(row['quantity'])) * float(row['unit_cost']) for row in rows) / absolute_qty
    if kind == 'sale':
        site_number = SITES.index(site) + 1
        customer = CUSTOMERS[(site_number - 1 + (period_end.month - 1) // 3) % len(CUSTOMERS)]
        reference = f'INV-{period_end:%y%m}-{site_number:02d}'
        party = customer
    else:
        reference = f'{"WASTE" if bucket == "damage" else "RETURN"}-{period_end:%y%m}-{SITES.index(site)+1:02d}-{MATERIALS[[m[0] for m in MATERIALS].index(material)][0][:3].upper()}'
        party = 'Handling damage / site wastage' if bucket == 'damage' else 'Unused site material returned'
    rolled.append(dict(date=period_end.isoformat(), site=site, material=material,
        unit=rows[0]['unit'], quantity=round(signed_qty, 2), unit_price=round(unit_price, 2),
        unit_cost=round(unit_cost, 4), document_reference=reference, counterparty=party,
        event_type=kind))

# Stable chronological order keeps receipt-before-sale balances valid at each
# reporting period while preserving individual goods receipts and opening counts.
event_priority = {'opening_balance': 0, 'purchase_receipt': 1, 'adjustment': 2, 'sale': 3}
rolled.sort(key=lambda x:(x['date'], event_priority[x['event_type']]))
events = rolled
# Month-end invoices can otherwise cross a small intra-month stock boundary
# after daily movements are consolidated. Cap each invoice line to stock on
# hand at posting time; the daily operating history remains unrounded.
period_stock = defaultdict(float)
for row in events:
    key = (row['site'], row['material'])
    quantity = float(row['quantity'])
    available = max(0.0, period_stock[key])
    safe_available = math.floor(available * 100 + 1e-9) / 100 if row['unit'] == 'm3' else math.floor(available + 1e-9)
    if row['event_type'] == 'adjustment' and quantity < -available:
        quantity = -safe_available
        row['quantity'] = round(quantity, 2)
    if row['event_type'] == 'sale' and quantity > available:
        quantity = safe_available
        row['quantity'] = round(quantity, 2)
    period_stock[key] += -quantity if row['event_type'] == 'sale' else quantity
if len(events) > MAX_LEDGER_ROWS:
    from collections import Counter
    raise RuntimeError(f'Consolidated ledger has {len(events)} rows; maximum is {MAX_LEDGER_ROWS}; types={dict(Counter(row["event_type"] for row in events))}.')
fields=['event_id','date','site','material','unit','quantity','unit_price','unit_cost','document_reference','counterparty','event_type']
with (ROOT/'data/construction_materials_ledger.csv').open('w',encoding='utf-8',newline='') as f:
    w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n'); w.writeheader()
    for i,row in enumerate(events,1): w.writerow({'event_id':f'L{i:06d}',**row})
with (ROOT/'data/daily_demand.csv').open('w',encoding='utf-8',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(daily[0]),lineterminator='\n'); w.writeheader(); w.writerows(daily)
received_pos={r['document_reference'].split('/')[0] for r in events if r['event_type']=='purchase_receipt'}
context={'synthetic':True,'seed':20261214,'date_start':str(START),'date_end':str(END),'description':'Mid-size Dehradun planning scenario. Ledger retains dated material prices and consolidates customer invoices by site/material/month; individual purchase receipts keep their recorded dates and adjustments are grouped by site/material/year. Daily activity follows project phases and seasonal factors with moderate variation appropriate to steady mid-size demand. Daily demand history remains available for weekly forecasting. Revenue target is approximately INR 6,000,000 across the full period. Public project names in dehradun_project_context.json provide sourced city context only and are not linked to ledger transactions. Prices are dated estimates, not supplier invoices. Unfilled demand is censored in the sales forecasting target.','business_scale':{'target_revenue_inr':6000000,'maximum_ledger_rows':MAX_LEDGER_ROWS,'volume_factor':VOLUME_FACTOR,'aggregation':'Sales invoices grouped by site/material/month; individual dated purchase receipts; annual grouped adjustments; daily operating history retained separately.'},'price_methodology':{'anchor_date':'2024-04-01','basis':'Indicative ex-GST INR per ledger unit. Cement and steel annual factors follow all-India WPI annual averages; brick and bulk factors are conservative scenario indices. Factors are linearly interpolated at fiscal-year boundaries. This is not a local invoice series.','sources':[{'title':'Economic Survey 2024-25, Table 4.2','url':'https://www.indiabudget.gov.in/budget2025-26/economicsurvey/doc/stat/tab4.2.pdf'},{'title':'Uttarakhand PWD Schedule of Rates portal','url':'https://mis.pwduk.in/pwd/sor'}]},'orders':{k:v for k,v in orders.items() if k in received_pos},'materials':[x[0] for x in MATERIALS],'project_types':PROJECT_TYPE,'generation':'Daily project-phase demand with type-specific material mix, shared pour shocks, monsoon and labour seasonality, date-specific benchmark costs, stock-led replenishment, delays, wastage and returns.'}
(ROOT/'data/simulation_context.json').write_text(json.dumps(context,indent=2),encoding='utf-8')
print('Events',len(events),'daily rows',len(daily),'POs',len(received_pos),'stockout days',sum(x['stockout'] for x in daily))
