import re
cities={'Beijing':'北京','Shanghai':'上海','Shenzhen':'深圳','Hangzhou':'杭州','Guangzhou':'广州','Chengdu':'成都','Wuhan':'武汉','Suzhou':'苏州','Nanjing':'南京','Qingdao':'青岛','Chongqing':'重庆','Changsha':'长沙','Wuxi':'无锡','Xian':'西安','HongKong':'香港','Fuzhou':'福州','Tianjin':'天津','Xiamen':'厦门','HaiKou':'海口'}
techs=r'Python|SQL|C\+\+|Java|JavaScript|TypeScript|Golang|Go|Rust|Scala|CUDA|Triton|PyTorch|TensorFlow|JAX|vLLM|SGLang|Ray|Docker|Kubernetes|Linux|Spark|Flink|Hadoop|RDMA|GPU|ASIC|Transformer|MoE|RAG|SFT|RLHF|DPO|GRPO|LoRA|VLM|LLM|MaaS|API|Agent|Harness|GitHub|AIGC|SaaS|PaaS|FDE|SRE|NLP|ASR|TTS|VLA|OCR|CI/CD|A/B|KV Cache|TTFT|RL|SDK|LLMOps|C#|CET-6|Unity|Figma|UE5|Unreal|Blender|React|Redis|Prometheus|Caffe'
objects='预训练|后训练|数据配比|数据合成|数据标注|图文对齐|模型训练|强化学习|机器学习|深度学习|多模态|视觉理解|自然语言处理|知识图谱|指标体系|实验设计|假设检验|统计学|归因分析|因果推断|回归测试|数据分析|数据仓库|数据治理|策略优化|用户行为|对照实验|对比实验|用户分层|留存|转化率|召回|精排|粗排|排序|向量检索|推理优化|分布式训练|分布式|系统架构|云计算|高并发|吞吐|显存|算力|时延|成本|质量标准|数据质量|微调|对齐|量化|蒸馏|评分标准|评估指标|任务完成|数据清洗|数据集|自动化|模型评测|评测|目标检测|生成模型|代码生成|语音识别|语音合成|具身智能|机器人|真机|仿真|自动驾驶|运动控制|商品推荐|搜索推荐|广告投放|短视频|电商|商品|支付|用户研究|交互设计|内容创作|用户体验|增长策略|客户需求|售前|解决方案|大客户|结算|企业客户|技术支持|项目管理|开源|跨团队|技术文档|数据结构|概率|统计|编码|算法设计|工程化|英语|英文|日语|论文|竞赛|作品集|基金|销售|图像|视频|交易|商家|开发者|供应链|供应商|交付|部署|多轮对话|合规|人工审核|稳定性|工具调用|上下文|推理|召回率|数据挖掘|深度模型|线上实验|需求分析|性能优化|数据可视化|样本构建|异常监控|用户访谈|学术成果|实习经历'
terms=re.compile(r'(?<![A-Za-z])(?:'+techs+r')(?![A-Za-z])|'+objects,re.I)
gates=re.compile(r'(?:博士(?:后)?|硕士|本科|学士|大专|研究生)(?:及以上|以上|及其以上|学历|学位)?|\d+\s*(?:[-~～至到]\s*\d+\s*)?年(?:及以上|以上|以内)?|(?:bachelor|master|ph\.?d)(?:[’\x27]s)?(?: degree)?|\d+\+? years?',re.I)
def tokens(s,rx=terms,limit=14):
 return list(dict.fromkeys(m.group() for m in rx.finditer(s)))[:limit]
def fact_fields(j):
 d,r=j['d'],j['r'];items=tokens(d)
 plus=re.search(r'(?:【?加分项|附加条件|优先考虑条件|具备以下条件优先|Preferred Qualifications|Nice to have)',r,re.I)
 must=r[:plus.start()] if plus else r
 plus_text=r[plus.start():] if plus else ''
 preferred=[]
 for line in must.splitlines():
  if re.search(r'优先|加分|prefer',line,re.I):preferred.extend(tokens(line))
 tagged=tokens(must)+tokens(plus_text)
 return {'d':items,'r':list(dict.fromkeys(tagged))[:20],'m':tokens(r,gates,7),'p':list(dict.fromkeys(preferred+tokens(plus_text)))[:10]}
