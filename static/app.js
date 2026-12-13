const byId = id => document.getElementById(id);
function formatUptime(seconds){
  const d=Math.floor(seconds/86400), h=Math.floor(seconds%86400/3600), m=Math.floor(seconds%3600/60), s=seconds%60;
  return `${d}d ${h}h ${m}m ${s}s`;
}
function setMetric(name,value){
  byId(name+'Value').textContent=value.toFixed(1)+'%';
  const bar=byId(name+'Bar'); bar.style.width=value+'%';
  bar.style.background=value>=90?'#ff6d78':value>=75?'#ffb45c':'#55e0ca';
}
async function refresh(){
  try{
    const [mr,er,hr]=await Promise.all([fetch('/api/metrics'),fetch('/api/events'),fetch('/api/health')]);
    if(!mr.ok||!er.ok||!hr.ok) throw new Error('Monitoring endpoint unavailable');
    const m=await mr.json(), events=await er.json(), health=await hr.json();
    setMetric('cpu',m.cpu);setMetric('memory',m.memory);setMetric('disk',m.disk);
    byId('uptimeValue').textContent=formatUptime(m.uptime);
    byId('overallStatus').textContent=m.status;
    byId('overallStatus').className=m.status==='Healthy'?'healthy':'warning';
    byId('lastUpdated').textContent=m.timestamp;
    byId('healthState').textContent=health.status.toUpperCase();
    byId('healthState').className='ok';
    byId('clock').textContent=new Date().toLocaleTimeString();
    byId('events').innerHTML=events.length?events.slice(0,12).map(e=>`<div class="event"><time>${escapeHtml(e.time)}</time><div><span class="level ${escapeHtml(e.level)}">${escapeHtml(e.level)}</span><p>${escapeHtml(e.message)}</p></div></div>`).join(''):'<p class="empty">No events yet.</p>';
  }catch(err){
    byId('overallStatus').textContent='Unavailable';byId('overallStatus').className='warning';
    byId('healthState').textContent='OFFLINE';
  }
}
function escapeHtml(s){return String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));}
refresh();setInterval(refresh,5000);
