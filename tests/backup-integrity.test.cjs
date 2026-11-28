const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const html=fs.readFileSync(path.join(__dirname,'../app/src/main/assets/index.html'),'utf8');

test('backup metadata reports the built app version',()=>{
 assert.match(html,/appVersion:'3\.8\.20'/);
});

test('backup restore validates and initializes questions, accounts, and teacher payments',()=>{
 assert.match(html,/optionalArrays=\[[^\]]*questions[^\]]*accounts[^\]]*teacherPayments/);
 assert.match(html,/questions:\[\],accounts:\[\],teacherPayments:\[\]/);
 assert.match(html,/data\.settings!==undefined/);
 assert.match(html,/data\.classWhatsAppGroups!==undefined/);
});
