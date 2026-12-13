function tracking(type,map){
  const bikes=type==='bikes'
  const get=id=>document.getElementById(id)
  const group=L.layerGroup()
  let current,state='loading',selected,resume,visible=false
  const buttons=new Map()
  const markers=new Map()
  const text=(tag,content)=>{
    const node=document.createElement(tag)
    node.textContent=content
    return node
  }
  function label(row){
    if(!bikes)return 'Ligne '+row.line+' · Bus '+row.id
    return row.name
  }
  function detail(row){
    if(!bikes)return 'Position à '+Live.clock(row.time)
    return (row.bikes===null?'Location indisponible':row.bikes+' vélo(s)')+' · '+
      (row.docks===null?'Retour indisponible':row.docks===0?'Station pleine':row.docks+' place(s)')
  }
  function focus(row){
    selected=row.id
    map.setView(row.pt,Math.max(15,map.getZoom()))
    markers.get(row.id)?.openPopup()
  }
  function popup(row,rows){
    const node=document.createElement('div')
    node.append(text('b',label(row)),text('div',detail(row)))
    if(bikes){
      if(row.time)node.append(text('small','Signal à '+Live.clock(row.time)))
      node.append(text('h4',row.docks===0 && row.bikes!==0?'Retour possible à proximité':'Vélos à proximité'))
      for(const {r,metres} of Bikes.alternatives(row,rows,(a,b)=>map.distance(a,b))){
        const button=text('button',r.name+' · '+metres+' m')
        button.onclick=()=>focus(r)
        node.append(button)
      }
      node.append(text('small','Distances à vol d’oiseau'))
    }
    return node
  }
  function draw(){
    if(!visible)return
    const rows=current?.rows??[]
    const search=get('find').value.trim().toLowerCase()
    const previous=markers.get(selected)?.isPopupOpen()?selected:null
    group.clearLayers()
    markers.clear()
    const list=get('vehicles')
    const focused=document.activeElement?.dataset.item
    list.replaceChildren()
    buttons.clear()
    const message=state==='loading'?'Connexion…':state==='stale'?'Données trop anciennes':
      state==='error'?'Mise à jour impossible':'Mis à jour'
    get('stamp').textContent=message+(current?' · '+Live.clock(current.time):'')+' · heure de Paris'
    get('total').textContent=current?.count??'—'
    get('extra').textContent=!current?'':bikes?
      rows.filter(r=>r.bikes===0).length+' stations vides · '+rows.filter(r=>r.docks===0).length+' pleines':
      new Set(rows.map(r=>r.line)).size+' lignes observées'
    const sorted=[...rows].sort((a,b)=>label(a).localeCompare(label(b),'fr',{numeric:true}))
    for(const row of sorted){
      const color=bikes?Bikes.color(row):'#234add'
      const marker=L.circleMarker(row.pt,{radius:9,color:'#fff',weight:2,fillColor:color,fillOpacity:1})
        .bindPopup(()=>popup(row,rows),{autoPan:false}).addTo(group)
      if(!bikes)marker.bindTooltip(text('b',row.line),{permanent:true,direction:'top',offset:[0,-6]})
      else marker.bindTooltip(text('span',label(row)+' · '+detail(row)))
      marker.on('popupopen',()=>{selected=row.id})
      markers.set(row.id,marker)
      if(!label(row).toLowerCase().includes(search))continue
      const button=text('button',label(row))
      button.append(text('small',detail(row)))
      button.style.borderLeft='5px solid '+color
      button.dataset.item=row.id
      button.onclick=()=>focus(row)
      buttons.set(row.id,button)
      list.append(button)
    }
    if(previous)markers.get(previous)?.openPopup()
    if(focused)buttons.get(focused)?.focus({preventScroll:true})
    if(!list.children.length && current)list.append(text('p','Aucun résultat dans Valence.'))
  }
  get('find').oninput=draw
  return enabled=>{
    visible=enabled
    get('analysis').hidden=enabled
    get('tracking').hidden=!enabled
    if(!enabled){group.remove();return}
    group.addTo(map)
    if(!resume){
      resume=Live.watch(bikes?Bikes.load:Buses.load,(data,status)=>{
        current=data
        state=status
        draw()
      },30,bikes?300:180,()=>visible)
    }else resume()
    draw()
  }
}
