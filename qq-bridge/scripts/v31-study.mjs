// Local-only CLI. The seed option writes to a separate offline state directory.
import fs from 'node:fs';
import path from 'node:path';
import {createStudy} from '../src/v31-study.js';
import {loadEvidence} from '../src/v3-evidence.js';
import {loadRuns} from '../src/hades-runs.js';
import {revisedGuide} from '../src/v31-editions.js';
import assert from 'node:assert/strict';
const [mode,state,cardDir,manifestDir,out]=process.argv.slice(2);
if(!state||!['status','check','seed'].includes(mode))throw Error('usage: status|check|seed state [cards manifestDir output]');
const read=f=>JSON.parse(fs.readFileSync(f,'utf8').replace(/^\uFEFF/,''));
const group=String(read(path.join(state,'hades-group.json'))),root=path.join(state,'brain-v2');
if(!/^\d+$/.test(group))throw Error('bad group');
const file='study-progress-'+group+'.json';
const runs=loadRuns(root,group);
const guides=read(path.join(root,'guides-'+group+'.json'));
const sequel=runs.filter(r=>r.game===2);
const stats={runs:runs.length,enriched:runs.filter(x=>x.iconFields?.length).length,
  sequel:{runs:sequel.length,enriched:sequel.filter(r=>r.iconFields?.length).length,
    weapons:sequel.filter(r=>r.iconFields?.includes('weapon')).length,arcana:sequel.filter(r=>r.arcana).length,
    boonRuns:sequel.filter(r=>r.iconBoons).length,extraLabels:sequel.reduce((n,r)=>n+(r.iconBoons?.split('、').length||0),0)},
  newPacts:runs.filter(x=>x.iconFields?.includes('pact')).length,newMirrors:runs.filter(x=>x.iconFields?.includes('mirror')).length,
  boonRuns:runs.filter(x=>!!x.iconBoons).length,boonLabels:runs.reduce((a,x)=>a+(x.iconBoons?.split('、').length||0),0),
  revised:guides.filter(x=>revisedGuide(x).corrected).length,archived:guides.filter(x=>x.obsolete).length};
if(mode==='status'){
  const data=read(path.join(root,file));
  const statsFile=path.join(root,'vision-status.json');
  console.log(JSON.stringify({study:{...data.summary,due:data.records.filter(r=>r.due<=Date.now()).length},
    ...stats,vision:fs.existsSync(statsFile)?read(statsFile):null},null,2));
}else{
  const persist=mode==='seed';
  if(persist){
    assert.ok(out&&path.resolve(out)!==path.resolve(root)&&!fs.existsSync(path.join(out,file)));
    fs.mkdirSync(out,{recursive:true});
    fs.copyFileSync(path.join(root,'guides-'+group+'.json'),path.join(out,'guides-'+group+'.json'));
  }
  const proof=loadEvidence(cardDir);
  const study=createStudy({group,root:persist?out:root,cardDir,proof,manifestDir:manifestDir||root,persist});
  const result=await study.run(5000);
  console.log(JSON.stringify({study:result,...stats}));
  assert.equal(result.total,result.passed);
  assert.equal(result.retry,0);
  assert.deepEqual(result.missed,[]);
  assert.ok(result.learned>0);
  study.close();
  if(persist){
    const resumed=createStudy({group,root:out,cardDir,proof,manifestDir:manifestDir||root});
    assert.equal(resumed.status().learned,result.learned);
    const expected=proof.exact('哈1神圣冲刺有什么效果');
    assert.ok(expected?.answer);
    assert.equal(resumed.proof.exact('哈1神圣冲刺是干嘛用的？')?.answer,expected.answer);
    assert.equal(resumed.status().due,0);
    resumed.close();
  }
}
