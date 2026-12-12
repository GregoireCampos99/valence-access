function districtStats(census, samples, mode, kind, limit){
  const areas=[]
  let workforce=0, unemployed=0
  for(const feature of census.features){
    const p=feature.properties
    const points=samples[p.code]
    if(!p.population || !points?.length)continue
    const times=points.map(s=>s[mode][kind])
    const share=times.filter(t=>t<=limit).length/times.length
    areas.push({...p,feature,share,n:times.length,mean:times.reduce((a,b)=>a+b,0)/times.length,
      rate:p.active ? p.unemployed/p.active : null})
    workforce+=p.active
    unemployed+=p.unemployed
  }
  const benchmark=unemployed/workforce
  function weighted(rows){
    const population=rows.reduce((sum,d)=>sum+d.population,0)
    const covered=rows.reduce((sum,d)=>sum+d.population*d.share,0)
    return {population, covered, percent:population?100*covered/population:null}
  }
  const ranked=areas.filter(d=>d.n>=5).sort((a,b)=>a.share-b.share || b.mean-a.mean)
  const comparable=ranked.filter(d=>d.active>=100)
  return {areas,ranked,benchmark,city:weighted(areas),
    higher:weighted(comparable.filter(d=>d.rate>=benchmark)),
    lower:weighted(comparable.filter(d=>d.rate<benchmark))}
}

function drawDistricts(census,samples,mode,kind,limit){
  const {areas,ranked,benchmark,city,higher,lower}=districtStats(census,samples,mode,kind,limit)
  const format=n=>Math.round(n).toLocaleString('fr-FR')
  el('result').innerHTML='<strong>'+city.percent.toFixed(1)+' %</strong>couverture estimée · '+limit+
    ' min<small>≈ '+format(city.covered)+' sur '+format(city.population)+' habitants</small>'
  const gap=higher.percent-lower.percent
  el('comparison').textContent='Accès estimé dans les IRIS à chômage ≥ '+(benchmark*100).toFixed(2)+
    ' % (moyenne communale) : '+higher.percent.toFixed(1)+' %. Sous ce seuil : '+lower.percent.toFixed(1)+
    ' %. Écart : '+(gap>0?'+':'')+gap.toFixed(1)+' points.'
  const list=el('ranking')
  list.replaceChildren()
  const shapes={}
  for(const d of areas){
    const color=d.n<5?'#868e96':d.share<.5?'#c95335':d.share<.8?'#bf881c':'#007b6c'
    const desc=d.name+' · '+(100*d.share).toFixed(1)+' % · '+d.n+' points'
    const polygon=L.geoJSON(d.feature,{style:{color:'#fff',weight:1,fillColor:color,fillOpacity:.68}}).addTo(layer)
    polygon.bindTooltip(tip(desc+(d.n<5?' · échantillon faible':'')))
    shapes[d.code]={color,polygon}
  }
  for(const [index,d] of ranked.entries()){
    const {polygon,color}=shapes[d.code]
    const row=document.createElement('button')
    row.textContent=(index+1)+'. '+d.name+' · '+(100*d.share).toFixed(1)+' %'
    row.style.setProperty('--accent',color)
    const detail=document.createElement('small')
    detail.textContent=format(d.population)+' hab. · '+d.mean.toFixed(1)+' min en moyenne · chômage '+
      (d.active>=100?(d.rate*100).toFixed(1)+' %':'n.d.')
    row.append(detail)
    row.onclick=()=>{map.fitBounds(polygon.getBounds(),{padding:[25,25]});polygon.openTooltip()}
    list.append(row)
  }
}
if(typeof module!=='undefined')module.exports={districtStats}
