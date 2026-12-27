/** Bounded concurrency for the local KB. Only identical in-flight questions
 * share work, never cached chat. An outage cannot become an optimization signal. */
export function protectKnowledge(request,{now=Date.now,limit=3,trip=3,pauseMs=30000}={}){
  const active=new Map();
  let failures=0,openUntil=0,probe=false;
  const reject=code=>Promise.reject(Object.assign(Error(code),{name:code}));
  async function execute(q,options){
    const key=JSON.stringify([q,options?.timeout]);
    if(active.has(key))return active.get(key);
    if(active.size>=limit)return reject('KnowledgeBusy');
    if(now()<openUntil||probe)return reject('KnowledgeUnavailable');
    if(openUntil)probe=true;
    const work=Promise.resolve().then(()=>request(q,options))
      .then(hit=>{
        if(!hit||typeof hit.related!=='boolean')throw Error('kb_shape');
        failures=0;openUntil=0;
        return hit;
      }).catch(err=>{
        if(++failures>=trip)openUntil=now()+pauseMs;
        throw err;
      }).finally(()=>{active.delete(key);probe=false});
    active.set(key,work);return work;
  }
  return {execute,status:()=>({running:active.size,failures,unavailable:openUntil>now(),probe})};
}
