// Frontend OAuth only; token remains in memory. No secrets or refresh tokens in this repository.
const API='https://www.googleapis.com/drive/v3',UPLOAD='https://www.googleapis.com/upload/drive/v3';
const SCOPE='https://www.googleapis.com/auth/drive.file';
export class DriveSync{
 constructor({device,clientId,onStatus,onConnectionChange,readSnapshot,mergeSnapshot,getGeneration}){Object.assign(this,{device,clientId,onStatus,onConnectionChange,readSnapshot,mergeSnapshot,getGeneration});this.token=null;this.expires=0;this.busy=false;this.fileCache=new Map();this.folder=null;this.connected=false;this.authorizing=false;this.timer=null;this.loadPromise=null}
 ready(){return !!this.token&&Date.now()<this.expires-30000}
 async prepare(){if(globalThis.google?.accounts?.oauth2)return;if(this.loadPromise)return this.loadPromise;this.loadPromise=new Promise((res,rej)=>{const s=document.createElement('script');s.src='https://accounts.google.com/gsi/client';s.async=true;s.onload=res;s.onerror=()=>rej(Error('Could not load Google authorization'));document.head.append(s)}).catch(e=>{this.loadPromise=null;throw e});return this.loadPromise}
 async restore(){await this.prepare();this.connect({prompt:''})}
 connect({prompt='select_account'}={}){if(!this.clientId||!this.clientId.endsWith('.apps.googleusercontent.com'))throw Error('Google Drive OAuth is not configured');if(!globalThis.google?.accounts?.oauth2)throw Error('Google authorization not loaded. Open the Drive panel again.');if(this.authorizing)return;this.authorizing=true;const c=google.accounts.oauth2.initTokenClient({client_id:this.clientId,scope:SCOPE,callback:async r=>{this.authorizing=false;if(r.error||!r.access_token){this.token=null;this.connected=false;this.onStatus('Reconnect Drive');return}this.token=r.access_token;this.expires=Date.now()+Number(r.expires_in||3600)*1000;this.connected=true;this.folder=null;this.fileCache.clear();this.onConnectionChange?.(true);await this.sync();clearInterval(this.timer);this.timer=setInterval(()=>{if(document.hidden)return;if(this.ready())this.sync();else if(this.connected&&!this.authorizing)this.connect({prompt:''})},10000)},error_callback:()=>{this.authorizing=false;this.token=null;this.connected=false;this.onStatus('Reconnect Drive')}});try{c.requestAccessToken({prompt})}catch(e){this.authorizing=false;throw e}}
 disconnect(){this.token=null;this.connected=false;this.authorizing=false;this.folder=null;this.fileCache.clear();clearInterval(this.timer);this.onConnectionChange?.(false);this.onStatus('Connect Drive')}
 async req(url,options={}){if(!this.ready())throw Error('Reconnect Drive');const r=await fetch(url,{...options,headers:{Authorization:`Bearer ${this.token}`,...options.headers}});if(r.status===401){this.token=null;throw Error('Reconnect Drive')}if(!r.ok)throw Error(`Drive error ${r.status}`);return r.json()}
 async list(q){let files=[],pageToken='';do{const u=new URL(API+'/files');u.search=new URLSearchParams({q,fields:'nextPageToken,files(id,name,modifiedTime,appProperties,size)',pageSize:'1000',...(pageToken?{pageToken}:{})});let d=await this.req(u);files.push(...(d.files||[]));pageToken=d.nextPageToken||''}while(pageToken);return files}
 async findFolder(){if(this.folder)return this.folder;let fs=await this.list("trashed = false and mimeType = 'application/vnd.google-apps.folder' and appProperties has { key='margin' and value='v3' }");if(fs.length){fs.sort((a,b)=>a.id.localeCompare(b.id));this.folder=fs[0].id;return this.folder}let f=await this.req(API+'/files?fields=id',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name:'Margin Study Notebook',mimeType:'application/vnd.google-apps.folder',appProperties:{margin:'v3'}})});return this.folder=f.id}
 async upload(snapshot,folder,name,kind,existing,props={}){
  const meta={name,mimeType:'application/json',appProperties:{margin:'v3',kind,device:this.device,...props}};if(!existing)meta.parents=[folder];
  const url=UPLOAD+'/files'+(existing?'/'+encodeURIComponent(existing):'');const method=existing?'PATCH':'POST';const json=JSON.stringify(snapshot),data=new Blob([json],{type:'application/json'});
  if(data.size>4*1024*1024){
   const headers={Authorization:`Bearer ${this.token}`,'Content-Type':'application/json; charset=UTF-8','X-Upload-Content-Type':'application/json','X-Upload-Content-Length':String(data.size)};
   const begin=await fetch(url+'?uploadType=resumable&fields=id,modifiedTime',{method,headers,body:JSON.stringify(meta)});
   if(begin.status===401){this.token=null;throw Error('Reconnect Drive')}if(!begin.ok)throw Error(`Drive upload setup ${begin.status}`);
   const location=begin.headers.get('Location');if(!location)throw Error('Drive upload session location unavailable');
   // One complete upload to a resumable session. A failed request is retried by the next sync.
   const response=await fetch(location,{method:'PUT',headers:{Authorization:`Bearer ${this.token}`,'Content-Type':'application/json'},body:data});
   if(response.status===401){this.token=null;throw Error('Reconnect Drive')}if(!response.ok)throw Error(`Drive upload ${response.status}`);return response.json();
  }
  const boundary='margin_'+crypto.randomUUID();const body=new Blob([`--${boundary}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n`,JSON.stringify(meta),`\r\n--${boundary}\r\nContent-Type: application/json\r\n\r\n`,data,`\r\n--${boundary}--\r\n`]);
  return this.req(url+'?uploadType=multipart&fields=id,modifiedTime',{method,headers:{'Content-Type':`multipart/related; boundary=${boundary}`},body});
 }
 async sync({archive=false}={}){if(this.busy)return;if(!this.ready()){if(this.connected)this.onStatus('Reconnect Drive');return}if(!navigator.onLine){this.onStatus('Offline · local only');return}this.busy=true;this.onStatus('Syncing…');try{
   const folder=await this.findFolder();
   const files=await this.list("trashed = false and appProperties has { key='margin' and value='v3' } and (appProperties has { key='kind' and value='page' } or appProperties has { key='kind' and value='conflict' } or appProperties has { key='kind' and value='rolling' })");
   for(const f of files){if(this.fileCache.get(f.id)===f.modifiedTime)continue;const data=await this.req(API+'/files/'+encodeURIComponent(f.id)+'?alt=media');await this.mergeSnapshot(data);this.fileCache.set(f.id,f.modifiedTime)}
   const snap=await this.readSnapshot();const shell={format:'margin-v3',version:3,createdAt:snap.createdAt,device:this.device,pages:[],conflicts:[]};
   const versions=new Set(files.filter(f=>f.appProperties?.kind==='page').map(f=>f.appProperties.page+':'+f.appProperties.rev));
   const own=new Map(files.filter(f=>f.appProperties?.kind==='page'&&f.appProperties?.device===this.device).map(f=>[f.appProperties.page,f]));
   const recovery=new Set(files.filter(f=>f.appProperties?.kind==='conflict').map(f=>f.appProperties.recovery));
   // Upload recovery versions BEFORE changing any device's rolling page file.
   for(const c of snap.conflicts){if(recovery.has(c.key))continue;const f=await this.upload({...shell,conflicts:[c]},folder,`recovery-${c.id.replace(':','-')}-${c.data.rev}.json`,'conflict',null,{recovery:c.key});this.fileCache.set(f.id,f.modifiedTime);recovery.add(c.key)}
   for(const p of snap.pages){if(versions.has(p.id+':'+p.data.rev))continue;const old=own.get(p.id),f=await this.upload({...shell,pages:[p]},folder,`page-${p.id.replace(':','-')}-${this.device}.json`,'page',old?.id,{page:p.id,rev:p.data.rev});this.fileCache.set(f.id,f.modifiedTime);versions.add(p.id+':'+p.data.rev)}
   if(archive)await this.upload(snap,folder,`Backup-${new Date().toISOString().replace(/[:.]/g,'-')}.json`,'archive');
   // If the user drew while network calls were running, the next interval syncs the new revision.
   this.onStatus(this.getGeneration?.()!==snap.generation?'Changes pending':'Synced · '+new Date().toLocaleTimeString([], {hour:'2-digit',minute:'2-digit'}));
  }catch(e){console.warn(e);this.onStatus(e.message==='Reconnect Drive'?'Reconnect Drive':'Sync failed · retry')}finally{this.busy=false}}
}
