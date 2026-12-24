const s=require('fs').readFileSync(0,'utf8').replace(/\n$/,'').split('\n');
for(const t of s){let b=0;const n=t.length,d=new Int32Array(2*n+1);let c=0,r=0;
for(let i=0;i<2*n+1;i++){const m=2*c-i;d[i]=i<r?Math.min(r-i,d[m]):0;
while(i-d[i]-1>=0&&i+d[i]+1<2*n+1&&((i-d[i]-1)%2===0||t[(i-d[i]-2)/2]===t[(i+d[i])/2]))d[i]++;
if(i+d[i]>r){c=i;r=i+d[i]}if(d[i]>b)b=d[i]}console.log(b)}
