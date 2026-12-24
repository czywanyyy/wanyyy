a=require('fs').readFileSync(0,'utf8').replace(/\n$/,'').split('\n');a.sort((x,y)=>(x.split('\t')[1]||'').localeCompare(y.split('\t')[1]||'',0,{numeric:1}));console.log(a.join('\n'))
