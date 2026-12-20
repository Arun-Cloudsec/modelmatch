#!/usr/bin/env python3
"""21 Dec 2026 — correct cloud-region claims against vendor documentation.

Findings that drive the edits (sources on the Cloud Regions page):
- AWS Bedrock UAE (me-central-1) and Bahrain (me-south-1): Claude models are offered
  through GLOBAL cross-Region inference only — no in-Region or geo option. In-Region
  in me-central-1: Nova Lite, Nova Reel, Nova Multimodal Embeddings.
- In-Region Claude on Bedrock exists in Seoul (Opus 5, Sonnet 5) and Singapore (Sonnet 5).
- Alibaba Model Studio (DashScope) regions: Singapore, US (Virginia), China (Beijing).
  Alibaba has Dubai data centres, but Model Studio is not listed there.
- Azure Foundry: only 'Standard (regional)' and 'Provisioned (regional)' deployments keep
  inference in the deployment region; Global and Data Zone types can process elsewhere.
"""
import re

P = 'index.html'
s = open(P).read()
a = s.index('const M=['); b = s.index('\n];', a)
blk = s[a:b]


def entry_span(mid):
    m = re.search(r"\{id:'" + re.escape(mid) + r"'", blk) or re.search(r'\{"id": "' + re.escape(mid) + '"', blk)
    assert m, mid
    i = m.start(); d = 0; j = i; q = None; e = False
    while True:
        c = blk[j]
        if e: e = False
        elif c == '\\': e = True
        elif q:
            if c == q: q = None
        elif c in '"\'': q = c
        elif c == '{': d += 1
        elif c == '}':
            d -= 1
            if d == 0: return i, j + 1
        j += 1


def set_sov(mid, uae, regions, note):
    global blk
    i, j = entry_span(mid)
    e = blk[i:j]
    k = e.find('sovereignty:{')
    key = 'sovereignty:{'
    if k < 0:
        k = e.find('"sovereignty": {'); key = '"sovereignty": {'
    assert k >= 0, mid
    st = k + len(key) - 1; d = 0; x = st; q = None; esc = False
    while True:
        c = e[x]
        if esc: esc = False
        elif c == '\\': esc = True
        elif q:
            if c == q: q = None
        elif c in '"\'': q = c
        elif c == '{': d += 1
        elif c == '}':
            d -= 1
            if d == 0: break
        x += 1
    import json
    obj = json.dumps(dict(uae=uae, regions=regions, note=note), ensure_ascii=False)
    pre = 'sovereignty:' if key.startswith('sov') else '"sovereignty": '
    e2 = e[:k] + pre + obj + e[x + 1:]
    blk = blk[:i] + e2 + blk[j:]


BEDROCK_CLAUDE = ('AWS documents Claude on Bedrock in the UAE (me-central-1) and Bahrain (me-south-1) as global cross-Region '
                  'inference only: requests are accepted in those Regions but can be processed in any commercial AWS Region. '
                  'There is no in-Region Claude option in the GCC. On the first-party Claude API, inference_geo:"us" is the only geographic pin. '
                  'For UAE residency, use an open-weight model on in-country infrastructure or confirm a contractual exception.')
for mid in ['claude-opus-5', 'claude-sonnet-5']:
    set_sov(mid, 'partial', ['Bedrock me-central-1 / me-south-1 → global cross-Region routing', 'In-Region on Bedrock: Seoul' + (' and Singapore' if mid == 'claude-sonnet-5' else '')],
            BEDROCK_CLAUDE + (' AWS offers this model with in-Region inference in Seoul' + (' and Singapore.' if mid == 'claude-sonnet-5' else '.')))
for mid in ['claude-opus-48', 'claude-sonnet-46', 'claude-haiku-45']:
    set_sov(mid, 'partial', ['Bedrock me-central-1 / me-south-1 → global cross-Region routing', 'Global (default)'], BEDROCK_CLAUDE)

for mid in ['amazon-nova-pro', 'amazon-nova-micro']:
    set_sov(mid, 'partial', ['Bedrock me-central-1 → cross-Region routing', 'AWS global'],
            'AWS lists Nova Lite, Nova Reel and Nova Multimodal Embeddings as in-Region in me-central-1; this model is not listed in-Region there. '
            'Requests from the UAE are served through cross-Region inference. Confirm on the Bedrock regional-availability page before quoting residency.')

ALI = ('Alibaba Cloud runs data centres in Dubai, but Model Studio (DashScope) lists only Singapore, US (Virginia) and China (Beijing) as inference regions. '
       'Hosted API calls therefore leave the UAE. For UAE residency, self-host the open weights on Alibaba Cloud Dubai ECS/PAI or other in-country GPUs, '
       'or use Model Studio Exclusive / Apsara Stack private deployment.')
for mid in ['qwen25-72b', 'qwen25-7b', 'qwen25-vl', 'qwen25-coder']:
    set_sov(mid, 'selfhost', ['Model Studio: Singapore / US (Virginia) / Beijing', 'Self-host: in-country GPU (incl. Alibaba Cloud Dubai)'], ALI)
set_sov('yi-34b', 'selfhost', ['Self-host: in-country GPU', 'Hosted APIs outside the UAE'],
        'Open-weight model; self-host for residency. ' + ALI.split('. ')[1] + '.')

AZ = ('Azure OpenAI can be deployed from UAE North, but only regional "Standard" and regional "Provisioned" deployments keep inference in the region. '
      'Global Standard and Global Provisioned can process in any Azure region; Data Zone stays within the US, EU or APAC zone. '
      'Microsoft\'s regional tables list regional deployment types per model — confirm this model has a regional SKU in UAE North before quoting residency.')
for mid in ['gpt-56-sol', 'gpt-56-terra', 'gpt-56-luna', 'gpt-55']:
    set_sov(mid, 'partial', ['Azure OpenAI (UAE North — check deployment type)', 'OpenAI global', 'OpenAI UAE inference residency (eligible workspaces)'], AZ)

s = s[:a] + blk + s[b:]
old_note = "infraNote:'Strong in-country cloud infrastructure. AWS me-central-1 and Azure UAE North provide confirmed AI inference within UAE borders.',"
assert old_note in s
s = s.replace(old_note, "infraNote:'Strong in-country cloud infrastructure, but check each model: on AWS me-central-1 Claude runs only via global cross-Region inference, and on Azure UAE North only regional Standard/Provisioned deployments keep inference in-country. Oracle OCI hosts some models on dedicated clusters in Abu Dhabi and Dubai; Core42 Compass is UAE-hosted.',")
old_tip = "tip:'Falcon 3 (built by TII Abu Dhabi) is purpose-designed for UAE sovereign AI. Claude via AWS Bedrock me-central-1 with regional endpoint is the top enterprise LLM choice.'"
assert old_tip in s
s = s.replace(old_tip, "tip:'For data that must stay in the UAE, run Jais 2, Falcon or another open-weight model on in-country GPUs, or use Core42 Compass. Frontier APIs (Claude, GPT, Gemini) reach the UAE mainly through global routing — get the processing region in writing.'")
open(P, 'w').write(s)
print('ok')
