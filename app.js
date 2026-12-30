'use strict';
const periods = {total:'250 sessions', first:'First 125', second:'Last 125'};
const metrics = {MAE:'MAE',RMSE:'RMSE',bias:'Bias'};
const names = {drift:'With drift',timesfm_2_5:'TimesFM 2.5',chronos_2:'Chronos 2',Moirai:'Moirai 2.0',Kronos:'Kronos-small',RF_C:'RF · close',RF_OHLC:'RF · OHLC',XGB_C:'XGB · close',XGB_OHLC:'XGB · OHLC',timesfm_3:'TimesFM 3',chronos_3_base:'Chronos 3 Base'};
const fmt = x => x.toLocaleString('en-GB',{minimumFractionDigits:2,maximumFractionDigits:2});
function panel(id,controls,render){
 const root=document.getElementById(id);
 root.innerHTML='<div class="tools">'+Object.entries(controls).map(([label,opts])=>'<label>'+label+'<select>'+Object.entries(opts).map(([v,t])=>'<option value="'+v+'">'+t+'</option>').join('')+'</select></label>').join('')+'<a class="download" download>Download CSV ↓</a></div><div aria-live="polite"></div>';
 function update(){
  const [file,caption,heads,rows,rank]=render(...Array.from(root.querySelectorAll('select'),s=>s.value));
  root.querySelector('a').href=file+'.csv';
  const max=Math.max(...rows.flatMap(r=>r.slice(1).map(Math.abs)));
  const mins=heads.slice(1).map((_,i)=>Math.min(...rows.map(r=>r[i+1])));
  root.lastChild.innerHTML='<table><caption>'+caption+'</caption><thead><tr>'+heads.map(h=>'<th scope="col">'+h+'</th>').join('')+'</tr></thead><tbody>'+rows.map(([name,...nums])=>'<tr><th scope="row">'+name+'</th>'+nums.map((n,i)=>'<td class="'+(rank&&mins[i]===n?'best':'')+'" style="--size:'+100*Math.abs(n)/max+'%">'+fmt(n)+'</td>').join('')+'</tr>').join('')+'</tbody></table>';
 }
 root.onchange=update;update();
}
panel('joint',{Period:{...periods,selection:'Selection · 60'},Metric:metrics},(p,m)=>['joint_selection',metrics[m]+' in points · '+(m==='bias'?'Closer to zero is better':'Lower is better'),['Strategy',metrics[m]],D.joint_selection.filter(r=>r.period===p).map(r=>[r.method,r[m]]).sort((a,b)=>a[1]-b[1]),m!=='bias']);
panel('rob',{Block:{b5:'5 days',b1:'1 day',b3:'3 days',b10:'10 days',b20:'20 days'},Period:periods},(b,p)=>['intervals','MAE savings in points · Positive values favour joint selection. 95% interval bounds.',['Reference','Saving','Lower','Upper'],D.intervals.filter(r=>r.period===p&&r.method==='Joint'&&r.block===Number(b.slice(1))).map(r=>[r.reference,r.saving,r.lower,r.upper]),false]);
panel('parts',{Period:periods,Metric:metrics},(p,m)=>['constituents',metrics[m]+' in points · RF stands for Random Forest and XGB for XGBoost',['Model','Direct','Uniform'],['TF25','Chronos2','Moirai','Kronos','RF','XGB'].map(k=>[k==='TF25'?'TimesFM 2.5':k,...['Direct','Uniform'].map(t=>D.constituents.find(r=>r.period===p&&r.method===t+' '+k)[m])]),m!=='bias']);
function windows(file,p,m){
 const data=D[file],get=k=>data.find(r=>r.method===k)[p+m];
 const rows=Object.entries(names).filter(([k])=>data.some(r=>r.method===k+'_60')).map(([k,label])=>[label,...[60,125,250].map(w=>get(k+'_'+w))]);
 return [file,metrics[m]+' in points by window · Last close repeated for comparison',['Method','60','125','250'],[['Last close',...Array(3).fill(get('simple'))],...rows],m!=='bias'];
}
panel('win',{Period:{total_:'255 sessions',selection_:'First 155',test_:'Last 100'},Metric:metrics},(p,m)=>windows('windows',p,m));
panel('modern',{Sample:{common:'Both · 15',google:'Google · 85',later_models:'Retrospective · 255'},Metric:metrics},(f,m)=>windows(f,f==='later_models'?'total_':'',m));

function external(model,period,mode,file="covariates") {
 const rows=D[file].filter(x=>x.model===model && x.period===period);
 const labels={ESTR:'€STR','EUR/USD + ESTR':'EUR/USD + €STR',Base:'Base',Intercept:'Mean only'};
 const intervals=mode==='interval';
 return [file,intervals?'MAE saved vs the unmodified model · 95% paired interval, five-day blocks. Positive favours the new inputs.':'Index points · Lower MAE and RMSE are better. Bias is signed. Bar length shows magnitude.',
 intervals?['Inputs','Saved','Lower','Upper']:['Inputs','MAE','RMSE','Bias'],
 rows.map(r=>[labels[r.inputs]||r.inputs,...(intervals?[r.saving_base,r.low_5,r.high_5]:[r.mae,r.rmse,r.bias])]),false];
}
const views={error:'Errors',interval:'Savings and 95% interval'};
panel('external',{Model:{'Chronos 2':'Chronos 2','Moirai 2.0':'Moirai 2.0','TimesFM 2.5 XReg':'TimesFM 2.5 XReg','TimesFM 2.5 Ridge':'TimesFM 2.5 Ridge'},Period:{full:'All 255',first155:'First 155',last100:'Last 100'},View:views},external);
panel('externalLater',{Sample:{c15:'Chronos 3 · 15',t15:'TimesFM 3 · 15',t85:'TimesFM 3 · 85',c255:'Chronos 3 · 255',t255:'TimesFM 3 · 255'},View:views},(s,v)=>external(s[0]==='c'?'Chronos 3 Base':'TimesFM 3',s.endsWith('15')?'common15':s.endsWith('85')?'google85':'full',v));

panel('breadthResults',{Model:{'Chronos 2':'Chronos 2','Moirai 2.0':'Moirai 2.0'},Period:{full:'All 255',first155:'First 155',last100:'Last 100'},View:views},(model,period,mode)=>external(model,period,mode,'breadth'));
