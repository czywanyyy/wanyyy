import * as fs from 'fs';
const f=fs.readdirSync('/input')[0];
const rows=fs.readFileSync('/input/'+f,'utf8').split('\n');rows.pop();
const key=(r:string)=>(r.split('\t')[1]??'');
function cmp(a:string,b:string){let i=0,j=0;while(i<a.length&&j<b.length){const da=/\d/.test(a[i]),db=/\d/.test(b[j]);if(da&&db){let x='',y='';while(i<a.length&&/\d/.test(a[i]))x+=a[i++];while(j<b.length&&/\d/.test(b[j]))y+=b[j++];x=x.replace(/^0+/,'');y=y.replace(/^0+/,'');if(x.length!==y.length)return x.length-y.length;if(x!==y)return x<y?-1:1;}else{if(a[i]!==b[j])return a.charCodeAt(i)-b.charCodeAt(j);i++;j++;}}return (a.length-i)-(b.length-j);}
rows.sort((x,y)=>cmp(key(x),key(y)));
fs.mkdirSync('/output',{recursive:true});
fs.writeFileSync('/output/'+f.replace(/\.in$/,'.out'),rows.join('\n')+'\n');
