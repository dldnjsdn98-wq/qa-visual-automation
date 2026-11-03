// Bounded ordinary saved-artifact reads. Does not qualify Windows race/ACL safety.
import fs from 'node:fs';
import {requireThat as check} from './model.mjs';
export function readBounded(file,limit) {
  const leaf=fs.lstatSync(file);check(leaf.isFile()&&!leaf.isSymbolicLink()&&leaf.size<=limit,'BOUNDED_READ_LEAF');
  const fd=fs.openSync(file,'r');
  try{
    const before=fs.fstatSync(fd);check(before.isFile()&&before.size<=limit,'BOUNDED_READ_SIZE');
    const allowed=Math.min(limit,before.size+1),buffer=Buffer.alloc(allowed);let offset=0;
    while(offset<allowed){const count=fs.readSync(fd,buffer,offset,allowed-offset,null);if(count===0)break;offset+=count;}
    const after=fs.fstatSync(fd);check(offset===before.size&&before.size===after.size&&before.dev===after.dev&&before.ino===after.ino,'BOUNDED_READ_MUTATION');
    return buffer.subarray(0,offset);
  }finally{fs.closeSync(fd);}
}
