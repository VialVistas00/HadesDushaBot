"""Run the same labels on English-code prompts, never print or dispatch model text."""
import argparse
import json
import time
from pathlib import Path
import dusa_query as dq
import dusa_select as selector

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--run',action='store_true')
    p.add_argument('--model',default='D:/models/Qwen2.5-7B-Instruct')
    p.add_argument('--cases',default='v314-selector-heldout.json')
    args=p.parse_args()
    tests=json.loads(Path(__file__).with_name(args.cases).read_text(encoding='utf-8-sig'))
    jobs=[]
    for i,item in enumerate(tests):
        q=item['q']
        scope=dq.scope_for(q)
        option=selector.option(q,scope)
        if option:
            jobs.append((i,q,scope,option))
    print('candidate coverage',len(jobs),'answerable',sum(bool(tests[i]['expect']) for i,*_ in jobs),flush=True)
    if not args.run:return
    import os,psutil
    os.environ.update(CUDA_VISIBLE_DEVICES='-1',HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',
                      HF_HUB_DISABLE_PROGRESS_BARS='1',TOKENIZERS_PARALLELISM='false')
    if os.name=='nt':psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
    if psutil.virtual_memory().available < 28*1024**3:raise SystemExit('memory unavailable')
    import torch
    from transformers import AutoModelForCausalLM,AutoTokenizer
    torch.set_num_threads(4)
    t=AutoTokenizer.from_pretrained(args.model,padding_side='left',local_files_only=True)
    m=AutoModelForCausalLM.from_pretrained(args.model,local_files_only=True,dtype=torch.bfloat16).eval()
    start=time.monotonic()
    responses={}
    for at in range(0,len(jobs),5):
        batch=jobs[at:at+5]
        prompts=[t.apply_chat_template([dict(role='system',content=selector.SELECT),
                 dict(role='user',content=selector.payload(q,choice))],tokenize=False,add_generation_prompt=True)
                 for i,q,scope,choice in batch]
        x=t(prompts,return_tensors='pt',padding=True)
        with torch.inference_mode():
            y=m.generate(**x,max_new_tokens=4,do_sample=False,repetition_penalty=1.05,
                         pad_token_id=t.eos_token_id,use_cache=True)
        for (i,q,scope,choice),line in zip(batch,y):
            label=t.decode(line[x.input_ids.shape[1]:],skip_special_tokens=True).strip()
            hit=selector.render(scope,choice,label)
            responses[i]=[label if label in ('M','P','X') else '?',hit['answer'] if hit else '']
    misses=[];false_hits=[]
    for i,test in enumerate(tests):
        label,ans=responses.get(i,['-', ''])
        if test['expect'] and test['expect'] not in ans:misses.append([i,label])
        if not test['expect'] and ans:false_hits.append([i,label])
    print(json.dumps({'n':len(tests),'seconds':round(time.monotonic()-start,1),'missed':misses,
                      'unsupported':false_hits,'labels':{str(i):value[0] for i,value in responses.items()}}))

if __name__=='__main__':main()
