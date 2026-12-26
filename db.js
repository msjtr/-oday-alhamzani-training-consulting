// الاتصال بقاعدة البيانات. المفتاح التالي عام ومخصص للمتصفح، والحماية في صلاحيات الجداول.
const DB_URL='https://akdiuiwzexhhqfdzihji.supabase.co',DB_KEY='sb_publishable_o9AglrN-dDm5qpPwM_d21A_UeJnOMp8',SK='adi-session';
const store=k=>{try{return k?localStorage:sessionStorage}catch(e){return null}};
let ses=null,keepIn=true,refP=null;
for(const l of[true,false]){try{const v=JSON.parse(store(l)?.getItem(SK)||'null');if(v){ses=v;keepIn=l;break}}catch(e){}}
const saveSes=s=>{ses=s;try{store(true)?.removeItem(SK);store(false)?.removeItem(SK);if(s)store(keepIn)?.setItem(SK,JSON.stringify(s))}catch(e){}};
async function raw(path,{method='GET',body,headers={},token,blob}={}){
  const h={apikey:DB_KEY,...headers};if(token)h.Authorization='Bearer '+token;let b=body;
  if(body!==undefined&&!(body instanceof Blob)){h['Content-Type']='application/json';b=JSON.stringify(body)}
  const r=await fetch(DB_URL+path,{method,headers:h,body:b,cache:'no-store'});
  if(r.ok&&blob)return r.blob();
  const t=await r.text();let d=null;try{d=t?JSON.parse(t):null}catch(e){}
  if(!r.ok)throw Object.assign(new Error(d?.msg||d?.message||'HTTP '+r.status),{status:r.status,code:d?.error_code||d?.code||''});
  return d}
const adopt=d=>saveSes({a:d.access_token,r:d.refresh_token,x:Date.now()+(+d.expires_in||3600)*1000,id:d.user?.id||JSON.parse(atob(d.access_token.split('.')[1].replace(/-/g,'+').replace(/_/g,'/'))).sub});
async function tok(){if(!ses)return null;if(ses.x-Date.now()>60000)return ses.a;
  refP??=raw('/auth/v1/token?grant_type=refresh_token',{method:'POST',body:{refresh_token:ses.r}}).then(adopt).catch(e=>{if(e.status>=400&&e.status<500)saveSes(null);throw e}).finally(()=>refP=null);
  await refP;return ses.a}
// عدّاد الحفظ: يمنع قراءة قديمة من أن تغطي تعديلًا أحدث منها
let WR=0;
const rest=async(path,o={})=>{const w=o.method&&!path.startsWith('rpc/');if(w)WR++;try{return await raw('/rest/v1/'+path,{...o,token:await tok()})}finally{if(w)WR++}};
const DB={
  has:()=>!!ses,uid:()=>ses?.id,
  get:q=>rest(q),add:(t,row,back)=>rest(t,{method:'POST',body:row,headers:{Prefer:back?'return=representation':'return=minimal'}}),
  put:(t,row,key)=>rest(t+'?on_conflict='+key,{method:'POST',body:row,headers:{Prefer:'resolution=merge-duplicates,return=minimal'}}),set:(q,row)=>rest(q,{method:'PATCH',body:row,headers:{Prefer:'return=minimal'}}),del:q=>rest(q,{method:'DELETE',headers:{Prefer:'return=minimal'}}),
  rpc:(f,a={})=>rest('rpc/'+f,{method:'POST',body:a}),
  async login(email,password,remember){keepIn=remember;adopt(await raw('/auth/v1/token?grant_type=password',{method:'POST',body:{email,password}}))},
  async signup(email,password,data){const d=await raw('/auth/v1/signup',{method:'POST',body:{email,password,data}});if(d?.access_token){keepIn=true;adopt(d);return true}return false},
  recover:email=>raw('/auth/v1/recover?redirect_to='+encodeURIComponent(location.origin+location.pathname),{method:'POST',body:{email}}),
  adoptHash(p){keepIn=false;adopt({access_token:p.get('access_token'),refresh_token:p.get('refresh_token'),expires_in:p.get('expires_in')})},
  password:async password=>raw('/auth/v1/user',{method:'PUT',body:{password},token:await tok()}),
  async logout(){try{await raw('/auth/v1/logout',{method:'POST',token:await tok()})}catch(e){}saveSes(null)},
  async upload(bucket,path,file){await raw(`/storage/v1/object/${bucket}/${path}`,{method:'POST',body:file,headers:{'Content-Type':file.type||'application/octet-stream','x-upsert':'true','cache-control':'max-age=31536000'},token:await tok()});return`${DB_URL}/storage/v1/object/public/${bucket}/${path}`},
  // رفع مع نسبة التقدم وإمكانية الإلغاء
  async send(bucket,path,file,on,ctl){const t=await tok();return new Promise((ok,no)=>{const x=new XMLHttpRequest();if(ctl)ctl.stop=()=>x.abort();x.open('POST',`${DB_URL}/storage/v1/object/${bucket}/${path}`);for(const [k,v] of Object.entries({apikey:DB_KEY,Authorization:'Bearer '+t,'Content-Type':file.type||'application/octet-stream','x-upsert':'true','cache-control':'max-age=31536000'}))x.setRequestHeader(k,v);x.upload.onprogress=e=>e.lengthComputable&&on?.(e.loaded/e.total);x.onload=()=>x.status<300?ok(`${DB_URL}/storage/v1/object/public/${bucket}/${path}`):no(Object.assign(new Error('HTTP '+x.status),{status:x.status}));x.onerror=()=>no(new Error('net'));x.onabort=()=>no(Object.assign(new Error('stop'),{code:'stop'}));x.send(file)})},
  file:async(bucket,path)=>raw(`/storage/v1/object/authenticated/${bucket}/${path}`,{token:await tok(),blob:true}),
  unfile:async(bucket,path)=>raw(`/storage/v1/object/${bucket}/${path}`,{method:'DELETE',token:await tok()})};
