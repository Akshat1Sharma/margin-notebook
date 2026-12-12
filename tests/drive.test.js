import test from 'node:test';
import assert from 'node:assert/strict';
import {DriveSync} from '../src/drive.js';

test('Drive reconnect uses saved authorization and syncs every ten seconds while visible',async t=>{
 const previous={google:globalThis.google,document:globalThis.document,setInterval:globalThis.setInterval,clearInterval:globalThis.clearInterval};
 t.after(()=>{for(const [key,value] of Object.entries(previous)){if(value===undefined)delete globalThis[key];else globalThis[key]=value}});
 let callback,requestOptions,timer,syncs=0;const connections=[],statuses=[];
 globalThis.document={hidden:false};
 globalThis.setInterval=(fn,delay)=>(timer={fn,delay});
 globalThis.clearInterval=id=>{if(timer===id)timer=null};
 globalThis.google={accounts:{oauth2:{initTokenClient:config=>{callback=config.callback;return{requestAccessToken:options=>{requestOptions=options}}}}}};
 const drive=new DriveSync({device:'test',clientId:'test.apps.googleusercontent.com',onStatus:s=>statuses.push(s),onConnectionChange:value=>connections.push(value),readSnapshot:async()=>({}),mergeSnapshot:async()=>{},getGeneration:()=>0});
 drive.sync=async()=>{syncs++};

 drive.connect();
 assert.equal(requestOptions.prompt,'select_account');
 await callback({access_token:'first-token',expires_in:3600});
 assert.equal(drive.ready(),true);
 assert.deepEqual(connections,[true]);
 assert.equal(timer.delay,10000);
 timer.fn();
 assert.equal(syncs,2);
 globalThis.document.hidden=true;
 timer.fn();
 assert.equal(syncs,2);

 globalThis.document.hidden=false;
 await drive.restore();
 assert.equal(requestOptions.prompt,'');
 await callback({access_token:'restored-token',expires_in:3600});
 assert.deepEqual(connections,[true,true]);
 drive.disconnect();
 assert.deepEqual(connections,[true,true,false]);
 assert.equal(timer,null);
 assert.equal(drive.ready(),false);
});

test('failed silent reconnect leaves Drive disconnected and reports recovery',async()=>{
 const previous={google:globalThis.google};
 try{
  let callback;const statuses=[];
  globalThis.google={accounts:{oauth2:{initTokenClient:config=>{callback=config.callback;return{requestAccessToken(){}}}}}};
  const drive=new DriveSync({device:'test',clientId:'test.apps.googleusercontent.com',onStatus:s=>statuses.push(s),readSnapshot:async()=>({}),mergeSnapshot:async()=>{},getGeneration:()=>0});
  drive.connect({prompt:''});
  await callback({error:'interaction_required'});
  assert.equal(drive.connected,false);
  assert.equal(drive.ready(),false);
  assert.deepEqual(statuses,['Reconnect Drive']);
 }finally{
  if(previous.google===undefined)delete globalThis.google;else globalThis.google=previous.google;
 }
});
