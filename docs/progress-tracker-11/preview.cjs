// Only this owned local HTML is served. No repository traversal or product API.
'use strict';
const http=require('node:http');
const fs=require('node:fs');
const path=require('node:path');
const server=http.createServer((req,res)=>{
  if(req.method!=='GET'||!['/','/index.html'].includes(req.url)){
    res.writeHead(404,{'Content-Type':'text/plain;charset=utf-8'});res.end('Not found');return;
  }
  res.writeHead(200,{'Content-Type':'text/html;charset=utf-8','Cache-Control':'no-store','X-Content-Type-Options':'nosniff'});
  res.end(fs.readFileSync(path.join(__dirname,'index.html')));
});
server.listen(8761,'127.0.0.1',()=>console.log('Local: http://127.0.0.1:8761/'));
process.on('SIGINT',()=>server.close(()=>process.exit(0)));
