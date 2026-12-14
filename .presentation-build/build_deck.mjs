import fs from 'node:fs/promises';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const ROOT = 'D:/myproject/inventory/Construction Materials Inventory';
const SKILL_DIR = 'C:/Users/VIPIN SINGH/.codex/plugins/cache/openai-primary-runtime/presentations/26.1213.11034/skills/presentations';
const ARTIFACT_PACKAGE = 'C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1213-634-0_26.1213.634.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs';
const { Presentation, PresentationFile } = await import(pathToFileURL(ARTIFACT_PACKAGE).href);
const { finalizePresentation, makeSpeakerNotesParagraphs } = await import(pathToFileURL(path.join(SKILL_DIR, 'container_tools/artifact_tool_utils.mjs')).href);

const W=1280, H=720, FONT='Calibri';
const C={navy:'#1F497D',blue:'#4F81BD',red:'#C0504D',green:'#9BBB59',purple:'#8064A2',teal:'#4BACC6',amber:'#F79646',ink:'#24364B',muted:'#66788A',pale:'#EDF3F8',pale2:'#F7F9FB',rule:'#D5DFE8',white:'#FFFFFF',greenPale:'#EEF5E7',amberPale:'#FFF4E7',redPale:'#F9EEEE'};
const presentation=Presentation.create({slideSize:{width:W,height:H}});

function shape(slide,{name,geometry='rect',x,y,w,h,fill='none',stroke='none',sw=0,runs}){
  const sh=slide.shapes.add({geometry,name,position:{left:x,top:y,width:w,height:h},fill,line:{style:'solid',fill:stroke,width:sw}});
  if(runs!==undefined) sh.text=runs;
  return sh;
}
function text(slide,name,txt,x,y,w,h,size=18,color=C.ink,bold=false,opts={}){
  const sh=shape(slide,{name,geometry:'textbox',x,y,w,h});
  sh.text=txt;
  sh.text.style={typeface:FONT,fontSize:`${size}pt`,color,bold,alignment:opts.align||'left',verticalAlignment:opts.valign||'top',wrap:'square',autoFit:'shrinkText',insets:opts.insets??0,lineSpacing:opts.lineSpacing};
  return sh;
}
function rule(slide,x,y,w,color=C.rule,height=1){shape(slide,{name:'divider',x,y,w,h:height,fill:color});}
function label(slide,txt,x,y,w,color=C.navy){text(slide,`label-${txt}`,txt.toUpperCase(),x,y,w,20,10,color,true);}
function footer(slide,n){
  rule(slide,60,672,1160,C.rule,1);
  text(slide,'footer-left','PROJECT BASED LEARNING  |  CONSTRUCTION MATERIALS INVENTORY',60,682,930,18,9,C.muted,false);
  text(slide,'footer-page',String(n).padStart(2,'0'),1168,681,52,20,10,C.navy,true,{align:'right'});
}
function bodySlide(n,titleText,subtitle,section='PROJECT OVERVIEW'){
  const s=presentation.slides.add(); s.background.fill=C.white;
  shape(s,{name:'top-accent',x:0,y:0,w:W,h:8,fill:C.navy});
  label(s,section,62,28,900,C.blue);
  text(s,'slide-title',titleText,62,49,1158,46,27,C.navy,true);
  text(s,'slide-subtitle',subtitle.replace(/[.]$/,''),62,100,1150,43,15,C.muted,false);
  footer(s,n);
  return s;
}
function box(slide,name,x,y,w,h,title,body,accent=C.blue){
  shape(slide,{name:`${name}-surface`,x,y,w,h,fill:C.pale2,stroke:C.rule,sw:1});
  shape(slide,{name:`${name}-accent`,x,y,w:5,h,fill:accent});
  text(slide,`${name}-title`,title,x+18,y+15,w-34,27,15,C.navy,true);
  text(slide,`${name}-body`,body,x+18,y+49,w-36,h-60,12.5,C.ink,false);
}
function metric(slide,name,value,caption,x,y,w,accent=C.blue){
  shape(slide,{name:`${name}-surface`,x,y,w,h:124,fill:C.pale2,stroke:C.rule,sw:1});
  shape(slide,{name:`${name}-accent`,x,y,w:5,h:124,fill:accent});
  text(slide,`${name}-value`,value,x+18,y+16,w-35,42,25,C.navy,true);
  text(slide,`${name}-caption`,caption,x+18,y+67,w-35,44,12,C.muted,false);
}
function addBullets(slide,items,x,y,w,lineH=52,color=C.ink,size=15){
  items.forEach((item,i)=>{
    shape(slide,{name:`bullet-${i+1}`,geometry:'ellipse',x,y:y+i*lineH+7,w:10,h:10,fill:C.teal});
    text(slide,`bullet-text-${i+1}`,item,x+22,y+i*lineH,w-22,lineH-4,size,color,false);
  });
}
function note(slide,cue,sources=[]){slide.speakerNotes.text=makeSpeakerNotesParagraphs({cues:[cue],sources});}
function chart(slide,type,cfg){
  const {left:x,top:y,width:w,height:h}=cfg.position;
  const cats=cfg.categories||[]; const series=cfg.series?.[0]||{}; const vals=series.values||[];
  text(slide,`graph-title-${y}`,cfg.title||series.name||'Comparison',x+5,y+2,w-10,24,14,C.navy,true);
  const leftPad=w<600?142:176, rightPad=54, topPad=34, bottomPad=18;
  const px=x+leftPad, pw=w-leftPad-rightPad, py=y+topPad, ph=h-topPad-bottomPad;
  const row=ph/Math.max(cats.length,1), max=Math.max(...vals,1)*1.16;
  for(let g=0;g<=4;g++){
    const gx=px+pw*g/4;
    shape(slide,{name:`graph-grid-${y}-${g}`,x:gx,y:py,w:1,h:ph,fill:C.rule});
    text(slide,`graph-tick-${y}-${g}`,String(Math.round(max*g/4)),gx-19,py+ph+2,40,14,8.5,C.muted,false,{align:'center'});
  }
  cats.forEach((cat,i)=>{
    const cy=py+i*row;
    text(slide,`graph-category-${y}-${i}`,cat,x+4,cy+Math.max(0,(row-23)/2),leftPad-12,Math.min(32,row-3),10.5,C.ink,true,{valign:'middle'});
    shape(slide,{name:`graph-track-${y}-${i}`,x:px,y:cy+row*.27,w:pw,h:row*.48,fill:C.pale});
    const bw=Math.max(2,pw*Number(vals[i]||0)/max);
    shape(slide,{name:`graph-bar-${y}-${i}`,x:px,y:cy+row*.27,w:bw,h:row*.48,fill:series.fill||C.blue});
    text(slide,`graph-value-${y}-${i}`,`${Number(vals[i]||0).toFixed(1)}`,Math.min(px+bw+4,x+w-48),cy+Math.max(0,(row-23)/2),46,24,10.5,C.navy,true,{valign:'middle'});
  });
  text(slide,`graph-unit-${y}`,cfg.xAxis?.numberFormatCode?.includes('%')?'Percent':'Value',px,py+ph+15,pw,16,8.5,C.muted,false,{align:'center'});
  return {position:cfg.position,categories:cats,values:vals};
}
function sectionBand(slide,x,y,w,labelText,accent=C.blue){
  shape(slide,{name:`${labelText}-band`,x,y,w,h:30,fill:accent});
  text(slide,`${labelText}-band-title`,labelText,x+12,y+5,w-24,20,12,C.white,true);
}

// 1. Cover
{
  const s=presentation.slides.add(); s.background.fill=C.white;
  shape(s,{name:'cover-blue-panel',x:0,y:0,w:690,h:720,fill:C.navy});
  shape(s,{name:'cover-accent',x:0,y:0,w:690,h:12,fill:C.amber});
  label(s,'PROJECT-BASED LEARNING  |  PHASE III',64,70,560,'#DDEAF5');
  text(s,'cover-title','Construction Materials\nInventory & Forecasting',64,133,560,145,34,C.white,true);
  text(s,'cover-subtitle','A practical system for stock visibility, sales tracking and weekly demand planning',66,301,510,80,18,'#E5EDF5',false);
  rule(s,66,413,110,C.amber,4);
  text(s,'cover-period','Dehradun project context  |  April 2024 – June 2026',66,439,535,34,14,'#DDEAF5',false);
  text(s,'cover-kicker','FINAL PROJECT PRESENTATION',66,620,510,22,11,'#DDEAF5',true);
  // Editable line-art illustration: buildings, construction frame and material stock.
  shape(s,{name:'illustration-field',x:690,y:0,w:590,h:720,fill:'#F5F8FB'});
  shape(s,{name:'ground',x:720,y:565,w:500,h:4,fill:'#AAB8C5'});
  shape(s,{name:'warehouse',x:958,y:330,w:205,h:235,fill:C.white,stroke:C.navy,sw:2});
  shape(s,{name:'warehouse-roof',geometry:'triangle',x:935,y:285,w:250,h:70,fill:C.pale,stroke:C.navy,sw:2});
  shape(s,{name:'warehouse-door',x:1025,y:425,w:72,h:140,fill:C.pale,stroke:C.blue,sw:2});
  [0,1,2].forEach(i=>shape(s,{name:`warehouse-window-${i}`,x:982+i*58,y:365,w:30,h:32,fill:'#E5F1F8',stroke:C.blue,sw:1}));
  // Crane silhouette
  shape(s,{name:'crane-mast',x:804,y:210,w:7,h:354,fill:C.navy});
  shape(s,{name:'crane-arm',x:767,y:210,w:295,h:7,fill:C.navy});
  shape(s,{name:'crane-brace',geometry:'line',x:810,y:217,w:90,h:58,stroke:C.blue,sw:3});
  shape(s,{name:'crane-cable',x:987,y:217,w:3,h:97,fill:C.blue});
  shape(s,{name:'crane-hook',geometry:'line',x:981,y:314,w:15,h:14,stroke:C.blue,sw:3});
  shape(s,{name:'crane-counterweight',x:742,y:218,w:34,h:18,fill:C.amber});
  // Material pallet stacks
  for(let row=0;row<3;row++) for(let col=0;col<4;col++) shape(s,{name:`brick-${row}-${col}`,x:735+col*42,y:526-row*26,w:38,h:22,fill:row%2? '#E3A16C':'#D88754',stroke:C.white,sw:1});
  [0,1,2].forEach(i=>shape(s,{name:`cement-bag-${i}`,geometry:'roundRect',x:775+i*48,y:449,w:39,h:24,fill:i===1?C.teal:C.blue,stroke:C.white,sw:1,borderRadius:8}));
  text(s,'cover-illustration-caption','Plan • Track • Replenish',775,603,410,27,15,C.navy,true,{align:'center'});
  note(s,'Introduce the project as one place to review construction material movement, available stock and expected demand. The illustration is a visual cue for the supply workflow.',['Project repository overview and current ledger.']);
}

// 2. Project at a glance
{
  const s=bodySlide(2,'Project snapshot','A focused inventory and planning system for a mid-size construction materials operation.','PROJECT OVERVIEW');
  metric(s,'entries','1,508','Ledger events across the reporting period',62,166,265,C.blue);
  metric(s,'items','5','Core construction material types',344,166,265,C.teal);
  metric(s,'locations','6','Dehradun operating locations',626,166,265,C.green);
  metric(s,'revenue','₹58.69 lakh','Recorded sales value, Apr 2024–Jun 2026',908,166,310,C.amber);
  sectionBand(s,62,338,1156,'WHAT THE SYSTEM CONNECTS');
  const steps=[['Stock','Receipts, sales and adjustments'],['Visibility','Current balances and low-stock lines'],['Planning','Weekly demand forecasts by item and site'],['Action','Reorder quantities with lead time and pack rules']];
  steps.forEach((a,i)=>{const x=62+i*290;shape(s,{name:`scope-step-${i}`,x,y:390,w:260,h:166,fill:i%2?C.pale2:C.pale,stroke:C.rule,sw:1});text(s,`scope-title-${i}`,a[0],x+18,408,220,28,18,C.navy,true);text(s,`scope-body-${i}`,a[1],x+18,452,220,72,14,C.ink,false);if(i<3){shape(s,{name:`scope-link-${i}`,geometry:'rightArrow',x:x+264,y:455,w:24,h:30,fill:C.amber});}});
  text(s,'scope-source','Source: project ledger summary, 1 April 2024 through 30 June 2026.',62,604,1156,24,10,C.muted,false);
  note(s,'Give the audience a quick scale and explain that the application connects stock records with forecasts and reorder decisions.',['data/construction_materials_ledger.csv','README.md']);
}

// 3. Abstract and problem
{
  const s=bodySlide(3,'Problem and project idea','Scattered stock and movement records make it harder to plan purchases before materials run short.','PROJECT OVERVIEW');
  sectionBand(s,62,166,535,'THE OPERATING CHALLENGE',C.red); sectionBand(s,622,166,596,'THE PROJECT RESPONSE',C.navy);
  addBullets(s,['Stock is tracked across several materials and locations.','Sales reduce stock while receipts increase it.','Manual reorder checks can miss lead time and safety stock.','Demand changes by material, site and season.'],78,224,505,61,C.ink,14);
  addBullets(s,['One ledger supports stock, sales and purchase visibility.','Low-stock lines are surfaced for review.','Weekly forecasts compare several candidate models.','Replenishment explains its quantity and inputs.'],640,224,560,61,C.ink,14);
  shape(s,{name:'problem-summary',x:62,y:513,w:1156,h:85,fill:C.pale,stroke:C.rule,sw:1});
  text(s,'problem-summary-title','Project goal',82,530,185,25,14,C.navy,true);
  text(s,'problem-summary-body','Help a materials team answer three questions quickly: what is on hand, what is moving, and what needs a reorder review?',270,525,920,53,17,C.ink,true);
  note(s,'Describe the problem in operational language, then state the three questions the project helps answer.',['README.md','docs/DATASET_CARD.md']);
}

// 4. Objectives and deliverables
{
  const s=bodySlide(4,'Objectives and final deliverables','The finished build covers the daily inventory workflow and a measured planning layer.','PROJECT OVERVIEW');
  const goals=[
    ['01','Track movement','Record receipts, sales and adjustments against a site and material.'],
    ['02','Show useful stock signals','Display balances, low stock and out-of-stock lines in one view.'],
    ['03','Compare forecast models','Evaluate demand using chronological train and holdout periods.'],
    ['04','Support replenishment','Show order suggestions with lead time, service level and pack-size rules.'],
  ];
  goals.forEach((g,i)=>{const col=i%2,row=Math.floor(i/2),x=62+col*580,y=171+row*190;shape(s,{name:`goal-${i}`,x,y,w:548,h:150,fill:C.pale2,stroke:C.rule,sw:1});shape(s,{name:`goal-number-${i}`,geometry:'ellipse',x:x+22,y:y+25,w:52,h:52,fill:i===0?C.blue:i===1?C.teal:i===2?C.green:C.amber});text(s,`goal-num-${i}`,g[0],x+22,y+39,52,25,13,C.white,true,{align:'center'});text(s,`goal-title-${i}`,g[1],x+90,y+23,420,30,17,C.navy,true);text(s,`goal-desc-${i}`,g[2],x+90,y+62,415,62,13,C.ink,false);});
  note(s,'Walk through the goals from recording transactions to turning information into a purchase review.',['README.md','api/routes_dashboard.py','api/routes_forecasting.py','api/routes_replenishment.py']);
}

// 5. Design decisions
{
  const s=bodySlide(5,'Design choices carried into the final build','The system keeps the important information visible and makes model results easier to interpret.','DESIGN & USER NEEDS');
  const rows=[
    ['Scale','Keep the project at 1,508 ledger entries and about ₹60 lakh in sales.','Mid-size operating scope'],
    ['Pricing','Use a date-indexed unit price so each transaction uses the rate for its own period.','Period-aware valuation'],
    ['Forecasting','Compare candidates on time-ordered validation, then report a separate holdout.','Clearer score meaning'],
    ['Interface','Put key stock, revenue and demand signals near the top of the workspace.','Shorter path to insight'],
  ];
  sectionBand(s,62,163,1156,'PROJECT DECISION  |  IMPLEMENTATION  |  READER BENEFIT');
  rows.forEach((r,i)=>{const y=206+i*92;shape(s,{name:`decision-row-${i}`,x:62,y,w:1156,h:74,fill:i%2?C.white:C.pale2,stroke:C.rule,sw:1});text(s,`decision-${i}`,r[0],82,y+14,170,27,15,C.navy,true);text(s,`decision-impl-${i}`,r[1],265,y+10,600,53,13,C.ink,false);shape(s,{name:`decision-arrow-${i}`,geometry:'rightArrow',x:875,y:y+23,w:30,h:22,fill:C.amber});text(s,`decision-benefit-${i}`,r[2],924,y+17,265,28,14,C.teal,true);});
  note(s,'Explain the concrete design choices from the project brief: mid-size scale, period-based pricing, clear model evaluation and a concise dashboard.',['PLAN.md','DECISIONS.md','frontend/app.js']);
}

// 6. Architecture
{
  const s=bodySlide(6,'Final system architecture','A clear path connects ledger events to stock calculations, forecasts and browser views.','SYSTEM DESIGN');
  const items=[
    {x:62,w:242,title:'Source records',sub:'Dated ledger\nSales • receipts • adjustments',color:C.blue},
    {x:344,w:242,title:'Application API',sub:'FastAPI routes\nValidation • reporting',color:C.teal},
    {x:626,w:242,title:'Storage & rules',sub:'SQLite records\nStock • reorder logic',color:C.green},
    {x:908,w:310,title:'User workspaces',sub:'Dashboard • inventory\nForecasts • purchasing',color:C.amber},
  ];
  items.forEach((it,i)=>{shape(s,{name:`architecture-box-${i}`,x:it.x,y:244,w:it.w,h:190,fill:C.pale2,stroke:it.color,sw:2});shape(s,{name:`architecture-band-${i}`,x:it.x,y:244,w:it.w,h:43,fill:it.color});text(s,`architecture-title-${i}`,it.title,it.x+16,254,it.w-32,24,15,C.white,true);text(s,`architecture-sub-${i}`,it.sub,it.x+18,316,it.w-36,76,16,C.ink,false,{align:'center'});if(i<3)shape(s,{name:`architecture-arrow-${i}`,geometry:'rightArrow',x:it.x+it.w+8,y:321,w:30,h:28,fill:C.navy});});
  shape(s,{name:'training-strip',x:62,y:482,w:1156,h:91,fill:C.pale,stroke:C.rule,sw:1});
  text(s,'training-strip-title','Offline model training',82,500,225,28,16,C.navy,true);
  text(s,'training-strip-body','Historical demand is validated in time order, then used to save the selected forecast and its score for each series.',323,499,865,40,15,C.ink,false);
  text(s,'architecture-source','Key modules: inventory_app/training.py · inventory_app/forecasting.py · api/routes_forecasting.py',62,606,1150,20,10,C.muted,false);
  note(s,'Trace the flow from source rows to the browser. Explain that model training runs separately and saves predictions for the application.',['README.md','inventory_app/training.py','inventory_app/forecasting.py']);
}

// 7. Technology stack
{
  const s=bodySlide(7,'Final technology stack','Each tool has a defined role in the inventory and forecasting workflow.','SYSTEM DESIGN');
  const stack=[
    ['Language','Python','Data checks, inventory logic and model training',C.blue],
    ['API','FastAPI','Dashboard, sales, stock and forecast endpoints',C.teal],
    ['Storage','SQLite + SQLAlchemy','Operational records and saved model assessments',C.green],
    ['Analytics','pandas + scikit-learn + XGBoost','Time series features and candidate models',C.purple],
    ['Interface','HTML + CSS + JavaScript','Seven workspace pages with charts and tables',C.amber],
    ['Charts','Plotly','Readable demand, sales and forecast visualizations',C.red],
  ];
  stack.forEach((r,i)=>{const col=i%3,row=Math.floor(i/3),x=62+col*392,y=169+row*214;box(s,`stack-${i}`,x,y,360,178,r[0],`${r[1]}\n${r[2]}`,r[3]);});
  note(s,'Mention only the main technologies and explain one role for each.',['requirements.txt','frontend/index.html','api/main.py','inventory_app/training.py']);
}

// 8. PBL concepts
{
  const s=bodySlide(8,'Project concepts put into practice','The project connects data handling, APIs, inventory rules and machine learning.','SYSTEM DESIGN');
  const concepts=[
    ['Data structures','Group events by site, material, date and document.'],
    ['Database design','Store materials, sites, sales, receipts and orders as related records.'],
    ['Feature engineering','Build lag and rolling-demand features from earlier weeks only.'],
    ['Model evaluation','Use chronological validation and a final holdout to compare candidates.'],
    ['Inventory control','Combine stock, demand, supplier lead time and order multiples.'],
    ['API and UI','Expose calculations through routes and make the results readable in a browser.'],
  ];
  concepts.forEach((r,i)=>{const col=i%2,row=Math.floor(i/2),x=62+col*580,y=165+row*143;shape(s,{name:`concept-${i}`,x,y,w:548,h:112,fill:i%2?C.pale2:C.pale,stroke:C.rule,sw:1});text(s,`concept-title-${i}`,r[0],x+18,y+16,200,26,15,C.navy,true);text(s,`concept-body-${i}`,r[1],x+220,y+16,300,74,13,C.ink,false);});
  note(s,'This slide ties classroom ideas to specific modules. Use the short explanation in each row rather than naming algorithms without context.',['inventory_app/forecasting.py','inventory_app/inventory.py','api/routes_forecasting.py']);
}

// 9. Module-wise implementation
{
  const s=bodySlide(9,'Module-wise final implementation','The workspaces cover the main material-control tasks from receiving to review.','SYSTEM DESIGN');
  const rows=[
    ['Dashboard','Sales, revenue, stock risk and demand charts'],
    ['Inventory','On-hand quantities and low-stock review'],
    ['Sales','Customer invoice lines and gross margin'],
    ['Forecasting','Candidate comparison, holdout scores and future periods'],
    ['Replenishment','Lead-time demand, safety stock and order suggestion'],
    ['Purchasing & reports','Supplier orders, receipts and downloadable summaries'],
  ];
  sectionBand(s,62,165,1156,'WORKSPACE  |  WHAT THE USER CAN DO');
  rows.forEach((r,i)=>{const y=208+i*61;shape(s,{name:`module-row-${i}`,x:62,y,w:1156,h:50,fill:i%2?C.white:C.pale2,stroke:C.rule,sw:1});text(s,`module-name-${i}`,r[0],80,y+11,280,27,14,C.navy,true);text(s,`module-work-${i}`,r[1],390,y+11,790,27,13,C.ink,false);});
  note(s,'Give a quick overview of the pages. Emphasize that each page maps to a familiar task in the stock workflow.',['frontend/app.js','api/main.py']);
}

// 10. Working system demonstration
{
  const s=bodySlide(10,'Working system and user flow','A short demonstration can follow one material from stock review to a replenishment decision.','SYSTEM DEMONSTRATION');
  const demos=[
    ['1','Open overview','Check current stock, sales and alerts.'],
    ['2','Choose a location','Focus the page on one site and material.'],
    ['3','Review forecast','Compare the selected model with holdout results.'],
    ['4','Open replenishment','See lead-time demand and safety stock.'],
    ['5','Inspect the suggestion','Review pack size, incoming orders and cost.'],
    ['6','Record the action','Create a purchase order or update the stock record.'],
  ];
  demos.forEach((r,i)=>{const col=i%3,row=Math.floor(i/3),x=62+col*392,y=180+row*200;shape(s,{name:`demo-step-${i}`,x,y,w:360,h:160,fill:C.pale2,stroke:C.rule,sw:1});shape(s,{name:`demo-step-circle-${i}`,geometry:'ellipse',x:x+18,y:y+20,w:42,h:42,fill:[C.blue,C.teal,C.green,C.purple,C.amber,C.red][i]});text(s,`demo-index-${i}`,r[0],x+18,y+28,42,23,13,C.white,true,{align:'center'});text(s,`demo-title-${i}`,r[1],x+76,y+22,250,27,16,C.navy,true);text(s,`demo-copy-${i}`,r[2],x+22,y+84,314,54,13,C.ink,false);});
  note(s,'Use this sequence as the live walkthrough. The order follows the user journey and avoids starting with model terminology.',['DEMO_SCRIPT.md','frontend/app.js']);
}

// 11. Data and backend
{
  const s=bodySlide(11,'Ledger and backend implementation','Dated events drive the stock roll-forward and keep sales revenue separate from receipts.','IMPLEMENTATION');
  const counts=[['809','sales lines'],['627','receipt lines'],['42','adjustment summaries'],['30','opening balances']];
  counts.forEach((r,i)=>metric(s,`ledger-count-${i}`,r[0],r[1],62+i*292,160,268,[C.blue,C.teal,C.amber,C.green][i]));
  sectionBand(s,62,324,1156,'FIVE MATERIALS IN THE LEDGER');
  const materials=['OPC Cement','River Sand','Aggregate 20 mm','TMT Fe500D 12 mm','Clay Bricks'];
  materials.forEach((m,i)=>{const x=62+i*232;shape(s,{name:`material-tag-${i}`,x,y:380,w:210,h:70,fill:i%2?C.pale2:C.pale,stroke:C.rule,sw:1});text(s,`material-text-${i}`,m,x+12,397,186,40,13,C.navy,true,{align:'center',valign:'middle'});});
  text(s,'ledger-note','Prices are indexed to the transaction period. Revenue and stock are calculated from the dated event rows.',62,496,1120,38,15,C.ink,true);
  text(s,'ledger-source','Period: 1 Apr 2024–30 Jun 2026  |  Locations: Clement Town, GMS Road, ISBT–Transport Nagar, Jakhan, Paltan Bazaar and Sahastradhara Road',62,564,1148,46,10,C.muted,false);
  note(s,'Explain that each row has a date, site, material, quantity and price. Receipts add stock and sales reduce it.',['data/construction_materials_ledger.csv','docs/DATASET_CARD.md']);
}

// 12. Validation
{
  const s=bodySlide(12,'Testing and validation','Checks cover the inventory workflow, forecast APIs and saved evaluation results.','EVALUATION');
  const checks=[
    ['Automated checks','20 tests passed in the project suite.','20 / 20',C.green],
    ['Current ledger training','Thirty site/material series trained and saved.','30 series',C.blue],
    ['Forecast report','Horizon and holdout metrics saved for each site/material series.','42.3% 30-day WAPE',C.teal],
    ['Inventory integrity','Baseline stock roll-forward remains non-negative.','0 negative',C.amber],
  ];
  checks.forEach((r,i)=>{const y=164+i*103;shape(s,{name:`check-row-${i}`,x:62,y,w:1156,h:82,fill:i%2?C.white:C.pale2,stroke:C.rule,sw:1});shape(s,{name:`check-accent-${i}`,x:62,y,w:6,h:82,fill:r[3]});text(s,`check-name-${i}`,r[0],84,y+13,275,27,15,C.navy,true);text(s,`check-detail-${i}`,r[1],355,y+14,560,42,13,C.ink,false);text(s,`check-value-${i}`,r[2],945,y+21,240,30,17,r[3],true,{align:'right'});});
  text(s,'validation-period','Evaluation covers weekly demand through 30 June 2026 and reports both a 30-day horizon and a 16-week holdout.',62,600,1152,32,11,C.muted,false);
  note(s,'Keep the validation explanation specific: tests cover project behavior, and model scores come from dated holdout periods.',['HANDOFF.md','artifacts/evaluation.json','tests/']);
}

// 13. Results: sales and material mix
{
  const s=bodySlide(13,'Recorded sales show a balanced mid-size operation','Five materials contribute to ₹58.69 lakh across 809 sales lines.','RESULTS');
  const materialNames=['OPC Cement','River Sand','Aggregate 20 mm','TMT Fe500D 12 mm','Clay Bricks'];
  const materialLakh=[18.83,13.58,12.82,11.11,2.34];
  chart(s,'bar',{position:{left:60,top:162,width:555,height:375},categories:materialNames,series:[{name:'Revenue (₹ lakh)',values:materialLakh,fill:C.blue}],barOptions:{direction:'bar',grouping:'clustered',gapWidth:65},hasLegend:false,xAxis:{visible:true,numberFormatCode:'0',majorGridlines:{style:'solid',fill:C.rule,width:1},textStyle:{typeface:FONT,fontSize:'11pt',fill:C.muted}},yAxis:{visible:true,textStyle:{typeface:FONT,fontSize:'11pt',fill:C.ink}},dataLabels:{showValue:true,position:'outEnd',textStyle:{typeface:FONT,fontSize:'11pt',bold:true,fill:C.navy}},title:'Sales value by material (₹ lakh)',titleTextStyle:{typeface:FONT,fontSize:'15pt',bold:true,fill:C.navy}});
  metric(s,'sales-value','₹58.69 lakh','Recorded revenue in the full period',664,190,500,C.teal);
  metric(s,'sales-count','809','Sales lines across six locations',664,341,500,C.amber);
  shape(s,{name:'sales-footnote',x:664,y:502,w:500,h:57,fill:C.pale,stroke:C.rule,sw:1});
  text(s,'sales-footnote-text','Period: 1 Apr 2024–30 Jun 2026. Values reflect the posted project ledger.',682,516,464,34,11,C.muted,false);
  note(s,'Point out the relative material contribution. OPC Cement is the largest category in the recorded ledger, while each material remains visible as its own line.',['data/construction_materials_ledger.csv']);
}

// 14. Forecast evaluation
{
  const evalDoc=JSON.parse(await fs.readFile(path.join(ROOT,'artifacts/evaluation.json'),'utf8'));
  const horizonRows=evalDoc.selected_horizon_per_material||[];
  const names=['Aggregate 20 mm','Clay Bricks','OPC Cement','River Sand','TMT Fe500D 12 mm'];
  const byName=new Map(horizonRows.map(r=>[r.material,r.wape_pct]));
  const vals=names.map(n=>Number(byName.get(n)||0));
  const s=bodySlide(14,'Forecast quality is measured separately by material','A 30-day score is useful for short planning, while longer recursive forecasts need more care.','RESULTS');
  metric(s,'horizon-wape',`${Number(evalDoc.selected_horizon_macro_wape).toFixed(1)}%`,'Macro WAPE on the first five holdout weeks',62,157,340,C.blue);
  metric(s,'long-wape',`${Number(evalDoc.selected_macro_wape).toFixed(1)}%`,'Macro WAPE across the full 16-week holdout',422,157,340,C.amber);
  metric(s,'coverage',`${Number(evalDoc.selected_interval_coverage_pct).toFixed(1)}%`,'Observed coverage for nominal 90% ranges',782,157,436,C.teal);
  chart(s,'bar',{position:{left:60,top:321,width:720,height:286},categories:names,series:[{name:'30-day WAPE (%)',values:vals,fill:C.teal}],barOptions:{direction:'bar',grouping:'clustered',gapWidth:80},hasLegend:false,xAxis:{visible:true,min:0,max:100,numberFormatCode:'0"%"',majorGridlines:{style:'solid',fill:C.rule,width:1},textStyle:{typeface:FONT,fontSize:'10pt',fill:C.muted}},yAxis:{visible:true,textStyle:{typeface:FONT,fontSize:'10pt',fill:C.ink}},dataLabels:{showValue:true,position:'outEnd',numberFormatCode:'0.0"%"',textStyle:{typeface:FONT,fontSize:'10pt',bold:true,fill:C.navy}},title:'30-day holdout WAPE by material',titleTextStyle:{typeface:FONT,fontSize:'14pt',bold:true,fill:C.navy}});
  box(s,'forecast-rule',817,330,401,166,'How models are selected','Thirty site/material series are assessed separately. The workflow compares simple baselines with ML candidates and keeps ML only when validation clears the project’s improvement rule.',C.green);
  text(s,'forecast-caveat','These are retrospective errors. Stockouts can hide unmet demand, and the 90% prediction range is not a guarantee.',817,524,401,65,11,C.muted,false);
  note(s,'Explain WAPE as a scale-free error summary: lower is better. Clarify that the 30-day and full-holdout scores answer different planning horizons.',['artifacts/evaluation.json','inventory_app/training.py']);
}

// 15. Inventory and replenishment
{
  const s=bodySlide(15,'Inventory signals turn into clear next steps','The dashboard highlights lines that need review and ties order suggestions to stock policy.','RESULTS');
  metric(s,'low-stock','10','Site/material lines at or below reorder points',62,166,340,C.red);
  metric(s,'out-of-stock','0','Lines with initialized balance at or below zero',422,166,340,C.green);
  metric(s,'active-pairs','30','Active site/material combinations',782,166,436,C.blue);
  sectionBand(s,62,328,1156,'REPLENISHMENT CALCULATION');
  const flow=[['On hand','Current site balance'],['Demand','Forecast across lead time'],['Reserve','Safety stock for service target'],['Order','Pack multiple and capacity check']];
  flow.forEach((r,i)=>{const x=62+i*292;shape(s,{name:`replenish-box-${i}`,x,y:385,w:260,h:126,fill:C.pale2,stroke:[C.blue,C.teal,C.green,C.amber][i],sw:2});text(s,`replenish-title-${i}`,r[0],x+15,402,230,28,16,C.navy,true,{align:'center'});text(s,`replenish-body-${i}`,r[1],x+20,445,220,45,12,C.ink,false,{align:'center'});if(i<3)shape(s,{name:`replenish-arrow-${i}`,geometry:'rightArrow',x:x+265,y:433,w:24,h:25,fill:C.navy});});
  text(s,'stock-asof','Dashboard snapshot: 2 July 2026. Review order suggestions against actual counts and supplier commitments.',62,558,1154,31,11,C.muted,false);
  note(s,'Walk through the reorder calculation as a sequence. Explain that a low-stock flag prompts review, while the planner supplies the quantity and its calculation.',['api/routes_replenishment.py','inventory_app/inventory.py','HANDOFF.md']);
}

// 16. Challenges and lessons
{
  const s=bodySlide(16,'Challenges, limits and practical lessons','The implementation makes uncertainty visible so teams can use the numbers with care.','LEARNING');
  const learn=[
    ['Demand changes by site','Forecast each site/material pair rather than forcing one company-wide curve.'],
    ['Some series are noisy','Compare with simple baselines and retain them when they perform better.'],
    ['Stockouts hide requests','A forecast of fulfilled use can understate demand when stock is unavailable.'],
    ['Price history matters','Use a transaction-period price basis and improve it with supplier quotes over time.'],
  ];
  learn.forEach((r,i)=>{const y=164+i*105;shape(s,{name:`lesson-row-${i}`,x:62,y,w:1156,h:84,fill:i%2?C.white:C.pale2,stroke:C.rule,sw:1});text(s,`lesson-title-${i}`,r[0],82,y+15,300,26,15,C.navy,true);text(s,`lesson-detail-${i}`,r[1],397,y+15,790,48,13,C.ink,false);});
  note(s,'Present limits as engineering lessons. This gives a realistic explanation of what to improve when operational history becomes available.',['docs/DATASET_CARD.md','docs/PRICE_REFERENCES.md','artifacts/evaluation.json']);
}

// 17. Outcomes and future scope
{
  const s=bodySlide(17,'Project outcomes and next steps','The current build supports stock review and short-horizon planning, with a clear path to stronger operations.','CONCLUSION');
  sectionBand(s,62,164,544,'DELIVERED'); sectionBand(s,624,164,594,'NEXT ITERATION',C.teal);
  addBullets(s,['Unified stock movement and sales reporting.','Low-stock and out-of-stock visibility.','Forecast comparison and retrospective scores.','Replenishment math with explanation.'],78,215,500,70,C.ink,14);
  addBullets(s,['Add supplier quotes and confirmed project schedules.','Capture physical counts and stockout requests.','Retrain on new approved operating history.','Extend reporting to project type and phase.'],642,215,548,70,C.ink,14);
  shape(s,{name:'conclusion-summary',x:62,y:535,w:1156,h:72,fill:C.pale,stroke:C.rule,sw:1});
  text(s,'conclusion-summary-text','Outcome: one workflow brings stock, movement, forecasts and replenishment into the same review.',82,555,1110,34,17,C.navy,true,{align:'center'});
  note(s,'Close by summarizing what is already usable, then name the data integrations that would strengthen the next release.',['README.md','HANDOFF.md','TODO.md']);
}

// 18. References and resources
{
  const s=bodySlide(18,'Project references and resources','The figures and implementation details in this presentation come from the project files.','RESOURCES');
  const refs=[
    ['Project overview','README.md','Application scope, architecture and forecast workflow.'],
    ['Dataset scope','docs/DATASET_CARD.md','Coverage, event counts and known data constraints.'],
    ['Period pricing','docs/PRICE_REFERENCES.md','Dated price assumptions and their limitations.'],
    ['Ledger','data/construction_materials_ledger.csv','Transaction rows used for sales, stock and receipts.'],
    ['Forecast evaluation','artifacts/evaluation.json','Holdout metrics and horizon-level model scores.'],
    ['Training workflow','inventory_app/training.py','Candidate evaluation, score summary and saved artifacts.'],
  ];
  refs.forEach((r,i)=>{const y=156+i*72;shape(s,{name:`reference-row-${i}`,x:62,y,w:1156,h:58,fill:i%2?C.white:C.pale2,stroke:C.rule,sw:1});text(s,`reference-kind-${i}`,r[0],80,y+14,205,25,13,C.navy,true);text(s,`reference-file-${i}`,r[1],300,y+14,380,25,12,C.teal,true);text(s,`reference-purpose-${i}`,r[2],700,y+13,485,32,11,C.ink,false);});
  note(s,'These are project sources rather than external references. The ledger and evaluation file are the basis for the figures shown in the results slides.',refs.map(r=>r[1]));
}

const outputDir=path.join(ROOT,'.presentation-build');
const draftDir=path.join(outputDir,'draft');
await fs.mkdir(draftDir,{recursive:true});
await fs.mkdir(path.join(ROOT,'deliverables'),{recursive:true});
const draftPath=path.join(draftDir,'construction_materials_pbl_candidate.pptx');
const finalPath=path.join(ROOT,'deliverables','Construction_Materials_Inventory_PBL_Final.pptx');
const candidate=await PresentationFile.exportPptx(presentation);
await candidate.save(draftPath);

// Render every slide for visual review and retain previews only in the private build folder.
const previews=await presentation.render();
for(let i=0;i<previews.length;i++) await fs.writeFile(path.join(outputDir,'renders',`slide-${String(i+1).padStart(2,'0')}.png`),new Uint8Array(await previews[i].arrayBuffer()));
const montage=await presentation.export({format:'webp',montage:true,scale:0.28});
await fs.writeFile(path.join(outputDir,'renders','montage.webp'),new Uint8Array(await montage.arrayBuffer()));

const crypto=await import('node:crypto');
const referencePath='C:/Users/VIPIN SINGH/Downloads/pbl_ppt.pptx';
const referenceSha256=crypto.createHash('sha256').update(await fs.readFile(referencePath)).digest('hex');
const result=await finalizePresentation({
  requestedContentSlideCount:17,
  workspaceDir:ROOT,
  candidatePath:draftPath,
  finalPath,
  pythonExecutable:'C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1213-634-0_26.1213.634.0_x64__3k8sg7r9htsxt/dependencies/python/python.exe',
  integrityValidatorPath:path.join(SKILL_DIR,'container_tools/inspect_presentation_package_integrity.py'),
  layoutValidatorPath:path.join(SKILL_DIR,'container_tools/inspect_presentation_layout_geometry.py'),
  layoutArgs:['--expected-aspect','16:9','--expected-slide-count','18','--cover-role','auto','--require-uniform-font-family','--validate-heading-punctuation'],
  fontPolicy:{basis:'reference',families:[FONT],referencePath,referenceSha256},
  verifyArtifactToolImport:true,
  receiptPath:path.join(outputDir,'construction_materials_pbl_final_validation.json'),
});
console.log(JSON.stringify({finalPath,slideCount:presentation.slides.items.length,referenceSha256,validation:result},null,2));
