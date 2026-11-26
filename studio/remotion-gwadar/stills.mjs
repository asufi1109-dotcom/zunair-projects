import {renderStill, selectComposition, openBrowser} from '@remotion/renderer';
import path from 'path';
const serveUrl=path.resolve('build'); const frames=process.argv.slice(2).map(Number);
const browser=await openBrowser('chrome');
const composition=await selectComposition({serveUrl,id:'Gwadar',puppeteerInstance:browser});
for(const f of frames){await renderStill({composition,serveUrl,frame:f,output:`/tmp/st_${f}.png`,puppeteerInstance:browser});console.log('ok',f);}
await browser.close({silent:true});
