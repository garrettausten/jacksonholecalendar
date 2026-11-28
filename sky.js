(function(){
  // The header sky follows Jackson's clock and season. Without script, the CSS defaults stay.
  var hero=document.querySelector('.hero'); if(!hero) return;
  function mix(a,b,t){var o='#';for(var i=1;i<7;i+=2){var x=parseInt(a.substr(i,2),16),y=parseInt(b.substr(i,2),16);o+=('0'+Math.round(x+(y-x)*t).toString(16)).slice(-2);}return o;}
  var now=new Date(),P={};
  try{new Intl.DateTimeFormat('en-US',{timeZone:'America/Denver',hourCycle:'h23',year:'numeric',month:'numeric',day:'numeric',hour:'numeric',minute:'numeric'}).formatToParts(now).forEach(function(p){P[p.type]=+p.value;});}catch(e){return;}
  var mins=P.hour*60+P.minute, N=Math.round((Date.UTC(P.year,P.month-1,P.day)-Date.UTC(P.year,0,0))/864e5);
  var utc=now.getUTCHours()*60+now.getUTCMinutes(), off=((mins-utc+2160)%1440)-720;
  var rad=Math.PI/180, lat=43.48*rad, dec=-23.44*rad*Math.cos(2*Math.PI*(N+10)/365);
  var H=Math.acos((Math.sin(-0.833*rad)-Math.sin(lat)*Math.sin(dec))/(Math.cos(lat)*Math.cos(dec)))/rad*4;
  var B=2*Math.PI*(N-81)/364, eot=9.87*Math.sin(2*B)-7.53*Math.cos(B)-1.5*Math.sin(B);
  var noon=720+4*110.76-eot+off, rise=noon-H, set=noon+H;
  var phase = mins<rise-45||mins>set+40 ? 'night' : mins<rise+75 ? 'dawn' : mins<set-75 ? 'day' : 'dusk';
  var md=P.month*100+P.day, season = md>=1115||md<415 ? 'winter' : md>=920 ? 'fall' : 'summer';
  var m=/^#sky-(night|dawn|day|dusk)-(winter|summer|fall)$/.exec(location.hash); if(m){phase=m[1];season=m[2];}
  var SKY={night:['#070f1d','#14233d','#2f3f63'],dawn:['#2a3f6b','#d98aa0','#fbd3a4'],day:['#2a6fb0','#74b2e0','#cfe8f5'],dusk:['#1c3557','#c2607a','#f7b267']}[phase];
  var L={summer:{hills:'#3f7a4d',fore:'#24533a',tree:'#173b2b',range:'#4a6a8c',range2:'#6f8fb0',snow:'#f6f3ee'},
         fall:{hills:'#c9962e',fore:'#7a5a1e',tree:'#1f3f2e',range:'#4a6a8c',range2:'#6f8fb0',snow:'#f6f3ee'},
         winter:{hills:'#eef2f5',fore:'#d5dee6',tree:'#1f3b33',range:'#5d7896',range2:'#8aa3bd',snow:'#ffffff'}}[season];
  var T={night:['#081120',.72,'#5a6f95',.38],dawn:['#4a3a5e',.22,'#ff9fb0',.38],day:['#000000',0,'#ffffff',0],dusk:['#3a2748',.38,'#ffb38a',.28]}[phase];
  var s=hero.style;
  s.setProperty('--sky1',SKY[0]);s.setProperty('--sky2',SKY[1]);s.setProperty('--sky3',SKY[2]);
  ['hills','fore','tree','range','range2'].forEach(function(k){s.setProperty('--'+k,mix(L[k],T[0],T[1]));});
  s.setProperty('--snow',mix(L.snow,T[2],T[3]));
  s.setProperty('--stars',phase==='night'?1:0);
  s.setProperty('--dim',{night:.85,dawn:.88,day:1,dusk:.82}[phase]);
  s.background=SKY[0];
  var sun=hero.querySelector('.sun'), S={night:[940,86,28,'#f1ead6',1],dawn:[905,246,50,'#ffe7b3',0],day:[1015,84,38,'#fff3c4',1],dusk:[905,246,50,'#ffd28a',1]}[phase];
  if(sun){sun.setAttribute('cx',S[0]);sun.setAttribute('cy',S[1]);sun.setAttribute('r',S[2]);sun.style.fill=S[3];sun.style.opacity=S[4];}
})();
