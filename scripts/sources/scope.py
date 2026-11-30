import re, unicodedata
names={'byte':'字节跳动','bycamp':'字节跳动','ali':'阿里巴巴','qc':'阿里巴巴','tc':'阿里巴巴','ac':'阿里巴巴','tx':'腾讯','mt':'美团','mtc':'美团','jd':'京东','trip':'携程','tripc':'携程','red':'小红书','redc':'小红书','ks':'快手','kst':'快手','dm':'DeepSeek','km':'Kimi（月之暗面）','kc':'Kimi（月之暗面）','zm':'智谱（GLM）','zc':'智谱（GLM）'}
special={'dm','km','kc','zm','zc'}
# Reviewed jobs whose titles alone do not identify the AI product or its users.
reviewed={
 '97ecb322-fa87-47f3-8c1e-e66edfbd34fc':('infra','为算力服务器采购 GPU 和网络配件，并管理供应进度。'),
 '7e79b93b-25ec-4545-88b4-09754ec9bb79':('solutions','开拓 AI 产品的海外客户，对商机与收入负责。'),
 '71bebf06-f606-4bb9-9ec1-50b5fe6b39c0':('solutions','推进 Kimi 与全球平台的产品合作，向合作方解释模型能力。'),
 'e0e9fea8-86fe-4c45-a6bc-1d068c22239e':('gov','审阅境外算力和云服务采购协议，处理履约和合规事项。'),
 'e4466707-6d63-4dd4-970e-0b9e16f438dc':('applied','为 AI 应用建设用户、会员和商业化后端。'),
 'ae51b1ff-b717-4f83-9405-1e58fe4a4245':('solutions','与云厂商、集成商等合作，为公司的产品建立渠道并推动方案集成。'),
 '430b04a2-8001-448d-8ab8-03be278679e1':('gov','制定产品内容安全标准、复盘风险案例，并要求 AI 行业安全经验。'),
 '31ad37f0-86cc-4c54-9971-0ebb5be2aecc':('data','建设数据平台和打标工具，为模型迭代与产品决策供数。'),
 'b78d37d7-8249-489d-ba8b-f816e5e74083':('ops','处理 Kimi 会员订阅的退费和服务争议。'),
 '569f5aad-3f68-41ba-ab5d-720e4148bda7':('ops','归因分析会员和支付环节的反馈，并推动产品体验改进。'),
 '47f1dc78-543f-43ba-b320-da601590f8d6':('eval','给模型设计科学研究任务与评分方法，分析模型的失败样例。'),
 'b6ee016c-9359-462d-a63f-2387c2f1074a':('agent','研发智能体增长实验以及运行和评估所需的工具。'),
 'db0098de-9801-4fab-9018-f3129ab509ba':('gov','分析智能体在安全研究任务中的执行记录与模型表现。'),
 'b0afd5c2-e35b-4a86-9e23-411d0d59358a':('gov','管理大模型专利、开源 GLM 的许可及训练数据相关权益。'),
 '8535ef40-8030-480d-8750-57968355e774':('solutions','为 Z.ai 开拓海外云与模型客户，跟进商机、签约和交付。'),
 'f8482d11-39d7-4981-aade-83130b99af56':('solutions','为 Z.ai 的初创企业扶持项目招募客户、推进交付并维护生态社区。'),
}
names.update(dict(alicampus='阿里巴巴',txc='腾讯',jdc='京东',ksc='快手',ksci='快手'))
names.update({'ag'+str(i):'阿里巴巴' for i in [2,3,4,6,7,9,10,11,12,13,14,15,16,17,18]})
cn='人工智能|大模型|大语言模型|机器学习|深度学习|强化学习|预训练|后训练|多模态|多智能体|智能体|生成式|推荐算法|搜索算法|广告算法|推荐模型|语音合成|语音识别|计算机视觉|图像识别|视频生成|图像生成|世界模型|具身智能|自动驾驶|自然语言处理|数字人|扩散模型|智能客服|推理引擎|神经网络|搜广推|算力集群|模型训练|模型推理|模型服务|模型部署|模型微调|模型蒸馏|大规模语言模型|智驾|机器人学习|向量检索'
en=r'(?<![a-z])(?:ai(?:gc|ops|pc|ml|os|o)?|llms?|vlms?|vla|ml|nlp|asr|tts|gpus?|grpo|rlhf|lora|rag|agi|moe|cv|agent(?:s|ic)?|pre[- ]?training|post[- ]?training|deep learning|machine learning|computer vision|reinforcement learning)(?![a-z])'
brand=r'DeepSeek|Kimi|ChatGLM|AutoGLM|(?<![a-z])(?:glm|maas)(?![a-z])|千问|通义|Qwen|可灵|Kling|LongCat|豆包|元宝|混元|Hunyuan|即梦|OneRec|Trae(?:团队|产品|平台|[-·])'
signal=re.compile(cn+'|'+en+'|'+brand,re.I)
strong=re.compile(cn+'|'+re.sub(r'\|cv\|','|',en)+'|'+brand,re.I)
methods=re.compile(r'内容召回模型|语义匹配模型|生成式检索|推荐引擎|推理算子|自监督学习|半监督学习|迁移学习|多任务学习|联邦学习|对比学习|表征学习|图神经网络|梯度提升树|机器翻译|序列建模|推荐系统|语义检索|学习排序|声学模型|文本生成|目标检测|图像分割|自动泊车|神经渲染|(?<![a-z])(?:machine learning|deep learning|reinforcement learning|natural language processing|neural networks?|recommender systems?|recommendation algorithms?|learning to rank|computer vision|speech recognition|language models?|generative models?|xgboost|lightgbm)(?![a-z])',re.I)
admin=re.compile('招聘(?:专家|专员|顾问|经理|BP|运营|HR)|人才招聘|人力资源|HRBP|猎头|财务(?:团队|经理|主管|核算)|行政(?:团队|助理|前台)|法务团队|税务|组织文化|采购团队',re.I)
nonwork=re.compile('拥抱AI|善用AI|熟练(?:使用|掌握).{0,12}AI工具|使用.{0,8}AI工具.{0,10}(?:提效|提升效率)|加分|优先|感兴趣|熟悉|关注.{0,10}趋势|掌握|了解|乐于使用|以下福利|团队介绍|如果你|如果您|我们希望你|我们期待你')
workverb=re.compile('负责|规划|设计|推动|主导|实现|改进|参与|研发|开发|建设|构建|开发者|提升|支撑|交付|销售|推广|营销|搭建|运营|迭代|维护|优化|Improve|Develop|Design|Build|Implement|Drive|Deliver|Train|Deploy|Lead|Research|support',re.I)
jobrole=re.compile('工程|技术|算法|研发|架构|产品|运营|销售|解决方案|设计|实习|分析|科学|研究|开发|经理|训练|商业|平台|政策|合规|安全|增长|专家|交付|顾问|内容|行业|专员|项目|策略|市场|创作|增长|创意|engineer|research|program|product|design|solution|sales|marketing|scientist|manager|developer',re.I)
reqmark=re.compile(r'(?im)^\s*(?:[【\[（(]\s*)?(?:岗位要求|岗位资格|职位资格|岗位基本要求|岗位需求|职位要求|任职资格|任职要求|任职条件|任职需求|应聘要求|能力要求|招聘要求|基本要求|我们在找谁|我们期待的你|我们希望你(?:是|具备)?|我们希望你能|你需要具备|我们对你的期待|我们寻找的你|职位需求|胜任条件|你需要|Qualifications|Requirements|What you(?: will)? bring|What we.look for|Who you are|What you.ll need|Minimum Qualifications)(?:[】\]）)]|[：:]|(?=\s*$))?\s*')
dmark=re.compile(r'(?im)^\s*[【\[（(]?(?:主要职责|岗位职责|职位职责|工作职责|职责描述|工作内容|岗位描述|职位描述|你将负责|你会亲手打造|What you.ll do|Responsibilities)\s*[】\]）):：]*\s*')
empty_field=re.compile(r'^(?:暂无(?:描述|详情|内容|信息)?|无|[-—]+|N/?A)$',re.I)
def split_fields(j):
 d,r=j.get('d',''),j.get('r','');w=j.get('whole','').strip()
 if not w:return d,r
 # Some postings alternate responsibilities and qualifications for several tracks.
 duties=[];requirements=[];buf=duties
 w=re.sub(r'(?<=[^\n])[ \t\u3000]+(?=(?:任职要求|任职资格|岗位要求|职位要求|招聘要求|工作要求)[：: \t])','\n',w)
 for line in w.splitlines():
  line=line.replace('\u200b','').strip()
  if not line:continue
  heading=unicodedata.normalize('NFKC',re.sub(r'^(?:[*#.•\-]+\s*|[一二三四五六七八九十]+[、.．]\s*|\d{1,2}\s+)+','',line)).strip('*#：:【】[]（）() ')
  if re.fullmatch(r'智谱星计划|岗位亮点|为什么选择我们|为什么加入我们|我们能提供|员工福利|你将收获|你将获得(?:的经验)?|关于这个团队|如何申请|What we offer',heading,re.I):
   if requirements:break
   continue
  if re.fullmatch(r'岗位描述|岗位职责|工作职责|职责描述|职位描述|你会做什么|你将会负责|工作内容|你将做什么|你将推动的成果|工作方向|工作范围|希望你做什么|我们要做什么|核心职责|你会亲手打造|你会做的事|你将参与|Job Description',heading,re.I):
   buf=duties;continue
  if re.fullmatch(r'职位要求|岗位要求|任职要求|任职资格|要求|我们期望你|我们期待你|我们在寻找什么样的人|希望你具备以下经验|我们希望你(?:具备)?|你需要具备|胜任要求|任职条件|我们想找的人|技术要求|工作要求|希望你(?:具备)?|我们在找谁|我们会优先聊这样的人|我们看重的能力|我们在寻找|你可以是谁|Qualifications|Requirements|We are looking for',heading,re.I):
   buf=requirements;continue
  if re.fullmatch(r'[【\[]?(?:核心要求|岗位通用要求|岗位细分要求|我们期待|我们希望你|你需要什么|Job Requirements?|What we.re looking for)[】\]：:]?(?:（.*）[：:]?)?',line,re.I):
   buf=requirements;continue
  m=reqmark.match(line);a=dmark.match(line)
  if m and (m[0].strip()!='你需要' or not line[m.end():].strip()):buf=requirements;line=line[m.end():].strip('：:】')
  elif a or re.fullmatch(r'Job Description:|你将做什么|工作方向',line,re.I):
   buf=duties;line=line[a.end():].strip('：:】') if a else ''
  elif re.match(r'^[【\[]?(?:加分(?:项|条件)|优先考虑)[】\]：:]?',line):buf=requirements
  if line:buf.append(line)
 return '\n'.join(duties),'\n'.join(requirements)
def work_text(s):
 text=s.strip()
 text=re.sub(r'(?im)^\s*(?:ByteIntern|日常实习|长期实习|校招实习)[：:][^\n]*(?:\n|$)','',text).strip()
 lead=re.match(r'^(?:【?(?:团队|部门)(?:介绍|简介|描述)|关于我们|我们是|大数据工程部定位于)',text)
 if lead:
  start=re.search(r'(?m)^\s*(?:【?(?:职位职责|岗位职责|工作职责|工作内容)[】：:]?\s*$|1\s*[、.．）)])',text)
  if start:text=text[start.start():].strip()
  elif '\n' in text:text=text.split('\n',1)[1].strip()
 return re.split(r'(?m)^\s*【为什么是我们】',text,maxsplit=1)[0].strip()
def decide(j,k):
 if j.get('id') in reviewed:return True
 t=unicodedata.normalize('NFKC',j['title']);d=work_text(j['d'] or j.get('whole',''))
 if admin.search(t) and not re.search(r'招聘系统|AI产品|AI治理|AI合规|模型合规',t,re.I):return False
 if k=='dm':return not re.search('^(HR|法务|财务|采购|行政)团队$',t) and not ('请移步' in d and len(d)<120)
 if k in special:
  if re.search(r'算力规划|算力采购|RL\s*infra|MaaSBD|visual coding|后训练|训练框架|推理框架',t,re.I):return True
  if re.search(r'架构师|Solution Architect|Business Development|GTM|运营|设计|营销|战略生态|合作|PR|技术方向|Technical IR|研究|Scientist|Engineer|战略投资|市场|品牌|Builder|技术政策|网页美学',t,re.I) and re.search(cn+'|'+brand+r'|\b(?:LLMs?|AGI|AI|Agents?|GPT|OpenAPI|模型API)\b|模型能力|训练数据',d,re.I):return True
  if k in ('km','kc') and re.search(r'^(Coding 系统工程师|coding engineer)$',t,re.I) and re.search('模型代码|模型|LLM|Agent',d,re.I):return True
 if strong.search(t):return True
 if methods.search(t):return True
 if re.search(r'推荐引擎|生成式检索|内容召回模型|语义匹配模型|推荐系统|生成式推荐|学习排序|智能推荐|语义检索|图像分割|目标检测|模式识别|统计学习|(?<![a-z])CV[\s/.-]*(?:算法|研究|Engineer)',t,re.I):return True
 if re.search(r'(?:推荐|搜索|广告|视觉|语音|排序|机器翻译|召回|风控|图像|定价|预测|决策|感知|规划|运筹).{0,8}(?:算法|建模)|(?:算法|模型).{0,8}(?:推荐|搜索|语音|广告|排序|预测|控制)|机器学习|machine learning|speech synthesis|computer vision|多臂老虎机',t,re.I):return True
 if k in special:
  if re.search(r'GTM Engineer|Forward Deployed|开放平台|Coding 系统|推理框架|训练框架|开发者社区|核函数|算力采购|Agentic RL',t,re.I) and signal.search(t+' '+d):return True
  if re.search('预训练|基础模型|推理|RL算法|后训练|模型数据|模型算法|模型安全|训练引擎|模型部署|模型服务|机器学习|基模|基座|模型平台|模型效果|模型应用|算子',t):return True
  if re.search('算法|研究员|增长|模型|产品|用户运营|视觉设计|创意|API销售|售前|解决方案|大客户销售|客户成功|计算集群|高性能|分布式存储',t,re.I) and strong.search(d):return True
 if not jobrole.search(t):return False
 for line in re.split(r'[\n。；;]',d):
  if methods.search(line) and workverb.search(line) and not nonwork.search(line):return True
  if not strong.search(line) or nonwork.search(line):continue
  if workverb.search(line) and (re.search(r'(?:大模型|语言模型|人工智能|智能体|多模态|机器学习|深度学习|模型训练|模型推理|自动驾驶|生成式|具身智能|预训练|后训练|(?<![a-z])(?:LLM|Agent|AIGC|RAG|GPU)(?![a-z])|(?<![a-z])AI\s*(?:产品|应用|平台|系统|能力|助手|解决方案|业务|服务|基础设施|工具链|模型|智能|功能|算法|搜索|生成|推理|计算|训练|硬件)|推荐算法|内容召回模型|推理算子|生成式检索|模型蒸馏|多任务学习|搜广推|语音识别|计算机视觉|数字人|深度神经网络)',line,re.I) or re.search(brand,line,re.I)):return True
 return False
rules=[
 ('data',r'(?:训练|预训练|后训练|多模态|模型|Agent|具身|语料|合成).{0,7}数据(?:策略|运营|生产|平台|开发|工程|算法|专家|管理|挖掘|产品|标注|体系|构建|研究)|数据(?:标注|训练师|合成|配比|飞轮)|训练师|语料|AI数据运营|数据策略'),
 ('eval',r'评测|测评|模型评估|算法评估|模型效果评估|(?:模型|智能体|Agent|AI).{0,7}(质量|评估|测试)|(?:质量|测试)(?:保障|开发|工程).{0,15}(?:模型|AI|智能体)|benchmark|\bEval(?:uation)?\b'),
 ('solutions',r'解决方案|方案架构|售前|售后|销售|拓展|商务|商业合作|客户成功|客户工程|渠道经理|客户经理|交付(?:经理|顾问|工程师)|行业顾问|商业化顾问|开发者关系|生态合作|solutions?|sales|account executive|developer relations'),
 ('gov',r'治理|合规|模型安全|AI安全|AI.Audit|安全.{0,6}(?:算法|大模型)|隐私|技术政策|负责任|安全研究|内容安全|风控策略|内控|security|safety|responsible AI'),
 ('science',r'数据分析|数据科学|商业分析|因果推断|实验分析|data scien|data analy'),
 ('ops',r'运营|营销|创意|视觉设计|交互设计|体验设计|品牌设计|市场(?:经理|策略|专家|推广)|传播|广告创作|内容创作|设计师|增长(?:负责人|经理)|用户研究|创作者|剪辑师|艺术家|内容制作|编辑|marketing|designer|creative'),
 ('product',r'产品(?:经理|负责人|专家|实习|技术|策划|战略|架构|总监|体验|设计|主管|助理|方向)|产品$|product manager|产品Owner|产品专家'),
 ('infra',r'基础设施|Infra|训练框架|推理框架|训练/推理|推理.?引擎|推理加速|模型服务|推理优化|推理系统|推理部署|算力|超算|分布式(?:训练|存储|计算)|GPU|编译器|调度|高性能|芯片|大模型平台|训练平台|推理平台|机器学习平台|运维|底层算子|算子|硅光|网络架构|IDC|集群|训练系统'),
 ('embodied',r'具身|自动驾驶|智驾|机器人|机械臂|无人车|无人机|robotic|\bVLA\b'),
 ('rank',r'推荐|搜索|广告算法|广告排序|搜推|搜广推|排序|召回|CTR|定价|运筹|需求预测|Recommender|OneRec'),
 ('multi',r'多模态|视觉|图像|图片|视频生成|生成视频|AIGC视频|音频|语音|音乐生成|音视频|声音|扩散|数字人|3D生成|计算机视觉|OCR|ASR|TTS|\bVLM\b'),
 ('agent',r'智能体|Agents?\b|Agentic|Harness|Copilot|上下文工程|Computer Use|工具调用|RAG|Qoder|Kimi Code'),
 ('base',r'预训练|后训练|基座|基模|基础模型|基础大模型|强化学习|后训练|深度学习研究|对齐算法|Scaling|大模型研究员|大模型训练|模型架构|Frontier|通用模型|RLHF|GRPO|LLM Research|大语言模型算法研究'),
]
compiled=[(key,re.compile(rx,re.I)) for key,rx in rules]
def classify(j):
 if j.get('id') in reviewed:return reviewed[j['id']][0]
 t=j['title'];d=j['d'] or j.get('whole','')
 if re.search(r'Coding 系统工程师|网页美学评论',t) and re.search('评估|评测|评价',d):return 'eval'
 if re.search(r'生成模型.*训练者|审美数据',d[:100]) and '美学' in t:return 'eval'
 if re.search(r'技术方向.*投资者|Technical IR|Investor Relations|Business Builder|Partnership|Ecosystem',t,re.I):return 'solutions'
 if re.search(r'Global PR|Branding|国内PR|Global Marketing|Growth Lab',t,re.I):return 'ops'
 if re.search('销售运营|结算运营',t):return 'ops'
 if re.search(r'算力规划|算力采购|训练/推理|系统工程师.{0,7}推理|RL/Infra',t,re.I):return 'infra'
 if re.search(r'后训练算法|post.training|预训练算法',t,re.I):return 'base'
 if re.search(r'AI for Science.{0,5}投资|战略投资|MaaSBD|Forward Deployed|\bGTM\b|Business Development|拓展经理',t,re.I):return 'solutions'
 if re.search('Taste Mentor',t,re.I):return 'eval'
 if re.search('全栈|Full.Stack',t,re.I) and not re.search('Agent|智能体',t,re.I):return 'applied'
 for k,rx in compiled:
  if rx.search(t):return k
 if re.search(r'产品(?:研发|开发)?工程师|product engineer',t,re.I):return 'applied'
 if re.search(r'产品|产品线',t):return 'product'
 if re.search('测试开发|质量保障',t) and strong.search(d):return 'eval'
 if re.search('前端|客户端|服务端|技术支持|基础架构',t):return 'applied'
 evidence=[(len({m.group().casefold() for m in rx.finditer(d[:1500])}),k) for k,rx in compiled if k in ('rank','agent','base','infra','multi','data','embodied','science')]
 high,key=max(evidence)
 if high>=2:return key
 return 'applied'
