import streamlit as st
import streamlit.components.v1 as components


def set_background():
    st.markdown('''<style>
    .stApp {background:linear-gradient(120deg,#e8f2ff,#fff5ed,#f0eaff,#e5faf6);background-size:300% 300%;animation:gradient 20s ease infinite;}
    @keyframes gradient {0%,100%{background-position:0% 50%}50%{background-position:100% 50%}}
    [data-testid="stHeader"], [data-testid="stMain"] {background:transparent;}
    .block-container {max-width:1200px;padding-top:2rem;padding-bottom:3rem;position:relative;z-index:1;}
    .main-title {text-align:center;font-size:clamp(30px,5vw,50px);font-weight:850;color:#312e81;margin:15px 0 8px;}
    .subtitle {text-align:center;color:#475569;margin-bottom:30px;}
    .recommendation-heading {font-size:32px;font-weight:750;color:#312e81;margin:25px 0 20px;}
    [data-testid="stVerticalBlockBorderWrapper"], [data-testid="stVerticalBlock"]:has(> div > .movie-number) {border-radius:20px;}
    [data-testid="stVerticalBlockBorderWrapper"] {background:rgba(255,255,255,.8);box-shadow:0 8px 24px #4338ca12;transition:box-shadow .3s;}
    [data-testid="stVerticalBlockBorderWrapper"]:hover {box-shadow:0 12px 32px #4338ca30;}
    .movie-number {color:#6366a0;font-size:15px;font-weight:700;margin-bottom:8px;}
    .movie-title {color:#312e81;font-size:30px;font-weight:800;margin-bottom:12px;}
    .overview-title {color:#7c3aed;font-size:21px;font-weight:700;margin:12px 0 8px;}
    .overview-text {color:#334155;font-size:17px;line-height:1.7;}
    .release-date {color:#475569;font-weight:600;}
    div[data-baseweb="select"] > div {background:#ffffffeb;border-radius:12px;color:#1e293b;}
    div.stButton > button {width:100%;min-height:50px;border:0;border-radius:12px;background:linear-gradient(100deg,#4f46e5,#9333ea);color:white;font-weight:700;transition:transform .25s,box-shadow .25s;}
    div.stButton > button:hover {color:white;transform:translateY(-3px);box-shadow:0 10px 25px #6366f155;}
    [data-testid="stImage"] img {border-radius:14px;transition:transform .3s,box-shadow .3s;}
    [data-testid="stImage"] img:hover {transform:scale(1.025);box-shadow:0 10px 30px #6366f144;}
    @media(prefers-reduced-motion:reduce){.stApp{animation:none} *{transition:none!important}}
    </style>''',unsafe_allow_html=True)
    components.html('''<script>
    (()=>{
      let w,d;try{w=window.parent;d=w.document;}catch(e){return;}
      if(w.__cinemaCleanup)w.__cinemaCleanup();
      if(w.matchMedia('(prefers-reduced-motion: reduce)').matches)return;
      const app=d.querySelector('.stApp');if(!app)return;
      const c=d.createElement('canvas');c.setAttribute('aria-hidden','true');
      Object.assign(c.style,{position:'fixed',inset:'0',width:'100%',height:'100%',pointerEvents:'none',zIndex:'0'});
      app.prepend(c);const ctx=c.getContext('2d');
      let W,H,frame,particles=[],objects=[],bursts=[];
      const mouse={x:-9999,y:-9999},colors=['#818cf8','#c084fc','#60a5fa','#f472b6','#f59e0b','#14b8a6'],icons=['🎬','🎥','🍿','🎞️','🎟️','📽️','⭐','✨'];
      const rand=(a,b)=>a+Math.random()*(b-a);
      function resize(){W=w.innerWidth;H=w.innerHeight;const r=Math.min(w.devicePixelRatio||1,2);c.width=W*r;c.height=H*r;ctx.setTransform(r,0,0,r,0,0);particles=Array.from({length:W<768?40:90},(_,i)=>({x:rand(0,W),y:rand(0,H),vx:rand(-.6,.6),vy:rand(-.6,.6),r:rand(1.5,3.5),color:colors[i%colors.length]}));objects=Array.from({length:W<768?8:18},(_,i)=>({x:rand(0,W),y:rand(0,H),v:rand(.25,.8),s:rand(28,55),a:rand(0,6.28),icon:icons[i%icons.length]}));}
      function move(e){mouse.x=e.clientX;mouse.y=e.clientY;}
      function leave(){mouse.x=mouse.y=-9999;}
      function click(e){for(let i=0;i<35;i++){const a=rand(0,6.28),s=rand(1,5);bursts.push({x:e.clientX,y:e.clientY,vx:Math.cos(a)*s,vy:Math.sin(a)*s,life:1,color:colors[i%colors.length]});}bursts=bursts.slice(-350);}
      function repel(p,r,strength){const dx=p.x-mouse.x,dy=p.y-mouse.y,dist=Math.hypot(dx,dy);if(dist>0&&dist<r){p.x+=dx/dist*(1-dist/r)*strength;p.y+=dy/dist*(1-dist/r)*strength;}}
      function draw(){if(!c.isConnected){cleanup();return;}ctx.clearRect(0,0,W,H);const g=ctx.createRadialGradient(mouse.x,mouse.y,0,mouse.x,mouse.y,180);g.addColorStop(0,'#a78bfa35');g.addColorStop(1,'#a78bfa00');ctx.fillStyle=g;ctx.fillRect(0,0,W,H);
      for(const p of particles){repel(p,130,4);p.x=(p.x+p.vx+W)%W;p.y=(p.y+p.vy+H)%H;ctx.globalAlpha=.7;ctx.fillStyle=p.color;ctx.beginPath();ctx.arc(p.x,p.y,p.r,0,6.28);ctx.fill();}ctx.globalAlpha=1;
      for(let i=0;i<particles.length;i++)for(let j=i+1;j<particles.length;j++){const a=particles[i],b=particles[j],dist=Math.hypot(a.x-b.x,a.y-b.y);if(dist<120){ctx.strokeStyle=`rgba(99,102,241,${(1-dist/120)*.3})`;ctx.beginPath();ctx.moveTo(a.x,a.y);ctx.lineTo(b.x,b.y);ctx.stroke();}}
      for(const o of objects){repel(o,150,2);o.y-=o.v;o.a+=.004;if(o.y<-70){o.y=H+70;o.x=rand(0,W)}if(o.x<-70)o.x=W+70;if(o.x>W+70)o.x=-70;ctx.save();ctx.translate(o.x,o.y);ctx.rotate(o.a);ctx.font=o.s+'px Arial';ctx.globalAlpha=.38;ctx.textAlign='center';ctx.fillText(o.icon,0,0);ctx.restore();}
      for(const b of bursts){b.x+=b.vx;b.y+=b.vy;b.vy+=.03;b.life-=.018;ctx.globalAlpha=Math.max(0,b.life);ctx.fillStyle=b.color;ctx.beginPath();ctx.arc(b.x,b.y,Math.max(0,4*b.life),0,6.28);ctx.fill();}bursts=bursts.filter(b=>b.life>0);ctx.globalAlpha=1;frame=w.requestAnimationFrame(draw);}
      function cleanup(){w.cancelAnimationFrame(frame);w.removeEventListener('resize',resize);w.removeEventListener('pointermove',move);w.removeEventListener('blur',leave);w.removeEventListener('pointerdown',click);c.remove();if(w.__cinemaCleanup===cleanup)delete w.__cinemaCleanup;}
      w.__cinemaCleanup=cleanup;w.addEventListener('resize',resize);w.addEventListener('pointermove',move);w.addEventListener('blur',leave);w.addEventListener('pointerdown',click);window.addEventListener('pagehide',cleanup,{once:true});resize();draw();
    })();</script>''',height=0,scrolling=False)
