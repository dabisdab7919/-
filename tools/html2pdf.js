// node tools/html2pdf.js <in.html> <out.pdf>   (Playwright: NODE_PATH=$(npm root -g))
const {chromium}=require('playwright');
(async()=>{const [,, inp, out]=process.argv;const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage();
await p.goto('file://'+inp,{waitUntil:'load'});await p.waitForTimeout(1500);
await p.pdf({path:out,width:'1040px',height:'720px',printBackground:true,preferCSSPageSize:true});await b.close()})()
