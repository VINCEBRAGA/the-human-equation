// The same page geometry drives preview and PDF. All measurements are in PDF points.
const lifnyPlan = (() => {
  'use strict'
  const forest='#183C34', ivory='#F5F1E8', gold='#C1A16D', sage='#8DAB98', ink='#252C2A', plum='#694678'
  const bytes = str => Uint8Array.from(atob(str), ch => ch.charCodeAt(0))
  const fallback = {serif:'Georgia, serif', italic:'Georgia, serif', sans:'Arial, sans-serif', bold:'Arial, sans-serif'}
  let loading, loaded=false
  // The single-file build inlines this template. No plan contents enter the asset request.
  function prepare() {
    if (window.lifnyPlanType && !loading) return Promise.resolve()
    if (!loading) loading = new Promise(resolve => {
      const source = document.getElementById('planType').content.querySelector('script')
      const script = document.createElement('script')
      if (source.hasAttribute('src')) {
        script.onload = script.onerror = resolve
        script.src = source.getAttribute('src')
      } else script.textContent = source.textContent
      document.head.append(script)
      if (!script.src) resolve()
    }).then(async () => {
      if (!window.lifnyPlanType || !document.fonts) return
      const faces = await Promise.all(Object.values(window.lifnyPlanType).map(f =>
        new FontFace(f.name, bytes(f.data)).load()))
      faces.forEach(f => document.fonts.add(f))
      loaded = true
    }).catch(() => {}) // Local type or system fonts still allow offline export.
    return loading
  }
  function setFont(ctx, face, size) {
    const style = face==='italic' ? 'italic ' : face==='bold' ? 'bold ' : ''
    const local = '"Noto Sans CJK JP", "Apple Color Emoji", "Noto Color Emoji", sans-serif'
    ctx.font = loaded ? size+'px '+window.lifnyPlanType[face].name+', '+local :
      style+size+'px '+fallback[face].split(',')[0]+', '+local
  }
  const encoded = (font, s) => font && Array.from(s).every(c => font.glyphs[c])
  // Keep the smallest line count, then balance short paragraphs without breaking a word.
  function wrap(value, width, measure) {
    return String(value).replace(/\n{3,}/g,'\n\n').split('\n').flatMap(paragraph => {
      if (measure(paragraph)<=width) return [paragraph]
      const rows = brand.wrap({measureText:s=>({width:measure(s)})},paragraph,width)
      if (rows.length < 2 || rows.length > 4) return rows
      const words = paragraph.trim().split(/\s+/)
      if (words.some(w=>measure(w)>width)) return rows
      for (let i=rows.length-1;i>0;i--) {
        const parts = rows[i-1].split(' ')
        while (parts.length>1) {
          const tail = parts.at(-1)+' '+rows[i]
          if (parts.at(-2)==='to' && measure(rows[i])>width*.45) break
          if (measure(tail)>width || measure(tail)>=measure(rows[i-1])) break
          rows[i]=tail
          parts.pop()
          rows[i-1]=parts.join(' ')
        }
      }
      return rows
    })
  }

  function layout(d, index, count) {
    const ctx=document.createElement('canvas').getContext('2d')
    const ops=[]
    const rect=(x,y,w,h,color)=>ops.push({kind:'rect',x,y,w,h,color})
    const path=(pts,color,stroke=0)=>ops.push({kind:'path',pts,color,stroke})
    const line=(x,y,X,Y,color,width)=>path([[x,y],[X,Y]],color,width)
    function circle(x,y,r,color,stroke=0) {
      const k=r*.55228475
      path([[x+r,y],[x+r,y+k,x+k,y+r,x,y+r],[x-k,y+r,x-r,y+k,x-r,y],
            [x-r,y-k,x-k,y-r,x,y-r],[x+k,y-r,x+r,y-k,x+r,y]],color,stroke)
    }
    function measure(t,face,size) {
      const f=window.lifnyPlanType?.[face]
      if (encoded(f,t)) return Array.from(t).reduce((n,c)=>n+f.glyphs[c][1],0)*size/1000
      setFont(ctx,face,size)
      return ctx.measureText(t).width
    }
    function text(t,x,y,size=14,face='bold',color=forest,right=false) {
      const w=measure(t,face,size)
      if (right) x-=w
      if (t) ops.push({kind:'text',t,x,y,size,face,color,w})
      return x+w
    }
    function block(t,x,y,size,face,color,width,leading) {
      const rows=wrap(t,width,s=>measure(s,face,size))
      rows.forEach((row,i)=>text(row,x,y+i*leading,size,face,color))
      return y+(rows.length-1)*leading
    }
    rect(0,0,410,84,forest)
    const left=text('Lifny',25,39,33,'serif',ivory)+9
    circle(left+15.18,27.18,13.8,gold,1)
    circle(left+15.18,20.97,2.76,gold)
    for (const [x,y,u,v,X,Y] of [[2,20,20,19,28,41],[3,25,15,24,22,42],[6,33,12,32,15,41],
                                  [42,20,30,19,22,29],[41,26,32,26,25,34],[39,32,31,33,28,40]]) {
      path([[left+x*.69,12+y*.69],[left+(x+2*u)*.23,12+(y+2*v)*.23,
            left+(X+2*u)*.23,12+(Y+2*v)*.23,left+X*.69,12+Y*.69]],gold,1)
    }
    text('My Life with AI',26,65,15,'bold',ivory)
    circle(344,30,13,gold)
    ops.push({kind:'clip'})
    for(let n=0;n<6;n++) path([[186,94+n*6],[253,19+n*8,290,101+n*6,365,49+n*9],
                              [384,36+n*9,405,30+n*8,426,33+n*8]],n?sage:gold,1.05)
    ops.push({kind:'restore'})
    rect(0,84,410,2,gold)
    const heading='My weekly plan'+(count>1?'  ·  '+(index+1)+' of '+count:'')
    const stamp='Week '+d.week+'  /  '+d.date+' 2027'
    const size=Math.min(14,346/((measure(heading,'bold',14)+measure(stamp,'bold',14))/14))
    text(heading,26,114,size)
    text(stamp,384,114,size,'bold',forest,true)
    let y=block(d.title,25,155,31,'serif',forest,359,36)
    y=block(d.profile,26,y+26,16,'sans',ink,358,21)+19
    rect(26,y,358,1,gold)
    text('My approach',26,y+26)
    y=block(d.method,26,y+49,17,'bold',d.ai?plum:forest,358,22)+20
    text('One thing I’ll try',44,y+24)
    const bottom=block(d.step,44,y+56,21,'serif',forest,322,27)+23
    rect(26,y,3,bottom-y,gold)
    text('When',26,bottom+28)
    text('My check-in',214,bottom+28)
    y=block(d.day,26,bottom+51,17,'bold',forest,178,22)+19
    text(d.state,214,bottom+51,17)
    rect(26,y-.4,358,.8,sage)
    text('A question for me',26,y+27)
    y=block(d.question,26,y+55,20,'italic',forest,358,26)
    if (d.review.trim()) {
      text('What changed for me',26,y+33)
      y=block(d.review,26,y+57,16,'sans',ink,358,22)
    }
    y+=22
    rect(26,y-.4,358,.8,sage)
    const linkTop=y+2
    text('Related study',26,y+30)
    const study='Read the study', start=365-measure(study,'bold',15)
    text(study,start,y+30,15)
    line(start,y+33,365,y+33,forest,.9)
    line(372,y+29,382,y+19,forest,1.5)
    line(374,y+19,382,y+19,forest,1.5)
    line(382,y+19,382,y+27,forest,1.5)
    y=block(d.paper,26,y+57,15.5,'sans',ink,358,20)+26
    rect(0,y,410,48,forest)
    text(brand.tagline,26,y+29,16,'italic',ivory)
    text('lifny.com',384,y+29,15,'bold',ivory,true)
    return {ops,height:y+48,linkTop,src:d.src}
  }

  function preview(d,index,count) {
    const page=layout(d,index,count)
    const cv=document.createElement('canvas'),ctx=cv.getContext('2d')
    const scale=Math.min(2.25,15000/page.height)
    cv.width=Math.ceil(410*scale)
    cv.height=Math.ceil(page.height*scale)
    ctx.scale(scale,scale)
    ctx.fillStyle=ivory
    ctx.fillRect(0,0,410,page.height)
    for (const op of page.ops) {
      const {kind,x,y,w,h,color,pts,stroke}=op
      if(kind==='clip'){ctx.save();ctx.beginPath();ctx.rect(190,0,220,84);ctx.clip();continue}
      if(kind==='restore'){ctx.restore();continue}
      ctx.fillStyle=color
      if(kind==='rect') ctx.fillRect(x,y,w,h)
      if(kind==='path'){
        ctx.beginPath()
        ctx.moveTo(...pts[0])
        for(const p of pts.slice(1)) p.length===2?ctx.lineTo(...p):ctx.bezierCurveTo(...p)
        if(stroke){ctx.strokeStyle=color;ctx.lineWidth=stroke;ctx.stroke()}else ctx.fill()
      }
      if(kind==='text'){
        setFont(ctx,op.face,op.size)
        ctx.fillText(op.t,x,y,w+.5)
      }
    }
    cv.setAttribute('role','img')
    cv.setAttribute('aria-label',page.ops.filter(o=>o.kind==='text').map(o=>o.t).join(' '))
    return {...page,cv}
  }

  // One subset per face per file, even for a full year. User strings only enter
  // PDF text as hex glyph IDs or UTF-16 ActualText, never as PDF operators.
  function pdf(items) {
    const enc=new TextEncoder(), parts=[], offsets=[0]
    let length=0
    function push(value) {
      const b=typeof value==='string'?enc.encode(value):value
      parts.push(b)
      length+=b.length
    }
    function reserve(){return offsets.push(null)-1}
    function obj(id,body,stream) {
      offsets[id]=length
      push(id+' 0 obj\n')
      if (stream) {
        push('<< '+body+' /Length '+stream.length+' >>\nstream\n')
        push(stream)
        push('\nendstream')
      } else push('<< '+body+' >>')
      push('\nendobj\n')
      return id
    }
    const hex=n=>n.toString(16).padStart(4,'0')
    const utf=t=>t.split('').map(c=>hex(c.charCodeAt(0))).join('')
    const rgb=c=>c.slice(1).match(/../g).map(h=>(parseInt(h,16)/255).toFixed(6)).join(' ')
    const pt=v=>Number(v.toFixed(3))
    push('%PDF-1.7\n%Lifny\n')
    const catalog=reserve(),pages=reserve(),ids=items.map(()=>reserve())
    obj(catalog,'/Type /Catalog /Pages '+pages+' 0 R /Lang (en)')
    obj(pages,'/Type /Pages /Count '+ids.length+' /Kids ['+ids.map(x=>x+' 0 R').join(' ')+']')
    let fonts='/F '+obj(reserve(),'/Type /Font /Subtype /Type1 /BaseFont /Helvetica')+' 0 R'
    for(const [key,f] of Object.entries(window.lifnyPlanType||{})){
      const fontData=bytes(f.data)
      const file=obj(reserve(),'/Length1 '+fontData.length,fontData)
      const common='/BaseFont /'+f.name
      const desc=obj(reserve(),'/Type /FontDescriptor /FontName /'+f.name+
        ' /Flags '+({serif:34,italic:98,sans:32,bold:32}[key])+' /FontBBox ['+f.box.join(' ')+'] /ItalicAngle '+f.angle+
        ' /Ascent '+f.ascent+' /Descent '+f.descent+' /CapHeight '+f.cap+' /StemV 85 /FontFile2 '+file+' 0 R')
      const table=new Map(), widths=[]
      for(const [ch,[gid,w]] of Object.entries(f.glyphs)){
        if(!table.has(gid))table.set(gid,'<'+hex(gid)+'> <'+utf(ch)+'>')
        widths[gid]=w
      }
      const rows=Array.from(table.values())
      let map='/CIDInit /ProcSet findresource begin\n12 dict begin\nbegincmap\n'+
        '/CIDSystemInfo << /Registry (Adobe) /Ordering (UCS) /Supplement 0 >> def\n'+
        '/CMapName /'+f.name+'UCS def\n/CMapType 2 def\n1 begincodespacerange\n<0000> <FFFF>\nendcodespacerange\n'
      for(let i=0;i<rows.length;i+=100){
        const group=rows.slice(i,i+100)
        map+=group.length+' beginbfchar\n'+group.join('\n')+'\nendbfchar\n'
      }
      const unicode=obj(reserve(),'',enc.encode(map+'endcmap\nCMapName currentdict /CMap defineresource pop\nend\nend'))
      const cid=obj(reserve(),'/Type /Font /Subtype /CIDFontType2 '+common+
        ' /CIDSystemInfo << /Registry (Adobe) /Ordering (Identity) /Supplement 0 >> /CIDToGIDMap /Identity /FontDescriptor '+
        desc+' 0 R /W [0 ['+Array.from(widths,w=>w||0).join(' ')+']]')
      const ref=obj(reserve(),'/Type /Font /Subtype /Type0 '+common+' /Encoding /Identity-H /DescendantFonts ['+
        cid+' 0 R] /ToUnicode '+unicode+' 0 R')
      fonts+=' /'+key+' '+ref+' 0 R'
    }
    items.forEach((item,i)=>{
      const {ops,height,linkTop,src}=layout(item,i,items.length)
      let command='q 1 0 0 -1 0 '+height+' cm\n'+rgb(ivory)+' rg 0 0 410 '+height+' re f\n'
      const images=[]
      // Let the device shape out-of-subset scripts and emoji. Only that line
      // becomes an image, with searchable Unicode text retained behind it.
      function nativeLine(op){
        const {x,y,size,face,t,w,color}=op
        const cv=document.createElement('canvas'), ctx=cv.getContext('2d')
        const h=Math.ceil(size*1.4), top=y-size, width=Math.ceil(w+3)
        cv.width=width*3;cv.height=h*3;ctx.scale(3,3)
        ctx.fillStyle=color===ivory?forest:ivory
        ctx.fillRect(0,0,width,h)
        ctx.fillStyle=color
        setFont(ctx,face,size)
        ctx.fillText(t,1,size)
        const img=obj(reserve(),'/Type /XObject /Subtype /Image /Width '+cv.width+' /Height '+cv.height+
          ' /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode',bytes(cv.toDataURL('image/jpeg',.96).split(',')[1]))
        cv.width=cv.height=0
        const name='/Im'+img
        images.push(name+' '+img+' 0 R')
        return 'q '+width+' 0 0 -'+h+' '+pt(x-1)+' '+(top+h)+' cm '+name+' Do Q\n'+
          '/Span << /ActualText <feff'+utf(t)+'> >> BDC BT /F '+size+' Tf 3 Tr '+pt(2*w/size)+' 0 0 -1 '+
          pt(x)+' '+y+' Tm (x) Tj 0 Tr ET EMC\n'
      }
      for(const op of ops){
        const {kind,x,y,w,h,color,stroke,pts,face,t,size}=op
        if(kind==='clip')command+='q 190 0 220 84 re W n\n'
        if(kind==='restore')command+='Q\n'
        if(kind==='rect')command+=rgb(color)+' rg '+[x,y,w,h].join(' ')+' re f\n'
        if(kind==='path'){
          command+=rgb(color)+(stroke?' RG '+stroke+' w ':' rg ')
          command+=pts.map((p,j)=>p.map(pt).join(' ')+(!j?' m':p.length===2?' l':' c')).join(' ')+(stroke?' S\n':' f\n')
        }
        if(kind==='text'){
          const font=window.lifnyPlanType?.[face]
          if (!encoded(font,t)) {command+=nativeLine(op);continue}
          const codes=Array.from(t,c=>hex(font.glyphs[c][0])).join('')
          command+=rgb(color)+' rg BT /'+face+' '+pt(size)+' Tf 1 0 0 -1 '+pt(x)+' '+y+' Tm <'+codes+'> Tj ET\n'
        }
      }
      const contents=obj(reserve(),'',enc.encode(command+'Q\n'))
      const link=obj(reserve(),'/Type /Annot /Subtype /Link /Rect [26 50 385 '+(height-linkTop)+
        '] /Border [0 0 0] /A << /S /URI /URI ('+src.replace(/[()\\]/g,'\\$&')+') >>')
      obj(ids[i],'/Type /Page /Parent '+pages+' 0 R /MediaBox [0 0 410 '+height+
        '] /Resources << /Font << '+fonts+' >> /XObject << '+images.join(' ')+' >> >> /Contents '+contents+' 0 R /Annots ['+link+' 0 R]')
    })
    const start=length
    push('xref\n0 '+offsets.length+'\n0000000000 65535 f \n')
    for(const n of offsets.slice(1)) push(String(n).padStart(10,'0')+' 00000 n \n')
    push('trailer\n<< /Root '+catalog+' 0 R /Size '+offsets.length+' >>\nstartxref\n'+start+'\n%%EOF\n')
    return new Blob(parts,{type:'application/pdf'})
  }
  return {prepare,preview,pdf}
})()
