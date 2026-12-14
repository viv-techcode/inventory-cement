"""Temporary fixed-seed scenario builder; removed after verification."""
import csv
import json
import math
from collections import defaultdict, deque
from datetime import date, timedelta
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
rng = np.random.default_rng(20261213)
START, END = date(2024, 4, 1), date(2026, 7, 2)
SITES = ['Clement Town, Dehradun', 'GMS Road, Dehradun', 'ISBT-Transport Nagar, Dehradun', 'Jakhan, Dehradun', 'Paltan Bazaar, Dehradun', 'Sahastradhara Road, Dehradun']
# name, unit, cost, daily scale, pack, supplier lead
MATERIALS = [('Clay Bricks', 'piece', 7.3, 440, 500, 5), ('OPC Cement', '50 kg bag', 370, 34, 20, 6), ('TMT Fe500D 12 mm', 'kg', 58, 190, 100, 9), ('River Sand', 'm3', 2800, 3.6, 5, 4), ('Aggregate 20 mm', 'm3', 1750, 4.8, 5, 4)]
SUPPLIERS = ['Shivalik Building Products', 'Uttarakhand Cement & Trade Co', 'North Plains Steel Distributors', 'Ganga Valley Minerals', 'Doon Valley Aggregates']
CUSTOMERS = ['Doon Valley Contractors', 'Garhwal Civil Works', 'Hillview Developers', 'Doon Habitat Projects', 'Valley Stoneworks', 'Rajpur Road Builders']
events, daily, orders = [], [], {}
stock, avg_cost, recent, pending = {}, {}, {}, defaultdict(list)
project_age = rng.integers(0, 180, (6, 3)).astype(float)
project_duration = rng.integers(140, 245, (6, 3))
site_scale = [1.0, 1.18, 1.5, .83, .58, 1.12]
shock = np.ones(6)
price_shock = np.zeros(5)
sequence = 0

def emit(day, site, mat, kind, qty, price, cost, ref, party):
    events.append(dict(date=day.isoformat(), site=site, material=mat[0], unit=mat[1], quantity=round(qty,2), unit_price=round(price,2), unit_cost=round(cost,4), document_reference=ref, counterparty=party, event_type=kind))

for s, site in enumerate(SITES):
    for m, mat in enumerate(MATERIALS):
        key=(s,m)
        qty=math.ceil(mat[3]*site_scale[s]*12/mat[4])*mat[4]
        stock[key]=float(qty); avg_cost[key]=mat[2]; recent[key]=deque([mat[3]*site_scale[s]]*21,maxlen=21)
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
        shock=.72*shock+.28*rng.lognormal(-.035,.30,6)
    for s,site in enumerate(SITES):
        if day.weekday()!=6 and rng.random()>.12:
            project_age[s] += max(.2, 1-rain/90)*labour
        for p in range(3):
            if project_age[s,p]>project_duration[s,p]:
                project_age[s,p]=-rng.integers(5,28)
                project_duration[s,p]=rng.integers(140,245)
        phases=np.clip(project_age[s]/project_duration[s],0,1)
        active=project_age[s]>=0
        frame=sum(active & (phases>.10) & (phases<.62))
        masonry=sum(active & (phases>.46) & (phases<.88))
        foundation=sum(active & (phases<=.16))
        phase='Frame' if frame>=masonry else 'Masonry'
        pour=1+rng.binomial(1,.15 if frame else .04)*rng.uniform(1.1,2.8)
        common=site_scale[s]*seasonal*labour*shock[s]*max(.12,1-rain/95)*(.18 if day.weekday()==6 else 1)*rng.lognormal(-.025,.23)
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
            phase_factor=(.28+.43*masonry+.08*frame) if m==0 else (.30+.33*frame+.17*foundation+.09*masonry)
            work=pour if m in (1,3,4) else (1+rng.binomial(1,.11)*2 if m==2 else 1)
            demand=scale*common*phase_factor*work*rng.lognormal(-.025,.24)
            if rng.random()<(.13 if m in (0,2) else .04): demand=0
            demand=round(demand,2) if unit=='m3' else float(round(demand))
            cost=base*(1+.045*t/365)*math.exp(price_shock[m])*(1+(.08 if m in (3,4) and month in (7,8) else 0))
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
                emit(day,site,mat,'sale',served,price,avg_cost[key],f'INV-{t:04d}-{s+1}-{m+1}',CUSTOMERS[(s+t//40)%6])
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
            daily.append(dict(date=day.isoformat(),site=site,material=name,unit=unit,requested_qty=demand,fulfilled_qty=served,unfilled_qty=round(demand-served,2),wastage_qty=waste,returned_qty=returned,closing_stock=round(stock[key],2),rain_mm=round(rain,1),labour_factor=labour,project_phase=phase,stockout=int(stockout),emergency_purchase=int(emergency)))

# Stable same-day ordering preserves all receipt-before-sale and sale-before-waste balances.
events.sort(key=lambda x:x['date'])
fields=['event_id','date','site','material','unit','quantity','unit_price','unit_cost','document_reference','counterparty','event_type']
with (ROOT/'data/construction_materials_ledger.csv').open('w',encoding='utf-8',newline='') as f:
    w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n'); w.writeheader()
    for i,row in enumerate(events,1): w.writerow({'event_id':f'L{i:06d}',**row})
with (ROOT/'data/daily_demand.csv').open('w',encoding='utf-8',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(daily[0]),lineterminator='\n'); w.writeheader(); w.writerows(daily)
received_pos={r['document_reference'].split('/')[0] for r in events if r['event_type']=='purchase_receipt'}
context={'synthetic':True,'seed':20261213,'date_start':str(START),'date_end':str(END),'description':'Simulated Dehradun depot-to-project demand; no observed business or weather records. Unfilled demand is censored in the sales forecasting target.','orders':{k:v for k,v in orders.items() if k in received_pos},'materials':[x[0] for x in MATERIALS],'generation':'Daily overlapping project phases, shared pour shocks, monsoon and labour seasonality, stochastic prices, stock-led replenishment, delays, wastage and returns.'}
(ROOT/'data/simulation_context.json').write_text(json.dumps(context,indent=2),encoding='utf-8')
print('Events',len(events),'daily rows',len(daily),'POs',len(received_pos),'stockout days',sum(x['stockout'] for x in daily))
