"""Offline prompt and retrieval replay with the VM's installed base model.

Use an isolated working directory and preinstalled weights. No QQ client,
HTTP endpoint, training, downloaded code or adapter is loaded by this probe.
"""
import argparse
import json
import os
from pathlib import Path
import time

os.environ.update(CUDA_VISIBLE_DEVICES='-1', HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1',
                  HF_HUB_DISABLE_PROGRESS_BARS='1', TOKENIZERS_PARALLELISM='false')
CASES = [
    '杖3怎么玩（详细点）', '视频中盾3怎么玩', '战冲的数值', '如何解锁与哈迪斯的好感度锁',
    '二代战神蓄力法阵的数值', '一代弓四怎么配祝福', '炬1的技能干嘛的',
    '二代女巫之杖摩墨斯形态 杖3怎么玩', '哈1矛4怎么解锁', '二代火山打击消耗多少魔力',
    '一代神圣冲刺反弹几秒', '盾3雷特配静电释放要注意什么',
    '请问酒神的欢庆迷雾能持续多久', '二代杖3 摩墨斯形态 怎么玩', '一代海潮冲刺能把怪推开吗',
    '哈二战衣4怎么搭配', '地表提丰怎么打', '一代盾3和弓四怎么选',
    '扎格列欧斯是谁', '如何解锁对哈迪斯使用伴偶'
]

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--model', default='D:/models/Qwen2.5-7B-Instruct')
    parser.add_argument('--count', type=int, default=12)
    parser.add_argument('--batch', type=int, default=3)
    parser.add_argument('--full',action='store_true')
    parser.add_argument('--start',type=int,default=0)
    args=parser.parse_args()
    import psutil
    process=psutil.Process()
    if os.name=='nt':process.nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
    if psutil.virtual_memory().available<28*1024**3:raise SystemExit('insufficient free RAM')
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    import dusa_fallback as f
    torch.set_num_threads(4)
    tokenizer=AutoTokenizer.from_pretrained(args.model,local_files_only=True,padding_side='left')
    model=AutoModelForCausalLM.from_pretrained(args.model,dtype=torch.bfloat16,local_files_only=True).eval()
    @torch.inference_mode()
    def complete_batch(sys, texts, limit):
        prompts=[tokenizer.apply_chat_template([dict(role='system',content=sys),dict(role='user',content=s)],
                    tokenize=False,add_generation_prompt=True) for s in texts]
        ids=tokenizer(prompts,return_tensors='pt',padding=True)
        result=model.generate(**ids,max_new_tokens=limit,do_sample=False,repetition_penalty=1.05,
                              pad_token_id=tokenizer.eos_token_id,use_cache=True)
        return [tokenizer.decode(row[ids.input_ids.shape[1]:],skip_special_tokens=True).strip() for row in result]
    start=time.monotonic()
    items=CASES[args.start:args.start+args.count]
    for i in range(0,len(items),args.batch):
        chunk=items[i:i+args.batch]
        rewrites=complete_batch(f.REWRITE,[json.dumps(q,ensure_ascii=False) for q in chunk],56)
        for q,raw in zip(chunk,rewrites):
            report={'q':q,'rewrite':raw}
            def complete(sys,query,limit):
                if sys==f.REWRITE:return raw
                if sys in (f.WRITE,f.COACH):
                    report['facts']=json.loads(query).get('资料','')[:200]
                    if not args.full:raise StopIteration
                return complete_batch(sys,[query],limit)[0]
            try:
                resolved=f.resolve(q,complete,lambda _:('',0))
                report.update(answer=resolved['answer'],mode=resolved['retrieval'])
            except StopIteration:pass
            report['elapsed_s']=round(time.monotonic()-start,1)
            print(json.dumps(report,ensure_ascii=False),flush=True)
if __name__=='__main__':main()
