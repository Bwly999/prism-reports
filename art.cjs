// Original point surface rendered offscreen once. No remote requests.
const { chromium }=require("playwright"), fs=require("fs")
async function run(){
 const browser=await chromium.launch({executablePath:'/usr/bin/chromium',args:['--no-sandbox']})
 const page=await browser.newPage()
 const save=async(name,fn)=>{
  const data=await page.evaluate(fn)
  fs.writeFileSync('assets/'+name+'.webp',Buffer.from(data.split(',')[1],'base64'))
 }
 await save('field',()=>{
  const c=document.createElement('canvas'),g=c.getContext('2d')
  let W=844,H=346,s=2.5;c.width=W*s;c.height=H*s;g.scale(s,s)
  let seed=138;function rand(){return (seed=seed*16807%2147483647)/2147483647}
  const exp=x=>Math.exp(-x*x)
  function point(x,z){
   let X=x+z*66,y=215+z*94
   let k=(x0,xs,z0,zs)=>exp((x-x0)/xs)*exp((z-z0)/zs)
   let ht=171*k(502,91,-.27,.5)+81*k(276,95,.06,.43)+74*k(830,150,-.4,.67)+43*k(625,145,.5,.35)
    +22*Math.sin(x*.019+z*4.1)*Math.cos(x*.006-z*2.5)+9*Math.sin(x*.033-z*6)*Math.sin(x*.011+z*.6)
   y-=ht
   return [X,y,ht]
  }
  function color(x,z,y){
   let u=Math.cos(x*.009-z*3.7),h=201+u*6+3*Math.sin(z*10+x*.012)
   let l=68+5*Math.cos(x*.013+z*5)+Math.min(13,Math.abs(y-150)/9)
   return 'hsl('+h+' 94% '+l+'%)'
  }
  const clamp=a=>Math.min(1,Math.max(0,a))
  let opacity=(x,z)=>clamp((x-16)/209)*clamp((W+62-x)/110)*clamp((1.03-Math.abs(z))/.55)
  for(let i=0;i<1600;i++){
   let x=rand()*W,y=rand()*H,r=rand()**3*1.6+.28
   g.fillStyle=color(x,y/330,y)
   g.globalAlpha=rand()*.42*opacity(x,.3)
   g.beginPath();g.arc(x,y,r,0,Math.PI*2);g.fill()
  }
  function blur(x,y,r,ratio,col){
   g.save();g.globalAlpha=1;g.translate(x,y);g.scale(1,ratio)
   let gr=g.createRadialGradient(0,0,0,0,0,r);gr.addColorStop(0,col);gr.addColorStop(1,'rgba(230,245,255,0)')
   g.fillStyle=gr;g.fillRect(-r,-r,2*r,2*r);g.restore()
  }
  blur(470,175,360,.38,'#a0d9ff99')
  blur(650,152,290,.48,'#82deff80')
  blur(326,232,230,.46,'#a9edff9a')
  for(let j=0;j<=128;j++){
   let z=j/64-1
   const pts=Array.from({length:305},(_,i)=>point(i*3.3-85,z))
   g.beginPath()
   pts.forEach(([x,y],i)=>i?g.lineTo(x,y):g.moveTo(x,y))
   g.lineTo(W+100,H);g.lineTo(-100,H);g.closePath()
   g.fillStyle='#fafcff';g.globalAlpha=(.022+.026*clamp(z+.3))*clamp((1-z)*2)
   g.fill()
   for(let i=1;i<pts.length;i++){
    let [x,y,h]=pts[i],[a,b]=pts[i-1]
    const opacityHere=opacity(x,z)
    if(!opacityHere)continue
    g.fillStyle=g.strokeStyle=color(x,z,y)
    g.globalAlpha=opacityHere*(.095+(j%4===0?.36:.13))
    g.lineWidth=.65;g.beginPath();g.moveTo(a,b);g.lineTo(x,y);g.stroke()
    if(i%2===0&&j>0){
     let [u,v]=point(i*3.3-85,z-1/64)
     g.globalAlpha=opacityHere*(.11+(i%4===0?.15:.05))
     g.lineWidth=.48;g.beginPath();g.moveTo(x,y);g.lineTo(u,v);g.stroke()
    }
    let r=(.75+.57*clamp(z+.5))*(.4+.6*clamp(x/230))
    g.globalAlpha=opacityHere*(.78+rand()*.21)
    g.beginPath();g.arc(x,y,r,0,6.284);g.fill()
   }
  }
  const dest=g.createLinearGradient(0,0,0,H)
  dest.addColorStop(0,'#0000');dest.addColorStop(.13,'#000');dest.addColorStop(.7,'#000');dest.addColorStop(1,'#0000')
  g.globalAlpha=1;g.globalCompositeOperation='destination-in';g.fillStyle=dest;g.fillRect(0,0,W,H)
  const xgrad=g.createLinearGradient(0,0,240,0);xgrad.addColorStop(0,'#0000');xgrad.addColorStop(1,'#000');g.fillStyle=xgrad;g.fillRect(0,0,W,H)
  return c.toDataURL('image/webp',.93)
 })
 await browser.close()
}
run()
