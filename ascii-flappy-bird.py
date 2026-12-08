# flappy.py - FLAPPY, 100% ASCII, NO TITLE SCREEN
# Run: python flappy.py -> http://localhost:8080
import http.server
import socketserver

HTML = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>FLAPPY - ASCII</title>
<style>
body{background:#000;display:flex;align-items:center;justify-content:center;min-height:100vh;margin:0}
pre{font-family:'Courier New',monospace;font-size:18px;line-height:1;background:#70c5ce;color:#000;padding:0;margin:0;cursor:pointer}
</style>
</head>
<body>
<pre id="game"></pre>
<script>
const W=50,H=26;
const el=document.getElementById('game');
const GRAVITY=30,FLAP_VEL=-13.5,MAX_FALL=15,PIPE_SPEED=7,PIPE_SPACING=1.65;
let birdY,vel,pipes,pickups,score,best,dead,lastFlap;
let shield,slowmo,slowmoTimer,deadTimer,shieldFlash,pipeTimer,lastTime;
best=parseInt(localStorage.getItem('flappyBest')||'0');
function reset(){
  birdY=12;vel=0;pipes=[];pickups=[];score=0;
  dead=false;lastFlap=0;shield=false;slowmo=false;slowmoTimer=0;
  deadTimer=0;shieldFlash=0;pipeTimer=0;lastTime=performance.now();
}
function flap(){
  const now=performance.now();
  if(now-lastFlap<120)return;
  lastFlap=now;
  if(dead)return;
  vel=FLAP_VEL;
}
function spawnPipe(){
  const gapSize=7;
  const gapY=3+Math.floor(Math.random()*(H-3-gapSize-4));
  pipes.push({x:W-2,gapY:gapY,gapSize:gapSize,passed:false});
  const r=Math.random();
  if(r<0.14)pickups.push({x:W,y:gapY+3,type:'$'});
  else if(r<0.20)pickups.push({x:W,y:gapY+3,type:'*'});
  else if(r<0.26)pickups.push({x:W,y:gapY+3,type:'@'});
  else if(r<0.31)pickups.push({x:W,y:gapY+3,type:'!'});
}
function die(){
  if(shield){shield=false;shieldFlash=20;vel=FLAP_VEL*0.6;pipes.forEach(p=>p.x+=2);return;}
  dead=true;deadTimer=1.5;
  if(score>best){best=score;localStorage.setItem('flappyBest',best);}
}
function loop(now){
  let dt=(now-lastTime)/1000;
  lastTime=now;
  if(dt>0.033)dt=0.033;
  if(dt<0)dt=0;
  if(shieldFlash>0)shieldFlash--;
  if(dead){
    deadTimer-=dt;
    if(deadTimer<=0)reset();
  }else{
    vel+=GRAVITY*dt;
    if(vel>MAX_FALL)vel=MAX_FALL;
    birdY+=vel*dt;
    if(birdY<1){birdY=1;if(vel<0)vel=0;}
    if(slowmo){slowmoTimer-=dt;if(slowmoTimer<=0)slowmo=false;}
    let spd=slowmo?PIPE_SPEED*0.5:PIPE_SPEED;
    pipeTimer+=dt;
    if(pipeTimer>=PIPE_SPACING){pipeTimer=0;spawnPipe();}
    pipes.forEach(p=>p.x-=spd*dt);
    pickups.forEach(p=>p.x-=spd*dt);
    pipes=pipes.filter(p=>p.x>-5);
    pickups=pickups.filter(p=>p.x>0&&!p.taken);
    pipes.forEach(p=>{if(!p.passed&&p.x+4<10){p.passed=true;score++;}});
    pickups.forEach(p=>{
      if(Math.abs(p.x-11)<1.5&&Math.abs(p.y-birdY)<1.5){
        p.taken=true;
        if(p.type==='$')score+=3;
        if(p.type==='*')shield=true;
        if(p.type==='@'){slowmo=true;slowmoTimer=4;}
        if(p.type==='!')vel=-16;
      }
    });
    if(birdY>=H-3)die();
    const by=Math.round(birdY);
    pipes.forEach(p=>{
      if(p.x<=12&&p.x+4>=10){
        if(by<p.gapY||by>p.gapY+p.gapSize)die();
      }
    });
  }
  draw();
  requestAnimationFrame(loop);
}
function draw(){
  let g=[];
  for(let y=0;y<H;y++){let row=[];for(let x=0;x<W;x++)row.push(' ');g.push(row);}
  for(let y=0;y<H-2;y++)for(let x=0;x<W;x++)if((x+y)%17===0)g[y][x]='.';
  pipes.forEach(p=>{
    for(let y=0;y<H-2;y++){
      const inGap=y>=p.gapY&&y<=p.gapY+p.gapSize;
      if(inGap)continue;
      for(let dx=0;dx<4;dx++){
        const x=Math.round(p.x)+dx;
        if(x<0||x>=W)continue;
        const isEdge=(dx===0||dx===3);
        const isCap=(y===p.gapY-1||y===p.gapY+p.gapSize+1);
        if(isCap)g[y][x]='=';
        else if(isEdge)g[y][x]='|';
        else g[y][x]='#';
      }
    }
  });
  for(let x=0;x<W;x++){g[H-2][x]='_';g[H-1][x]=(x+Math.floor(performance.now()/120))%4===0?'/':' ';}
  pickups.forEach(p=>{
    const x=Math.round(p.x),y=Math.round(p.y);
    if(x>=0&&x<W&&y>=0&&y<H-2)g[y][x]=p.type;
  });
  const by=Math.round(birdY);
  const bx=10;
  const wing=vel<0?'^':'v';
  if(!dead){
    if(by>=0&&by<H){g[by][bx]='(';g[by][bx+1]='o';g[by][bx+2]='>';}
    if(by+1>=0&&by+1<H){g[by+1][bx]='<';g[by+1][bx+1]=wing;g[by+1][bx+2]=')';}
    if(shield){
      for(let dx=-1;dx<=4;dx++){
        if(by-1>=0&&bx+dx>=0&&bx+dx<W)g[by-1][bx+dx]='-';
        if(by+2<H&&bx+dx>=0&&bx+dx<W)g[by+2][bx+dx]='-';
      }
    }
  }else{
    if(by>=0&&by<H){g[by][bx]='X';g[by][bx+1]='_';g[by][bx+2]='X';}
  }
  function putText(y,text){
    const sx=Math.floor((W-text.length)/2);
    for(let i=0;i<text.length;i++)if(sx+i>=0&&sx+i<W)g[y][sx+i]=text[i];
  }
  if(shieldFlash>0)putText(3,'SHIELD SAVED YOU!');
  putText(1,'SCORE: '+score);
  const bestText='BEST: '+best;
  for(let i=0;i<bestText.length;i++)g[1][W-bestText.length-1+i]=bestText[i];
  if(shield)putText(2,'[SHIELD ON]');
  if(slowmo)putText(2,'[SLOW-MO]');
  if(dead)putText(5,'GAME OVER - RESTARTING...');
  el.textContent=g.map(row=>row.join('')).join('\\n');
}
document.addEventListener('keydown',(e)=>{
  if(e.code==='Space'){e.preventDefault();if(e.repeat)return;flap();}
});
el.addEventListener('click',flap);
reset();
requestAnimationFrame(loop);
</script>
</body>
</html>
"""

class Handler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/html")
        self.end_headers()
        self.wfile.write(HTML.encode())
    def log_message(self, format, *args):
        pass

if __name__ == "__main__":
    socketserver.TCPServer.allow_reuse_address = True
    for port in [8080, 8081, 8082, 8083]:
        try:
            with socketserver.TCPServer(("", port), Handler) as httpd:
                print(f"FLAPPY is live at http://localhost:{port}")
                print("If that port was busy, I auto-picked the next free one.")
                print("Press CTRL+C to stop")
                httpd.serve_forever()
                break
        except OSError as e:
            print(f"Port {port} busy ({e}), trying next...")
            continue
