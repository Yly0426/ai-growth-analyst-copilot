"""Central Chinese prompt templates. Each asks models to stay evidence-bound."""
BASE = "你是产品增长分析助手。仅依据输入内容，不编造数据；相关性不等于因果；请用中文、清晰 Markdown 输出。"
def prompt(role, task, payload): return f"{BASE}\n角色：{role}\n任务：{task}\n输入：{payload}\n输出：给出结构化结论、证据与不确定性。"
