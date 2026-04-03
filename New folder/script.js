(function(){
  // Small helper to set years
  document.getElementById('year')?.appendChild(document.createTextNode(new Date().getFullYear()));
  document.getElementById('year2')?.appendChild(document.createTextNode(new Date().getFullYear()));
  document.getElementById('year3')?.appendChild(document.createTextNode(new Date().getFullYear()));

  // Theme toggle (adds .light to body)
  const themeToggle = document.getElementById('themeToggle');
  if(themeToggle){
    themeToggle.addEventListener('click', ()=>{
      document.body.classList.toggle('light');
      themeToggle.textContent = document.body.classList.contains('light') ? 'Toggle Dark' : 'Toggle Light';
    });
  }

  // Simple home/dashboard simulated metrics
  let simInterval = null;
  const demoComfort = document.getElementById('demoComfort');
  const demoAQI = document.getElementById('demoAQI');
  const demoOccupancy = document.getElementById('demoOccupancy');
  const homeComfort = document.getElementById('homeComfort');
  const homeAQI = document.getElementById('homeAQI');
  const homeAlerts = document.getElementById('homeAlerts');

  function randomInt(min,max){return Math.floor(Math.random()*(max-min+1))+min}

  function stepSim(){
    const aqi = randomInt(40,160);
    const occ = randomInt(5,60);
    // comfort index: 0-100 (higher better) simple formula
    const comfort = Math.max(0, Math.round(100 - (aqi/2) - (occ*0.6)));

    if(demoComfort) demoComfort.textContent = comfort;
    if(demoAQI) demoAQI.textContent = aqi;
    if(demoOccupancy) demoOccupancy.textContent = occ;
    if(homeComfort) homeComfort.textContent = comfort;
    if(homeAQI) homeAQI.textContent = aqi;
    if(homeAlerts) homeAlerts.textContent = (comfort<50? randomInt(1,4) : randomInt(0,1));
  }

  document.getElementById('startSim')?.addEventListener('click', ()=>{
    if(simInterval) return;
    stepSim();
    simInterval = setInterval(stepSim, 1800);
  });
  document.getElementById('stopSim')?.addEventListener('click', ()=>{
    if(simInterval){clearInterval(simInterval);simInterval=null}
  });

  // Simple driver chart (canvas drawing without libs)
  const driverChart = document.getElementById('driverChart');
  if(driverChart && driverChart.getContext){
    const ctx = driverChart.getContext('2d');
    const speeds = [40,45,50,48,42,37,48,52];
    const max = Math.max(...speeds)+10;
    ctx.clearRect(0,0,driverChart.width,driverChart.height);
    // draw axes
    ctx.strokeStyle = 'rgba(255,255,255,0.08)';
    ctx.beginPath();
    ctx.moveTo(40,10);ctx.lineTo(40,170);ctx.lineTo(600,170);ctx.stroke();
    // plot
    ctx.beginPath();
    ctx.strokeStyle = 'rgba(96,165,250,0.95)';
    speeds.forEach((s,i)=>{
      const x = 40 + (i*(520/(speeds.length-1)));
      const y = 170 - ((s/max)*140);
      if(i===0) ctx.moveTo(x,y); else ctx.lineTo(x,y);
      // dot
      ctx.fillStyle='white';ctx.beginPath();ctx.arc(x,y,3,0,Math.PI*2);ctx.fill();
    });
    ctx.stroke();
  }

  // Maintenance: sample bus list + dynamic fill
  const buses = [
    {reg:'7924/DH',route:'City Loop',lastService:'2025-08-01'},
    {reg:'7831/BP',route:'Uptown Express',lastService:'2025-07-12'},
    {reg:'7998/MN',route:'Harbour Link',lastService:'2025-05-21'}
  ];

  function makeRow(name,value,notes=''){
    return `<tr><td>${name}</td><td>${value}</td><td class="muted">${notes}</td></tr>`;
  }

  const busList = document.getElementById('busList');
  const template = document.getElementById('busTemplate');
  if(busList && template){
    buses.forEach((b,idx)=>{
      const node = template.content.cloneNode(true);
      node.querySelector('.bus-reg').textContent = b.reg;
      node.querySelector('.bus-desc').textContent = `Route: ${b.route} — Last serviced: ${b.lastService}`;
      const expand = node.querySelector('.expandBtn');
      const details = node.querySelector('.bus-details');

      // Predictions
      const pred = node.querySelector('.predDays');
      const days = Math.floor(Math.random()*40)+5;
      pred.textContent = days;

      // simple chart on canvas (miniChart)
      const canvas = node.querySelector('.miniChart');
      if(canvas && canvas.getContext){
        const ctx = canvas.getContext('2d');
        const data = Array.from({length:20},()=>Math.floor(Math.random()*100));
        ctx.clearRect(0,0,canvas.width,canvas.height);
        ctx.beginPath();
        ctx.strokeStyle='rgba(45,212,191,0.9)';
        data.forEach((v,i)=>{
          const x = 10 + (i*( (canvas.width-20)/(data.length-1) ));
          const y = canvas.height - 10 - (v/100)*(canvas.height-20);
          if(i===0) ctx.moveTo(x,y); else ctx.lineTo(x,y);
        });
        ctx.stroke();
      }

      // Fill tables
      const eng = node.querySelector('.engineBody');
      eng.innerHTML = makeRow('Fluid levels', 'OK', 'Engine oil & coolant levels normal') +
                      makeRow('Fuel type', 'Diesel', 'Regular diesel') +
                      makeRow('Fuel filter', 'Good', 'No clog detected');

      const chassis = node.querySelector('.chassisBody');
      chassis.innerHTML = makeRow('Suspension health','Fair','Monitor for wear')+
                          makeRow('Air bellow pressure','72 PSI','Within acceptable limits')+
                          makeRow('Brake health','Good','Pads 60%')+
                          makeRow('Tyres condition','Worn','Replace soon')+
                          makeRow('Wheel alignment','OK','');

      const elect = node.querySelector('.electBody');
      elect.innerHTML = makeRow('Infotainment screen','OK','No faults')+
                         makeRow('Sensors','Customizable','Proposed set: AQ, CO2, Occupancy')+
                         makeRow('Battery voltage','12.5V','Predicted life ~18 months')+
                         makeRow('Lights','OK','Headlights/taillights functional');

      expand.addEventListener('click', ()=>{
        const shown = details.style.display !== 'none';
        details.style.display = shown ? 'none' : 'block';
        expand.textContent = shown ? 'View details' : 'Hide details';
      });

      busList.appendChild(node);
    });
  }

})();
