import test from 'node:test';
import assert from 'node:assert/strict';
import {loadServerState, state} from '../js/api.js';

test('server refresh keeps distinct audit rows and updates stable account identities', async () => {
  let payload={users:[{id:'account',name:'First name'}], auditLog:[{id:1,action:'login'},{id:2,action:'admin.settings'}]};
  globalThis.fetch=async()=>({ok:true,json:async()=>({ok:true,result:payload,csrf:'test-form-token'})});
  await loadServerState();
  const account=state.users[0];
  payload={users:[{id:'account',name:'Updated name'}], auditLog:[{id:3,action:'event.save'},{id:2,action:'admin.settings'},{id:1,action:'login'}]};
  await loadServerState();
  assert.equal(state.users[0],account);
  assert.equal(account.name,'Updated name');
  assert.deepEqual(state.auditLog.map(row=>row.action),['event.save','admin.settings','login']);
  assert.notEqual(state.auditLog[0],state.auditLog[1]);
});

test('unkeyed server rows never alias each other and logout clears private state',async()=>{
  let payload={auditLog:[{action:'login'},{action:'admin.settings'}]};
  globalThis.fetch=async()=>({ok:true,json:async()=>({ok:true,result:payload})});
  await loadServerState();
  payload={auditLog:[{action:'booking.create'},{action:'booking.cancel'}]};
  await loadServerState();
  assert.deepEqual(state.auditLog.map(row=>row.action),['booking.create','booking.cancel']);
  assert.notEqual(state.auditLog[0],state.auditLog[1]);
  payload={currentUserId:null,users:[],auditLog:[],siteSettings:{registrationsOpen:true,notice:''}};
  await loadServerState();
  assert.deepEqual(state.auditLog,[]);
  assert.deepEqual(state.users,[]);
});
