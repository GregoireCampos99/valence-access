// Shared by the two dashboards and the portfolio. No observations are stored on disk.
const Live = (() => {
  const now = () => Date.now()/1000
  const clock = t => new Date(t*1000).toLocaleTimeString('fr-FR',{timeZone:'Europe/Paris',hour:'2-digit',minute:'2-digit',second:'2-digit'})
  const recent = (t,age=300) => Number.isFinite(t) && t>now()-age && t<=now()+60
  async function request(url, binary=false) {
    const response=await fetch(url,{signal:AbortSignal.timeout(12000)})
    if(!response.ok) throw Error('HTTP '+response.status)
    return binary ? response.arrayBuffer() : response.json()
  }
  function inside([lat,lon],ring) {
    let result=false
    for(let i=0,j=ring.length-1;i<ring.length;j=i++){
      const [x,y]=ring[i], [a,b]=ring[j]
      if((y>lat)!==(b>lat) && lon<(a-x)*(lat-y)/(b-y)+x)result=!result
    }
    return result
  }
  let boundary
  async function city(){
    boundary ??= (await request('valence.geojson')).geometry.coordinates[0]
    return pt=>inside(pt,boundary)
  }
  function watch(load,render,interval=30,maxAge=300,enabled=()=>true){
    let last, busy=false, next=0, failed=false, displayed=false
    function publish(){
      const valid=last && recent(last.time,maxAge)
      displayed=!!valid
      render(valid?last:null,failed?'error':last&&!valid?'stale':last?'ok':'loading')
    }
    async function poll(){
      if(document.hidden || !enabled() || busy)return
      if(now()<next){publish();return}
      busy=true
      try {
        const value=await load()
        last=value
        failed=false
      } catch {failed=true}
      next=now()+Math.max(interval,Number(last?.ttl)||0)
      busy=false
      publish()
    }
    setInterval(()=>{
      if(document.hidden || !enabled())return
      if(displayed && !recent(last.time,maxAge))publish()
      if(now()>=next)poll()
    },1000)
    document.addEventListener('visibilitychange',poll)
    poll()
    return poll
  }
  return {now,clock,recent,request,city,inside,watch}
})()
