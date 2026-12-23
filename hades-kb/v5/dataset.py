"""Build grounded samples; group overlapping aliases before splitting."""
import json,hashlib,re,collections
def export(kb,out,records):
    def write(name,rows):
        (out/name).write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows),encoding='utf8')
    # Validate line ranges against the source snapshot, including substitutions.
    cache={}
    for r in records:
        for src in r['sources']:
            f,span=src.rsplit(':',1)
            if f not in cache:cache[f]=(kb/'raw'/f).read_text(encoding='utf-8-sig').splitlines()
            a,b=map(int,span.split('-'))
            assert 1<=a<=b<=len(cache[f]),src
    families={}
    def root(k):
        families.setdefault(k,k)
        if families[k]!=k:families[k]=root(families[k])
        return families[k]
    for r in records:
        k=root(r['id'])
        for x in r['names']+[r['answer']]:
            families[root(x)]=k
    groups=collections.defaultdict(list)
    stems={'relock':'为什么又锁了','bond':'的好感心锁怎么解开','surface':'怎么解除','duo':'双重祝福前置是什么','weapon':'有哪些专属和互斥强化','identity':'指哪个形态','effect':'有什么效果','unlock':'怎么解锁','cost':'需要哪些材料','number':'不同品质的伤害是多少'}
    seen=set()
    for r in records:
        name=r['names'][0]
        topic=r['intent']
        g='一代' if r['game']=='hades1' else '二代'
        suffix=stems[topic]
        if topic=='cost' and g=='一代':suffix='升满总共几滴泰坦之血'
        if topic=='unlock' and r['id']=='WorldUpgradeAltRunDoor':suffix='怎么开启'
        question=g+name+suffix+'？'
        if question in seen:continue
        seen.add(question)
        target=r['answer']
        if topic=='effect' and not name in target:target='「'+name+'」的效果如下。'+target
        if topic=='cost' and g=='一代':
            m=re.search(r'共 (\d+) 滴',target)
            target=name+'升满共需 '+m[1]+' 滴泰坦之血。各级消耗依次是 '+target.split('分别消耗 ')[1].split(' 滴')[0]+' 滴。'
        facts=r['answer']
        if topic=='effect':
            f,span=r['sources'][0].rsplit(':',1)
            a,b=map(int,span.split('-'))
            raw=' '.join(cache[f][a-1:b])
            desc=re.search(r'Description = "(.*?)"',raw)
            if desc:
                facts=desc[1].split(r'\n')[0]
                for sub in r['sources'][1:]:
                    sf,ss=sub.rsplit(':',1)
                    if '.sjson' not in sf:continue
                    lo,hi=map(int,ss.split('-'))
                    text=' '.join(cache[sf][lo-1:hi])
                    pair=re.search(r'Id = "(.*?)".*?DisplayName = "(.*?)"',text)
                    if pair and pair[1] in facts:facts+='；'+pair[1]+'指'+pair[2]
            if r['id']=='SpearSpinTravel':facts='横扫攻击可偷取生命；特攻爆炸；生命上限和治疗降低'
            target=target.replace('「'+name+'」的效果如下。','')
        if topic=='cost' and g=='一代':
            facts='各级消耗（泰坦之血）：'+r['answer'].split('分别消耗 ')[1].split(' 滴')[0]
        if topic=='identity':
            facts='武器编号 '+name+'，对应 '+r['answer'].split('是',1)[1].strip('。')
        if topic=='unlock' and r['id']=='SpearSpinTravel':
            facts='进入过最终首领房；有命运小预言清单；查看过武器形态；非初始形态数至少5；阿喀琉斯前置谈话与唤醒语；永恒之矛一级消耗3滴泰坦之血'
        if topic=='effect' and name=='神圣冲刺':
            facts='冲刺伤害，反弹敌方攻击'+('，反弹时间0.175秒' if g=='二代' else '')
        if topic=='duo':
            facts='前置分组（每组选一）：'+'；'.join('或'.join(group) for group in r['groups'])+'。'+target.split('\u000a')[-1]
        if topic=='weapon':facts='专属：'+'、'.join(r['requires'])+'；排除：'+'、'.join(r['blocked'])
        if r.get('dynamic'):
            values=re.findall(r'[+\-]?\d+(?:\.\d+)?%?',target)
            if values:facts+='；按描述顺序核对的基础参数：'+'、'.join(values)
            if r['dynamic']=='summary':facts+='；只说明作用，不推算缺失的数值'
        prompt='根据资料回答玩家，先给结论，再解释条件或操作。证据不足只输出 NO_ANSWER。\n资料：'+g+'「'+name+'」'+facts+'\n玩家：'+question
        groups[root(r['id'])].append(dict(question=question,answer=target,game=r['game'],kind=topic,entity=r['id'],sources=r['sources'],messages=[{'role':'user','content':prompt},{'role':'assistant','content':target}]))
    train=[];dev=[]
    for k,v in sorted(groups.items()):
        (dev if int(hashlib.sha256(k.encode()).hexdigest(),16)%10==0 else train).extend(v)
    # Negative examples use a related but insufficient source, never train false factual replies.
    for split in (train,dev):
        for r in list(split)[::16]:
            if r['kind']!='effect':continue
            question=r['question'].replace('有什么效果','最早是在哪个补丁加入的')
            prompt=r['messages'][0]['content'].split('\n玩家：')[0]+'\n玩家：'+question
            split.append(dict(r,kind='insufficient',question=question,answer='NO_ANSWER',messages=[{'role':'user','content':prompt},{'role':'assistant','content':'NO_ANSWER'}]))
    for key in ('question','entity'):
        assert not {r[key] for r in train}&{r[key] for r in dev}
    assert not {r['answer'] for r in train if r['answer']!='NO_ANSWER'}&{r['answer'] for r in dev}
    write('train_v5.jsonl',train)
    write('validation_v5.jsonl',dev)
    audit=collections.Counter()
    for line in (kb/'train/train_v3.jsonl').read_text(encoding='utf8').splitlines():
        row=json.loads(line)
        audit['raw_fields' if re.search(r'[a-zA-Z_]+\s*=|[{}]',row['answer']) else 'needs_review']+=1
    report=dict(cards=len(records),train=len(train),validation=len(dev),v3_excluded=dict(audit),sources=len(cache),kinds=dict(collections.Counter(r['kind'] for r in train)))
    (out/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    print(report)
