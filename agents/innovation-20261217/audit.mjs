import {readFileSync} from 'node:fs'
function audit(rows) {
    if(rows.length!==14 || new Set(rows.map(r=>r.task)).size!==14)throw Error('tasks')
    let base=0,sel=0,pilot=0,wins=0,lost=0,hits=0,other=0
    const sum=a=>a.reduce((n,x)=>n+x.work,0)
    for(const r of rows){
        const p=Object.values(r.pilot).flat()
        const ps=new Set(p.map(x=>x.seed))
        if(sum(p)!==r.pilot_work || r.baseline.length!==64 || r.selected.length!==64 ||
           new Set(r.baseline.map(x=>x.seed)).size!==64)throw Error('shape or cost')
        for(let i=0;i<64;i++){
            const a=r.baseline[i],b=r.selected[i]
            if(a.seed!==b.seed || ps.has(a.seed))throw Error('seed')
            hits+=Number(a.success)
            other+=Number(b.success)
            wins+=Number(b.success&&!a.success)
            lost+=Number(a.success&&!b.success)
        }
        base+=sum(r.baseline)
        sel+=sum(r.selected)
        pilot+=sum(p)
    }
    return {base,sel,pilot,hits,other,wins,lost,extraPct:100*(sel/base-1),allExtraPct:100*((sel+pilot)/base-1)}
}
console.log(JSON.stringify(audit(readFileSync(process.argv[2],'utf8').trim().split('\n').map(JSON.parse)),null,2))
