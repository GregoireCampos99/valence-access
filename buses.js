// Decode only the length-delimited, integer and fixed-width fields used by
// GTFS-RT FeedMessage / FeedEntity / VehiclePosition / Position / TripDescriptor.
const Buses=(()=>{
  const endpoint='https://proxy.transport.data.gouv.fr/resource/citea-valence-gtfs-rt-vehicle-position'
  const decoder=new TextDecoder()
  function fields(bytes){
    const view=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength)
    let i=0
    function integer(){
      let n=0
      for(let shift=0;shift<70;shift+=7){
        const b=view.getUint8(i++)
        n+=(b&127)*2**shift
        if(b<128)return n
      }
      throw Error('Invalid varint')
    }
    const values={}
    while(i<bytes.length){
      const key=integer(), id=Math.floor(key/8)
      let value
      switch(key%8){
        case 0:value=integer();break
        case 1:i+=8;break
        case 2:{
          const length=integer()
          value=bytes.subarray(i,i+length)
          i+=length
          break
        }
        case 5:value=view.getFloat32(i,true);i+=4;break
        default:throw Error('Invalid wire type')
      }
      if(!id || i>bytes.length)throw Error('Invalid field')
      ;(values[id]??=[]).push(value)
    }
    return values
  }
  const read=(message,id)=>message[id]?.[0]
  const nested=(message,id)=>fields(read(message,id)??new Uint8Array())
  function parse(buffer,inside){
    const feed=fields(new Uint8Array(buffer))
    const header=nested(feed,1)
    if(read(header,2)===1 || !read(header,3))throw Error('Expected timestamped full feed')
    const rows=[]
    for(const raw of feed[2]??[]){
      const entity=fields(raw)
      if(read(entity,2) || !read(entity,4))continue
      const vehicle=nested(entity,4), position=nested(vehicle,2)
      const pt=[read(position,1),read(position,2)]
      const time=read(vehicle,5)??read(header,3)
      if(!pt.every(Number.isFinite) || !inside(pt) || !Live.recent(time,180))continue
      const line=decoder.decode(read(nested(vehicle,1),5))||'—'
      const id=decoder.decode(read(entity,1))
      rows.push({pt,time,line,id})
    }
    return {time:read(header,3),count:rows.length,rows}
  }
  async function load(){
    const inside=await Live.city()
    return parse(await Live.request(endpoint,true),inside)
  }
  return {load,parse}
})()
