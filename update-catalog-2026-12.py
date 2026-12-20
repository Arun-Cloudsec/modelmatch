#!/usr/bin/env python3
"""
Refresh the ModelMatch catalogue to the state of play on 21 December 2026.

Same pattern as update-catalog.py (21 Aug 2026):
  1. REMOVE  models that are shut down or replaced in the same slot.
  2. FLAG    models with an announced shutdown date (cons + retiring panel).
  3. INSERT  the current frontier lineup and notable open-weight releases.

Each new record carries a `verified` note naming the source it was checked
against on 2026-12-21, and `added:'2026-12-21'` so the UI can surface it.
Prices from a vendor page are marked ✅; prices from a single secondary
source are marked ⚠ Partially verified.
"""
import json, re

PATH = 'index.html'
src = open(PATH).read()
start = src.index('const M=[')
end = src.index('\n];', start)
head, block, tail = src[:start], src[start:end], src[end:]
TODAY = '2026-12-21'


def find_entry(blk, mid):
    m = re.search(r"\{id:'" + re.escape(mid) + r"'", blk) or re.search(r'\{"id": "' + re.escape(mid) + '"', blk)
    if not m:
        return None
    i = m.start(); depth = 0; j = i; instr = None; esc = False
    while j < len(blk):
        ch = blk[j]
        if esc: esc = False
        elif ch == '\\': esc = True
        elif instr:
            if ch == instr: instr = None
        elif ch in '"\'': instr = ch
        elif ch == '{': depth += 1
        elif ch == '}':
            depth -= 1
            if depth == 0: return (i, j + 1)
        j += 1
    return None


def remove_entry(blk, mid):
    span = find_entry(blk, mid)
    assert span, mid
    i, j = span
    while j < len(blk) and blk[j] in ',\n \t': j += 1
    return blk[:i] + blk[j:]


def add_con(blk, mid, text):
    i, j = find_entry(blk, mid)
    e = blk[i:j]
    k = e.index("cons:[") + len("cons:[")
    q = json.dumps(text, ensure_ascii=False)
    e2 = e[:k] + q + ("," if e[k] != ']' else "") + e[k:]
    return blk[:i] + e2 + blk[j:]


# ════════════════════════════════════════════════════════════════
# 1. REMOVALS
# ════════════════════════════════════════════════════════════════
REMOVE = {
    'claude-fable-5':  'Replaced in slot by Claude Fable 5.2 (9 Nov 2026), cheaper and faster',
    'claude-mythos-5': 'Replaced in slot by Claude Mythos 5.2 (9 Nov 2026)',
    'o3':              'OpenAI API shutdown 11 Dec 2026',
    'o4-mini':         'OpenAI API shutdown 23 Oct 2026',
    'gpt41-nano':      'OpenAI API shutdown 23 Oct 2026',
    'codex':           'Legacy 2025 Codex models retired; Codex now runs on GPT-6.x',
    'gemini25':        'Gemini 2.5 family retired 16 Oct 2026',
    'gemini20-flash':  'Gemini 2.0 Flash shut down 1 Jun 2026',
    'deepseek-v3':     'deepseek-chat / deepseek-reasoner names stopped 24 Jul 2026; V4.1 Flash replaces',
    'deepseek-r1':     'deepseek-reasoner name stopped 24 Jul 2026; V4.1 Flash replaces',
}
for mid in REMOVE:
    block = remove_entry(block, mid)

# ════════════════════════════════════════════════════════════════
# 2. SHUTDOWN / SUPERSEDED FLAGS on entries that stay
# ════════════════════════════════════════════════════════════════
FLAGS = {
    'gpt41':        '⚠ OpenAI API shutdown 14 Jan 2027 — migrate to GPT-6 Luna',
    'gpt41-mini':   '⚠ OpenAI API shutdown 14 Jan 2027 — migrate to GPT-6 Luna',
    'gpt4o':        '⚠ OpenAI API shutdown 14 Jan 2027 — migrate to GPT-6 Luna',
    'gpt4o-mini':   '⚠ OpenAI API shutdown 14 Jan 2027 — migrate to GPT-6 Luna',
    'oai-tts':      '⚠ tts-1 shuts down 6 Jan 2027',
    'gpt-56-sol':   'Superseded by GPT-6.x; leaves ChatGPT and Codex around 23 Dec 2026 (API unaffected for now)',
    'gpt-56-terra': 'Superseded by GPT-6.1 Terra; UAE-residency workspaces keep access for now',
    'gpt-55':       'Superseded twice (GPT-5.6, then GPT-6.x); retired from ChatGPT on 14 Oct 2026',
    'claude-opus-5':   'Superseded by Claude Opus 5.5 ($4/$20, ~40% lower cost per task)',
    'claude-sonnet-5': 'Superseded by Claude Sonnet 5.5 at the same price',
    'claude-haiku-45': 'Superseded by Claude Haiku 5.5',
    'gemini-31-pro':   'Superseded by the Gemini 4 family (Carbon / Argon / Neon / Hydrogen)',
    'gemini-37-flash': 'Superseded by Gemini 3.8 Flash and Gemini 4 Hydrogen',
}
for mid, t in FLAGS.items():
    block = add_con(block, mid, t)

# ════════════════════════════════════════════════════════════════
# 3. NEW ENTRIES
# ════════════════════════════════════════════════════════════════
L14 = ['English', 'Arabic', 'Chinese', 'Spanish', 'French', 'German', 'Italian', 'Portuguese',
       'Japanese', 'Korean', 'Hindi', 'Russian', 'Turkish', 'Dutch']
D5 = dict(healthcare=5, finance=5, legal=5, retail=4, education=5, government=5, manufacturing=4, technology=5)
NOBENCH = dict(mmlu=None, humanEval=None, mtBench=None, gsm8k=None, hellaSwag=None)


def rec(**k):
    k.setdefault('langs', L14)
    k.setdefault('params', 'Undisclosed')
    k.setdefault('bench', dict(NOBENCH, domains=D5))
    k['added'] = TODAY
    return k


ANTH_SAAS = dict(onPrem=False, cloud=True, hybrid=False, saas=True,
                 saasHost='Claude API + Amazon Bedrock + Google Cloud + Microsoft Foundry', selfHost=False)
ANTH_SOV = dict(uae='partial', regions=['Global (default)', 'Amazon Bedrock / Google Cloud regional endpoints (confirm UAE)'],
                note='Anthropic lists the model on the Claude API, Amazon Bedrock, Google Cloud and Microsoft Foundry. '
                     'Regional and multi-region endpoints on Bedrock and Google Cloud cost 10% more than global. '
                     'Confirm the model is offered in AWS me-central-1 (UAE) before quoting UAE residency.')
OAI_SAAS = dict(onPrem=False, cloud=True, hybrid=False, saas=True, saasHost='OpenAI API + Microsoft Azure OpenAI', selfHost=False)
OAI_SOV = dict(uae='partial', regions=['OpenAI global', 'OpenAI UAE inference residency (eligible workspaces)', 'Azure OpenAI UAE North (confirm model)'],
               note='The default OpenAI API is global. OpenAI runs UAE inference residency for eligible workspaces, and Azure OpenAI '
                    'serves UAE North — but which GPT-6 models are in-region changes often. Confirm before quoting residency.')
GOO_SAAS = dict(onPrem=False, cloud=True, hybrid=False, saas=True, saasHost='Gemini API (AI Studio) + Google Cloud Vertex AI', selfHost=False)
GOO_SOV = dict(uae='partial', regions=['Google global endpoint', 'Vertex AI regional endpoints (confirm per model)'],
               note='Gemini 4 models launch on the global endpoint first. Regional availability on Vertex AI is added over time; '
                    'confirm a regional endpoint before assuming data stays in-country.')

NEW = [
    # ── Anthropic ──────────────────────────────────────────────
    rec(id='claude-fable-52', name='Claude Fable 5.2', prov='Anthropic', icon='🟣', clr='#8b5cf6', tasks=['LLM', 'Code', 'Vision'],
        type='commercial', featured=True,
        desc='Released 9 November 2026. Anthropic\'s highest-capability public model for the hardest, longest-running technical work. '
             'Up to 30% faster output than Fable 5.1 and 20% cheaper. Same underlying model as Claude Mythos 5.2, with cyber and biology safeguards that block less legitimate work than 5.1.',
        pricing='$8/1M in · $40/1M out (Fast mode 2x)', pIn=8.0, pOut=40.0, tier='high', ctx='1M tokens', ctxN=1000000, lat='~800ms',
        uses=['Hours-long software migrations', 'Frontier research', 'Long-horizon agents', 'Complex multi-file coding'],
        pros=['Highest publicly available Claude capability', '20% cheaper than Fable 5.1', '1M context at standard pricing'],
        cons=['Most expensive Claude tier', 'Computer use needs the computer_toolset_20260801 toolset (not on Bedrock)'],
        link='https://claude.com/changelog/claude-fable-5-2-and-mythos-5-2', scores=dict(q=100, s=76, c=36, l=92),
        deploy=ANTH_SAAS, sovereignty=ANTH_SOV, verified='✅ Verified 2026-12-21 — Claude pricing docs + Claude changelog (9 Nov 2026)'),
    rec(id='claude-mythos-52', name='Claude Mythos 5.2 (verified access)', prov='Anthropic', icon='🟣', clr='#8b5cf6', tasks=['LLM', 'Code', 'Vision'],
        type='commercial',
        desc='Same model as Fable 5.2 without the cyber and biology safeguard layer. Available only to vetted organisations in Anthropic\'s Cyber and Life Sciences Verification Programs. '
             'Claude Security now scans codebases with it, and Enterprise customers can use Claude Security without joining the programme.',
        pricing='$8/1M in · $40/1M out (verified access only)', pIn=8.0, pOut=40.0, tier='high', ctx='1M tokens', ctxN=1000000, lat='~800ms',
        uses=['Vulnerability discovery and patching', 'Life-sciences research', 'Defensive security research'],
        pros=['Anthropic reports 10.2% more vulnerabilities found than Opus 5.5 on its CVE Rediscovery eval', 'Powers Claude Security'],
        cons=['Not generally available — verification programme or Claude Security only'],
        link='https://claude.com/changelog/claude-fable-5-2-and-mythos-5-2', scores=dict(q=100, s=76, c=36, l=92),
        deploy=ANTH_SAAS, sovereignty=ANTH_SOV, verified='✅ Verified 2026-12-21 — Claude pricing docs + Claude changelog'),
    rec(id='claude-opus-55', name='Claude Opus 5.5', prov='Anthropic', icon='🟣', clr='#8b5cf6', tasks=['LLM', 'Code', 'Vision'],
        type='commercial', featured=True,
        desc='Released 22 September 2026, the first model in the Claude 5.5 family. Anthropic says it performs at the level of Fable 5.1 on most work while costing about 40% less to run than Opus 5, '
             'through a lower token price and fewer tokens per task. Writes more clearly and concisely than Opus 5.',
        pricing='$4/1M in · $20/1M out (cache read $0.20)', pIn=4.0, pOut=20.0, tier='high', ctx='1M tokens', ctxN=1000000, lat='~650ms',
        uses=['Complex agentic coding', 'Enterprise knowledge work', 'Careful-judgement tasks', 'Long-running agents'],
        pros=['Fable 5.1-level results on most work', '~40% cheaper per task than Opus 5', 'Fast mode available'],
        cons=['Released under the same cyber and bio safeguards as Fable'],
        link='https://www.anthropic.com/news/claude-opus-5-5', scores=dict(q=99, s=80, c=52, l=92),
        deploy=ANTH_SAAS, sovereignty=ANTH_SOV, verified='✅ Verified 2026-12-21 — Claude pricing docs + Anthropic announcement'),
    rec(id='claude-sonnet-55', name='Claude Sonnet 5.5', prov='Anthropic', icon='🟣', clr='#8b5cf6', tasks=['LLM', 'Code', 'Vision'],
        type='commercial', featured=True,
        desc='Released 28 September 2026. Anthropic\'s fastest Sonnet, about 30% faster than Sonnet 5 and close to Opus 5.5 on coding at half the price. '
             'The first Sonnet to ship with the cyber safeguards used on Anthropic\'s most capable models.',
        pricing='$2/1M in · $10/1M out', pIn=2.0, pOut=10.0, tier='mid', ctx='1M tokens', ctxN=1000000, lat='~450ms',
        uses=['Everyday coding', 'Well-scoped agent tasks', 'Customer-facing assistants', 'Document work'],
        pros=['Near-Opus coding at half the price', 'Fastest Sonnet yet', 'Same price as Sonnet 5'],
        cons=['Opus 5.5 still leads on the hardest reasoning'],
        link='https://www.anthropic.com/news/claude-sonnet-5-5', scores=dict(q=96, s=88, c=74, l=92),
        deploy=ANTH_SAAS, sovereignty=ANTH_SOV, verified='✅ Verified 2026-12-21 — Claude pricing docs'),
    rec(id='claude-haiku-55', name='Claude Haiku 5.5', prov='Anthropic', icon='🟣', clr='#8b5cf6', tasks=['LLM', 'Code', 'Vision'],
        type='commercial',
        desc='Replaces Claude Haiku 4.5 as Anthropic\'s fast, low-cost tier, with a 1M-token context window. Priced by prompt length: prompts over 100K input tokens are billed at 5x.',
        pricing='$0.10/1M in · $0.50/1M out (prompts ≤100K) · $0.50/$2.50 above', pIn=0.10, pOut=0.50, tier='low', ctx='1M tokens', ctxN=1000000, lat='~250ms',
        uses=['High-volume classification', 'Sub-agents', 'Real-time chat', 'Extraction'],
        pros=['Cheapest current Claude by far', '1M context', 'Large jump over Haiku 4.5 in independent tests'],
        cons=['⚠ Prompts above 100K tokens bill at 5x — the whole request'],
        link='https://platform.claude.com/docs/en/about-claude/pricing', scores=dict(q=88, s=96, c=97, l=90),
        deploy=ANTH_SAAS, sovereignty=ANTH_SOV, verified='✅ Verified 2026-12-21 — Claude pricing docs'),

    # ── OpenAI ─────────────────────────────────────────────────
    rec(id='gpt-63-astra', name='GPT-6.3 Astra', prov='OpenAI', icon='🟢', clr='#10a37f', tasks=['LLM', 'Code', 'Vision'],
        type='commercial', featured=True,
        desc='OpenAI\'s flagship, released 11 December 2026 less than a month after GPT-6.2 Astra, which drew mixed reviews. Same API price as 6.2 Astra; OpenAI says API responses are 25% faster.',
        pricing='$8/1M in · $40/1M out (≤272K) · $16/$60 above', pIn=8.0, pOut=40.0, tier='high', ctx='1.05M tokens', ctxN=1050000, lat='~700ms',
        uses=['Frontier reasoning', 'Complex coding', 'Long-running agents', 'Multimodal analysis'],
        pros=['OpenAI\'s most capable general model', '90%+ discount on cached input', 'Background-request discounts'],
        cons=['⚠ Above 272K input tokens the WHOLE request bills at $16/$60', 'Highest list price of the GPT-6 family'],
        link='https://developers.openai.com/api/docs/pricing', scores=dict(q=99, s=78, c=38, l=94),
        deploy=OAI_SAAS, sovereignty=OAI_SOV, verified='✅ Verified 2026-12-21 — OpenAI API pricing page (Standard tier)'),
    rec(id='gpt-62-sol', name='GPT-6.2 Sol', prov='OpenAI', icon='🟢', clr='#10a37f', tasks=['LLM', 'Code', 'Vision'],
        type='commercial', featured=True,
        desc='Released 17 November 2026 as the faster, lower-cost companion to Astra. In GPT-6, Sol is the middle tier, not the flagship it was in GPT-5.6.',
        pricing='$2/1M in · $10/1M out (≤272K) · $4/$15 above', pIn=2.0, pOut=10.0, tier='mid', ctx='1.05M tokens', ctxN=1050000, lat='~450ms',
        uses=['Production agents', 'Coding assistants', 'Knowledge work at scale'],
        pros=['Strong price-performance', '1.05M context', 'Cached input $0.10'],
        cons=['⚠ Long-context surcharge above 272K tokens'],
        link='https://developers.openai.com/api/docs/pricing', scores=dict(q=95, s=86, c=74, l=94),
        deploy=OAI_SAAS, sovereignty=OAI_SOV, verified='✅ Verified 2026-12-21 — OpenAI API pricing page'),
    rec(id='gpt-61-terra', name='GPT-6.1 Terra', prov='OpenAI', icon='🟢', clr='#10a37f', tasks=['LLM', 'Code', 'Vision'],
        type='commercial',
        desc='Released 26 October 2026. Sits between Sol and Luna for everyday workloads that need more than the cheapest tier.',
        pricing='$1/1M in · $5/1M out', pIn=1.0, pOut=5.0, tier='low', ctx='1.05M tokens', ctxN=1050000, lat='~350ms',
        uses=['Everyday assistants', 'RAG', 'Workflow automation'],
        pros=['Half the price of Sol', 'Same 1.05M context'],
        cons=['⚠ Long-context surcharge above 272K tokens'],
        link='https://developers.openai.com/api/docs/pricing', scores=dict(q=90, s=90, c=86, l=92),
        deploy=OAI_SAAS, sovereignty=OAI_SOV, verified='✅ Verified 2026-12-21 — OpenAI API pricing page'),
    rec(id='gpt-6-luna', name='GPT-6 Luna', prov='OpenAI', icon='🟢', clr='#10a37f', tasks=['LLM', 'Code', 'Vision'],
        type='commercial',
        desc='Released 22 September 2026. OpenAI\'s cheapest current model and its named replacement for GPT-4o, GPT-4.1 and GPT-4.1 mini, which leave the API on 14 January 2027.',
        pricing='$0.10/1M in · $0.50/1M out', pIn=0.10, pOut=0.50, tier='low', ctx='1.05M tokens', ctxN=1050000, lat='~200ms',
        uses=['High-volume tasks', 'Classification', 'GPT-4o migration target', 'Sub-agents'],
        pros=['Very low price', '1.05M context', 'Official GPT-4o / 4.1 replacement'],
        cons=['Tool-call and long-prompt behaviour differ from GPT-4o — test before migrating'],
        link='https://developers.openai.com/api/docs/pricing', scores=dict(q=84, s=96, c=98, l=90),
        deploy=OAI_SAAS, sovereignty=OAI_SOV, verified='✅ Verified 2026-12-21 — OpenAI API pricing + deprecations pages'),
    rec(id='gpt-6-cyber', name='GPT-6 Cyber (trusted access)', prov='OpenAI', icon='🟢', clr='#10a37f', tasks=['LLM', 'Code'],
        type='commercial',
        desc='OpenAI\'s cybersecurity model for finding exploitable vulnerabilities and developing fixes. Available through Daybreak Red (invitation only) under Trusted Access for Cyber, and to eligible Amazon Bedrock customers. '
             'OpenAI reports 40.3% vulnerability recall against 32.0% for GPT-6 Astra.',
        pricing='$20/1M in · $100/1M out (trusted access only)', pIn=20.0, pOut=100.0, tier='high', ctx='Long context', ctxN=1050000, lat='~900ms',
        uses=['Vulnerability discovery', 'Exploit validation', 'Patch development', 'Authorised red teaming'],
        pros=['Specialist cyber training', 'Fewer refusals for authorised work'],
        cons=['Invitation and verification required', 'Must not be used for customer-facing or third-party traffic'],
        link='https://openai.com/daybreak/', scores=dict(q=98, s=70, c=10, l=80),
        deploy=OAI_SAAS, sovereignty=dict(OAI_SOV, uae='partial'), verified='✅ Verified 2026-12-21 — OpenAI API pricing page + Daybreak access docs'),

    # ── Google ─────────────────────────────────────────────────
    rec(id='gemini-4-carbon', name='Gemini 4 Carbon', prov='Google', icon='🔵', clr='#4285f4', tasks=['LLM', 'Code', 'Vision'],
        type='commercial', featured=True,
        desc='Google\'s strongest Gemini 4 model for complex, long-horizon tasks, available since 10 November 2026. Introductory $2/$10 pricing ended 30 November.',
        pricing='$4/1M in · $20/1M out (from 1 Dec 2026)', pIn=4.0, pOut=20.0, tier='high', ctx='1M tokens (shared in/out)', ctxN=1048576, lat='~900ms',
        uses=['Hardest long-horizon work', 'Scientific research', 'Complex coding'],
        pros=['Google\'s top capability', '95% discount on cached input'],
        cons=['Price doubled after the introductory window', 'One 1M budget shared by input, thinking and output'],
        link='https://ai.google.dev/gemini-api/docs/pricing', scores=dict(q=99, s=72, c=50, l=94),
        deploy=GOO_SAAS, sovereignty=GOO_SOV, verified='✅ Verified 2026-12-21 — Gemini API pricing (via launch coverage of Google\'s pricing table)'),
    rec(id='gemini-4-argon', name='Gemini 4 Argon', prov='Google', icon='🔵', clr='#4285f4', tasks=['LLM', 'Code', 'Vision'],
        type='commercial',
        desc='First Gemini 4 model, released to cyber defenders first and then to the Gemini API on 13 October 2026. Google positions it for most software engineering and knowledge work.',
        pricing='$4/1M in · $20/1M out (from 1 Dec 2026)', pIn=4.0, pOut=20.0, tier='high', ctx='1M tokens', ctxN=1048576, lat='~900ms',
        uses=['Software engineering', 'Knowledge work', 'Analysis'],
        pros=['Lower token use than Carbon', 'Batch at half price'],
        cons=['Artificial Analysis measured high output-token use'],
        link='https://ai.google.dev/gemini-api/docs/pricing', scores=dict(q=98, s=72, c=50, l=94),
        deploy=GOO_SAAS, sovereignty=GOO_SOV, verified='✅ Verified 2026-12-21 — Gemini API pricing / launch coverage'),
    rec(id='gemini-4-neon', name='Gemini 4 Neon', prov='Google', icon='🔵', clr='#4285f4', tasks=['LLM', 'Code', 'Vision'],
        type='commercial', featured=True,
        desc='Released 18 November 2026 as the middle Gemini 4 tier. Google says it finishes most tasks about three times faster than Carbon at roughly 60% lower cost.',
        pricing='$3/1M in · $15/1M out', pIn=3.0, pOut=15.0, tier='mid', ctx='1M tokens', ctxN=1048576, lat='~500ms',
        uses=['Complex coding', 'Financial analysis', 'Enterprise workflows'],
        pros=['Near-Carbon quality, faster', '25% cheaper than Carbon since 1 Dec'],
        cons=['Paid tier only'],
        link='https://ai.google.dev/gemini-api/docs/pricing', scores=dict(q=96, s=84, c=66, l=94),
        deploy=GOO_SAAS, sovereignty=GOO_SOV, verified='✅ Verified 2026-12-21 — launch coverage of Gemini API pricing'),
    rec(id='gemini-4-hydrogen', name='Gemini 4 Hydrogen', prov='Google', icon='🔵', clr='#4285f4', tasks=['LLM', 'Code', 'Vision'],
        type='commercial',
        desc='Released 12 November 2026. Fast, cost-efficient Gemini 4 model adapted from Carbon, for everyday coding and agent workflows. Also on the Gemini API free tier.',
        pricing='$1.50/1M in · $7.50/1M out', pIn=1.5, pOut=7.5, tier='mid', ctx='1M tokens', ctxN=1048576, lat='~300ms',
        uses=['Everyday coding', 'Agent sub-tasks', 'High-throughput automation'],
        pros=['Free tier available', 'Flat pricing across prompt length'],
        cons=['No explicit caching', 'Text output only', 'Free-tier content may be used to improve Google products'],
        link='https://deepmind.google/models/model-cards/gemini-4-hydrogen/', scores=dict(q=92, s=94, c=82, l=92),
        deploy=GOO_SAAS, sovereignty=GOO_SOV, verified='✅ Verified 2026-12-21 — DeepMind model card + Gemini API pricing coverage'),
    rec(id='gemini-38-flash', name='Gemini 3.8 Flash', prov='Google', icon='🔵', clr='#4285f4', tasks=['LLM', 'Code', 'Vision'],
        type='commercial',
        desc='GA 2 September 2026. Low-cost Flash model; Vertex AI lists introductory pricing through 31 December 2026.',
        pricing='$0.75/1M in · $3.75/1M out (introductory to 31 Dec 2026)', pIn=0.75, pOut=3.75, tier='low', ctx='1M tokens', ctxN=1048576, lat='~250ms',
        uses=['High-volume chat', 'Summarisation', 'CodeMender sub-tasks'],
        pros=['Low price', 'Long context'],
        cons=['⚠ Introductory price ends 31 Dec 2026 — check the new rate before budgeting'],
        link='https://cloud.google.com/vertex-ai/generative-ai/pricing', scores=dict(q=86, s=95, c=92, l=92),
        deploy=GOO_SAAS, sovereignty=GOO_SOV, verified='✅ Verified 2026-12-21 — Vertex AI pricing page'),

    # ── SpaceXAI (xAI) ─────────────────────────────────────────
    rec(id='grok-47', name='Grok 4.7', prov='xAI', icon='⚡', clr='#eab308', tasks=['LLM', 'Code', 'Vision'],
        type='commercial', featured=True,
        desc='Released 21 September 2026 by SpaceXAI (formerly xAI). Larger base model and a longer reinforcement-learning run than Grok 4.6, at the same price. Select cybersecurity partners get invite-only access to its red-team capabilities.',
        pricing='$2/1M in · $6/1M out (Fast tier 2x)', pIn=2.0, pOut=6.0, tier='mid', ctx='500K tokens', ctxN=500000, lat='~500ms',
        uses=['Agentic coding', 'Knowledge work', 'Long-running agents'],
        pros=['Frontier-adjacent at mid-tier price', 'Available in Cursor and Grok Build'],
        cons=['High token consumption can erase the price advantage', 'No UAE region'],
        link='https://x.ai/blog/grok-4-7', scores=dict(q=96, s=84, c=84, l=80),
        deploy=dict(onPrem=False, cloud=True, hybrid=False, saas=True, saasHost='SpaceXAI API + Grok Build + Cursor + cloud partners', selfHost=False),
        sovereignty=dict(uae='unavailable', regions=['US (SpaceXAI infrastructure)', 'Google Cloud global endpoint'],
                         note='No UAE region. Confirm processing location and retention with SpaceXAI before regulated use.'),
        verified='✅ Verified 2026-12-21 — SpaceXAI announcement + launch coverage'),

    # ── Microsoft ──────────────────────────────────────────────
    rec(id='mai-transcribe-1', name='MAI-Transcribe-1', prov='Microsoft', icon='🔷', clr='#38bdf8', tasks=['STT'], type='commercial',
        langs=['English', 'Arabic', 'Chinese', 'Spanish', 'French', 'German', 'Italian', 'Portuguese', 'Japanese', 'Korean', 'Hindi'],
        desc='Microsoft AI\'s first-party transcription model on Microsoft Foundry, covering 25 languages. Microsoft says it is 2.5x faster than its Azure Fast offering.',
        pricing='From $0.36/hour', pIn=0, pOut=0, pPerMin=0.006, tier='low', ctx='Audio', ctxN=0, params='Proprietary', lat='Batch / fast',
        uses=['Meeting transcription', 'Call analytics', 'Multilingual captioning'],
        pros=['Very low price per hour', 'Foundry governance and RBAC'],
        cons=['Launched US-first — confirm Foundry region availability'],
        link='https://microsoft.ai/news/today-were-announcing-3-new-world-class-mai-models-available-in-foundry/', scores=dict(q=88, s=92, c=96, l=82),
        deploy=dict(onPrem=False, cloud=True, hybrid=False, saas=True, saasHost='Microsoft Foundry + MAI Playground', selfHost=False),
        sovereignty=dict(uae='partial', regions=['Microsoft Foundry (US first)'], note='Launched in the US first. Check Foundry region availability before assuming UAE North.'),
        bench=dict(NOBENCH, domains=dict(healthcare=4, finance=4, legal=4, retail=3, education=4, government=4, manufacturing=3, technology=4)),
        verified='✅ Verified 2026-12-21 — Microsoft AI announcement (pricing)'),
    rec(id='mai-voice-1', name='MAI-Voice-1', prov='Microsoft', icon='🔷', clr='#38bdf8', tasks=['TTS'], type='commercial',
        langs=['English', 'Spanish', 'French', 'German', 'Italian', 'Portuguese', 'Chinese', 'Japanese'],
        desc='Microsoft AI\'s speech-generation model with custom voice creation from a few seconds of audio. Generates 60 seconds of audio in about one second.',
        pricing='From $22/1M characters', pIn=0, pOut=0, pPerChar=0.000022, tier='low', ctx='Text', ctxN=0, params='Proprietary', lat='Very fast',
        uses=['Voice agents', 'Narration', 'Custom brand voices'],
        pros=['Custom voice from a short sample', 'Foundry enterprise controls'],
        cons=['Custom voice needs strong consent and misuse controls', 'Launched US-first'],
        link='https://microsoft.ai/news/today-were-announcing-3-new-world-class-mai-models-available-in-foundry/', scores=dict(q=86, s=95, c=88, l=74),
        deploy=dict(onPrem=False, cloud=True, hybrid=False, saas=True, saasHost='Microsoft Foundry + MAI Playground', selfHost=False),
        sovereignty=dict(uae='partial', regions=['Microsoft Foundry (US first)'], note='Launched in the US first. Check Foundry region availability before assuming UAE North.'),
        bench=dict(NOBENCH, domains=dict(healthcare=3, finance=3, legal=2, retail=4, education=4, government=3, manufacturing=2, technology=4)),
        verified='✅ Verified 2026-12-21 — Microsoft AI announcement (pricing)'),

    # ── AWS ────────────────────────────────────────────────────
    rec(id='amazon-ergo', name='Amazon Ergo-1.0', prov='AWS', icon='🟠', clr='#f97316', tasks=['LLM', 'Code'], type='open-source', featured=True,
        desc='Amazon\'s first open-weight model, launched 1 December 2026 at re:Invent for software engineering and agent work. 1.1T-parameter mixture-of-experts with 55B active parameters; weights on Hugging Face.',
        pricing='$1/1M in · $3/1M out on Bedrock (Global) · US-only profile +10% · weights free', pIn=1.0, pOut=3.0, tier='low',
        ctx='1M tokens', ctxN=1000000, params='1.1T (55B active)', lat='~400ms',
        uses=['Agentic coding', 'Professional work', 'Self-hosted coding agents'],
        pros=['Open weights from a US hyperscaler', 'Low Bedrock price', 'Cached reads $0.03'],
        cons=['Bedrock serves it only via cross-Region inference — no in-Region option', 'Text only', 'Custom licence — read the terms'],
        link='https://aws.amazon.com/bedrock/pricing/', scores=dict(q=93, s=86, c=94, l=84),
        deploy=dict(onPrem=True, cloud=True, hybrid=True, saas=True, saasHost='Amazon Bedrock (cross-Region inference)', selfHost=True),
        sovereignty=dict(uae='selfhost', regions=['Bedrock Global / US cross-Region profiles', 'Self-host: open weights'],
                         note='On Bedrock, Ergo runs only through cross-Region inference, so requests can be served outside the UAE. Self-hosting the open weights is the route to in-country processing.'),
        verified='✅ Verified 2026-12-21 — Bedrock model card / pricing (via launch coverage)'),

    # ── Meta ───────────────────────────────────────────────────
    rec(id='muse-spark-open', name='Muse Spark Open', prov='Meta', icon='🦙', clr='#8b5cf6', tasks=['LLM', 'Code', 'Vision'], type='open-source',
        desc='Meta\'s open-weight Muse model for coding and agent workflows, released alongside its closed Muse Wonder API. Meta has moved its frontier work from Llama to the paid Muse line; this is the open option.',
        pricing='Free weights · hosted from $1.25/1M in · $4.25/1M out', pIn=1.25, pOut=4.25, tier='low', ctx='1M tokens', ctxN=1000000, params='816B (42B active)', lat='~500ms',
        uses=['Self-hosted coding agents', 'Fine-tuning', 'Air-gapped deployments'],
        pros=['Strong open model from outside China', 'Runs on your own GPUs'],
        cons=['Muse Model License: commercial use capped at $20M revenue; "Built with Muse Spark Open" attribution required'],
        link='https://developer.meta.com/ai/products/meta-model-api/', scores=dict(q=90, s=80, c=94, l=86),
        deploy=dict(onPrem=True, cloud=True, hybrid=True, saas=True, saasHost='Together AI, Fireworks, Groq, Baseten', selfHost=True),
        sovereignty=dict(uae='selfhost', regions=['Self-host: on-premises or UAE cloud'], note='Open weights — deploy in-country. Check the licence revenue cap before commercial use.'),
        verified='⚠ Partially verified 2026-12-21 — licence from DeepLearning.AI; hosted price from Together AI listing'),

    # ── DeepSeek ───────────────────────────────────────────────
    rec(id='deepseek-v41-flash', name='DeepSeek V4.1 Flash', prov='DeepSeek', icon='🔬', clr='#38bdf8', tasks=['LLM', 'Code'], type='open-source', featured=True,
        desc='Latest checkpoint (V4.1-Flash-1214) released 14 December 2026 with stronger computer use and parallel tool calls. Trained on NVIDIA and Huawei Ascend chips. Served as deepseek-flash; weights on Hugging Face under MIT.',
        pricing='$0.15/1M in · $0.60/1M out (off-peak) · peak rates higher', pIn=0.15, pOut=0.60, tier='low', ctx='1M tokens', ctxN=1000000, params='763B', lat='~400ms',
        uses=['Low-cost agents', 'Coding', 'Self-hosted reasoning'],
        pros=['MIT licence', 'Very low API price', 'Cache hits from $0.003'],
        cons=['API served from China — several governments restrict DeepSeek apps', 'Peak-hour pricing doubles input cost'],
        link='https://api-docs.deepseek.com/quick_start/pricing', scores=dict(q=91, s=84, c=98, l=84),
        deploy=dict(onPrem=True, cloud=True, hybrid=True, saas=True, saasHost='DeepSeek API + OpenRouter', selfHost=True),
        sovereignty=dict(uae='selfhost', regions=['DeepSeek API (China)', 'Self-host: open weights'],
                         note='Use the MIT-licensed weights on your own infrastructure for residency. Check your sector regulator\'s position on DeepSeek before using its hosted API.'),
        verified='✅ Verified 2026-12-21 — DeepSeek pricing docs + release notes'),

    # ── Alibaba ────────────────────────────────────────────────
    rec(id='qwen4-max', name='Qwen4-Max', prov='Alibaba Cloud', icon='☁️', clr='#f97316', tasks=['LLM', 'Code', 'Vision'], type='commercial', featured=True,
        desc='Released 16 November 2026. 2.4T-parameter mixture-of-experts (71B active) with native vision and a 1M-token context. API-only; Alibaba says smaller Qwen4 models will get open weights.',
        pricing='$1.50/1M in · $4.50/1M out (cached $0.075)', pIn=1.5, pOut=4.5, tier='low', ctx='1M tokens', ctxN=1000000, params='2.4T (71B active)', lat='~500ms',
        uses=['Agentic coding', 'Multilingual enterprise work', 'Chinese-language workloads'],
        pros=['Near-frontier at low price', 'Strong Chinese and multilingual'],
        cons=['Closed weights, unlike earlier Qwen flagships'],
        link='https://www.alibabacloud.com/help/en/model-studio/model-pricing', scores=dict(q=94, s=82, c=92, l=92),
        deploy=dict(onPrem=False, cloud=True, hybrid=False, saas=True, saasHost='Alibaba Cloud Model Studio / QwenCloud', selfHost=False),
        sovereignty=dict(uae='partial', regions=['Model Studio Singapore', 'Model Studio US (Virginia)'],
                         note='Priced in Singapore and US Virginia scopes. No UAE region confirmed.'),
        verified='✅ Verified 2026-12-21 — Alibaba Cloud Model Studio pricing (via launch coverage)'),
    rec(id='qwen4-35b-a3b', name='Qwen4-35B-A3B', prov='Alibaba Cloud', icon='☁️', clr='#f97316', tasks=['LLM', 'Vision'], type='open-source',
        desc='Small open-weight Qwen4 model (35B total, 3B active) under Apache 2.0 for long-context multimodal apps on modest hardware.',
        pricing='Free weights · hosted $0.06/1M in · $0.36/1M out', pIn=0.06, pOut=0.36, tier='low', ctx='Long context', ctxN=262144, params='35B (3B active)', lat='~150ms',
        uses=['Edge and on-prem assistants', 'Multimodal extraction', 'Fine-tuning'],
        pros=['Apache 2.0', 'Runs on a single GPU'],
        cons=['Far below Qwen4-Max on hard tasks'],
        link='https://qwen.ai/', scores=dict(q=80, s=94, c=99, l=88),
        deploy=dict(onPrem=True, cloud=True, hybrid=True, saas=True, saasHost='QwenCloud', selfHost=True),
        sovereignty=dict(uae='selfhost', regions=['Self-host: on-premises or UAE cloud'], note='Open weights under Apache 2.0 — deploy in-country.'),
        verified='⚠ Partially verified 2026-12-21 — single secondary source for hosted price'),

    # ── Moonshot AI ────────────────────────────────────────────
    rec(id='kimi-k31-pro', name='Kimi K3.1 Pro', prov='Moonshot AI', icon='🌙', clr='#6366f1', tasks=['LLM', 'Code', 'Vision'], type='commercial',
        desc='Released 23 October 2026 as a post-trained Kimi K3 (2.8T parameters). About a third cheaper than K3. Moonshot announced open weights for 4 November and says it removed cyber data from the open release.',
        pricing='$2/1M in · $10/1M out (Highspeed 2x)', pIn=2.0, pOut=10.0, tier='mid', ctx='1M tokens', ctxN=1048576, params='2.8T (104B active)', lat='~600ms',
        uses=['Agentic coding', 'Financial research', '3D workflows'],
        pros=['Near-frontier at half Opus 5.5 price', 'Open-weight route announced'],
        cons=['Confirm the open weights are published on Hugging Face before planning self-host'],
        link='https://platform.moonshot.ai/', scores=dict(q=95, s=80, c=82, l=86),
        deploy=dict(onPrem=False, cloud=True, hybrid=False, saas=True, saasHost='Kimi API + OpenRouter', selfHost=False),
        sovereignty=dict(uae='partial', regions=['Kimi API (China)'], note='Hosted API is outside the UAE. Self-host only once the weights are confirmed released.'),
        verified='⚠ Partially verified 2026-12-21 — Moonshot pricing via launch coverage'),
    rec(id='kimi-k3', name='Kimi K3', prov='Moonshot AI', icon='🌙', clr='#6366f1', tasks=['LLM', 'Code', 'Vision'], type='open-source',
        desc='Released 16 July 2026 as the largest open-weight model to date (2.8T parameters). Full weights published 27 July 2026 under the custom Kimi K3 License.',
        pricing='Free weights · API $3/1M in · $15/1M out', pIn=3.0, pOut=15.0, tier='mid', ctx='1M tokens', ctxN=1048576, params='2.8T', lat='~700ms',
        uses=['Self-hosted frontier-class agents', 'Research'],
        pros=['Largest open-weight model', 'Self-hostable'],
        cons=['Needs a large GPU cluster', 'Custom licence — review before commercial use'],
        link='https://openrouter.ai/moonshotai/kimi-k3', scores=dict(q=93, s=70, c=80, l=86),
        deploy=dict(onPrem=True, cloud=True, hybrid=True, saas=True, saasHost='Kimi API + OpenRouter', selfHost=True),
        sovereignty=dict(uae='selfhost', regions=['Self-host: on-premises or UAE cloud'], note='Open weights — deploy in-country.'),
        verified='✅ Verified 2026-12-21 — Moonshot release + Tom\'s Hardware / The Decoder'),

    # ── UAE ────────────────────────────────────────────────────
    rec(id='falcon-h1-arabic', name='Falcon-H1 Arabic (3B/7B/34B)', prov='TII UAE', icon='🇦🇪', clr='#22c55e', tasks=['LLM'], type='open-source', featured=True,
        langs=['Arabic', 'English'],
        desc='Released January 2026 by Abu Dhabi\'s Technology Innovation Institute on a hybrid Mamba-Transformer design. Tops the Open Arabic LLM Leaderboard; the 34B outscores 70B-class models.',
        pricing='Free (self-host)', pIn=0, pOut=0, tier='free', ctx='See model card', ctxN=0, params='3B / 7B / 34B', lat='~150ms',
        uses=['Arabic assistants', 'Government services', 'Arabic document work'],
        pros=['Leading open Arabic model', 'Built in Abu Dhabi', 'Small sizes run on modest GPUs'],
        cons=['Falcon licence — review terms'],
        link='https://huggingface.co/tiiuae', scores=dict(q=86, s=92, c=100, l=70),
        deploy=dict(onPrem=True, cloud=True, hybrid=True, saas=False, saasHost='Self-host / Hugging Face', selfHost=True),
        sovereignty=dict(uae='selfhost', regions=['Self-host: On-premises UAE'], note='UAE-built open model. Deploy on UAE infrastructure for full residency.'),
        bench=dict(NOBENCH, domains=dict(healthcare=3, finance=4, legal=4, retail=3, education=5, government=5, manufacturing=3, technology=4)),
        verified='✅ Verified 2026-12-21 — TII press release'),
    rec(id='falcon-emirati', name='Falcon-Emirati 7B', prov='TII UAE', icon='🇦🇪', clr='#22c55e', tasks=['LLM'], type='open-source',
        langs=['Arabic', 'English'],
        desc='Released 7 October 2026. A 7B model built for Emirati Arabic dialect, idiom and cultural context; TII reports 84.83% on the Alyah Emirati benchmark.',
        pricing='Free (self-host)', pIn=0, pOut=0, tier='free', ctx='See model card', ctxN=0, params='7B', lat='~120ms',
        uses=['Emirati-dialect chat', 'Citizen services', 'Local media'],
        pros=['Only open model tuned for Emirati dialect'],
        cons=['Narrow focus'],
        link='https://www.wam.ae/en/article/c2mg25j-tii-launches-falcon-emirati-alongside-new-arabic', scores=dict(q=78, s=95, c=100, l=60),
        deploy=dict(onPrem=True, cloud=True, hybrid=True, saas=False, saasHost='Self-host', selfHost=True),
        sovereignty=dict(uae='selfhost', regions=['Self-host: On-premises UAE'], note='UAE-built open model for in-country deployment.'),
        bench=dict(NOBENCH, domains=dict(healthcare=3, finance=3, legal=3, retail=3, education=4, government=5, manufacturing=2, technology=3)),
        verified='✅ Verified 2026-12-21 — WAM'),
    rec(id='k2-think-v2', name='K2 Think V2 (70B)', prov='MBZUAI IFM', icon='🇦🇪', clr='#22c55e', tasks=['LLM', 'Code'], type='open-source',
        desc='Released 27 January 2026 by MBZUAI\'s Institute of Foundation Models with G42 and Cerebras. A 70B reasoning system on the K2-V2 base, open across pre-training, data and weights.',
        pricing='Free (self-host) · hosted at k2think.ai', pIn=0, pOut=0, tier='free', ctx='Long context', ctxN=0, params='70B', lat='Very fast on Cerebras',
        uses=['Maths and science reasoning', 'Sovereign research', 'Reproducible AI'],
        pros=['Fully open and reproducible', 'UAE-built'],
        cons=['Behind frontier models on general knowledge'],
        link='https://mbzuai.ac.ae/news/mbzuai-launches-k2-think-v2-uaes-fully-sovereign-next-generation-reasoning-system/', scores=dict(q=84, s=96, c=100, l=72),
        deploy=dict(onPrem=True, cloud=True, hybrid=True, saas=True, saasHost='k2think.ai (Cerebras)', selfHost=True),
        sovereignty=dict(uae='selfhost', regions=['Self-host: On-premises UAE'], note='Fully open UAE model — deploy in-country.'),
        verified='✅ Verified 2026-12-21 — MBZUAI / WAM'),
]

ids_present = set(re.findall(r"\{id:'([^']+)'", block))
for r in NEW:
    assert r['id'] not in ids_present, r['id']

js = ',\n\n'.join(json.dumps(r, ensure_ascii=False) for r in NEW)
block = block.replace('const M=[', 'const M=[\n' + js + ',\n', 1)

src = head + block + tail

# remap retired IDs used in country recommendations etc.
src = src.replace("""  'bloom':'falcon3-40b',
};""", """  'bloom':'falcon3-40b',
  // 2026-12-21 retirements
  'claude-fable-5':'claude-fable-52', 'claude-mythos-5':'claude-mythos-52',
  'o3':'gpt-62-sol', 'o4-mini':'gpt-6-luna', 'gpt41-nano':'gpt-6-luna', 'codex':'gpt-63-astra',
  'gemini25':'gemini-4-neon', 'gemini20-flash':'gemini-38-flash',
  'deepseek-v3':'deepseek-v41-flash', 'deepseek-r1':'deepseek-v41-flash',
};""", 1)
assert "'claude-fable-5':'claude-fable-52'" in src

open(PATH, 'w').write(src)
print(f"removed {len(REMOVE)}, flagged {len(FLAGS)}, added {len(NEW)}")
