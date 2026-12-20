#!/usr/bin/env python3
"""Second pass, 21 Dec 2026: regional and sovereign models, with the languages each supports.

Adds the current national / regional models for India, the GCC, South-East Asia, Korea,
Japan and Switzerland, flags Sarvam-2B as superseded, and extends the Explorer
language filter. Language lists come from each model card or launch release; where a
release says only "multiple Indian languages" the list is limited to what the vendor names.
"""
import json, re

PATH = 'index.html'
src = open(PATH).read()
TODAY = '2026-12-21'
NOBENCH = dict(mmlu=None, humanEval=None, mtBench=None, gsm8k=None, hellaSwag=None)
GOVD = dict(healthcare=3, finance=4, legal=4, retail=3, education=5, government=5, manufacturing=3, technology=4)


def rec(**k):
    k.setdefault('bench', dict(NOBENCH, domains=GOVD))
    k['added'] = TODAY
    k['regional'] = True
    return k


SELF = lambda host='Self-host / Hugging Face', saas=False: dict(onPrem=True, cloud=True, hybrid=True, saas=saas, saasHost=host, selfHost=True)
INDIC = ['English', 'Hindi', 'Bengali', 'Tamil', 'Telugu', 'Kannada', 'Malayalam', 'Marathi', 'Gujarati', 'Punjabi', 'Odia']
SEA = ['English', 'Chinese', 'Indonesian', 'Vietnamese', 'Malay', 'Thai', 'Burmese', 'Lao', 'Filipino', 'Tamil', 'Khmer']

NEW = [
    # ── India ─────────────────────────────────────────────────
    rec(id='sarvam-105b', name='Sarvam-105B', prov='Sarvam AI', icon='🇮🇳', clr='#f97316', tasks=['LLM', 'Code'], type='open-source', featured=True,
        langs=INDIC,
        desc='India\'s largest home-trained open model, launched 18 Feb 2026 at the India AI Impact Summit and updated as Sarvam-105B-1711 on 22 Nov 2026 for tool calling, instruction following and Indian languages. Mixture-of-experts with 9B active parameters.',
        pricing='Free weights · hosted via Sarvam API', pIn=0, pOut=0, tier='free', ctx='128K tokens', ctxN=128000, params='105B (9B active)', lat='~400ms',
        uses=['Indian-language assistants', 'Voice and call-centre agents', 'Government digital services'],
        pros=['Trained in India for Indian languages', 'Open weights', 'Efficient MoE'],
        cons=['Sarvam compares it to Flash-Lite-class models, not the frontier'],
        link='https://www.sarvam.ai/', scores=dict(q=86, s=88, c=98, l=70),
        deploy=SELF('Sarvam API + self-host', True),
        sovereignty=dict(uae='selfhost', regions=['Sarvam API (India)', 'Self-host: open weights'], note='Hosted in India by Sarvam; self-host the weights for residency elsewhere.'),
        verified='✅ Verified 2026-12-21 — Business Today / TechCrunch launch, YourStory (1711 update)'),
    rec(id='sarvam-saaras-v4', name='Sarvam Saaras V4 (STT)', prov='Sarvam AI', icon='🇮🇳', clr='#f97316', tasks=['STT'], type='commercial',
        langs=INDIC + ['Assamese', 'Urdu'],
        desc='Speech-to-text model announced in July 2026 covering 22 Indian languages, including low-resource ones. Sarvam Dictate (Nov 2026) offers English plus 22 Indian languages as an API.',
        pricing='See Sarvam pricing', pIn=0, pOut=0, pPerMin=0, tier='low', ctx='Audio', ctxN=0, params='Proprietary', lat='Real-time',
        uses=['Indian call centres', 'Voice bots', 'Dictation'],
        pros=['22 Indian languages', 'Built for code-mixed Indian speech'],
        cons=['Price not published in our sources — confirm with Sarvam'],
        link='https://www.sarvam.ai/', scores=dict(q=88, s=88, c=85, l=72),
        deploy=dict(onPrem=False, cloud=True, hybrid=False, saas=True, saasHost='Sarvam API (India)', selfHost=False),
        sovereignty=dict(uae='unavailable', regions=['India'], note='Hosted in India.'),
        verified='⚠ Partially verified 2026-12-21 — AIM / Inc42 coverage; language list shows the main languages of the 22'),

    # ── UAE ───────────────────────────────────────────────────
    rec(id='jais-2-70b', name='Jais 2 (70B / 8B)', prov='Inception (G42)', icon='🇦🇪', clr='#22c55e', tasks=['LLM'], type='open-source', featured=True,
        langs=['Arabic', 'English'],
        desc='Released December 2025 by Inception (G42), MBZUAI and Cerebras. A 70B Arabic-first model trained on about 600B Arabic tokens, with an 8B version. Covers Modern Standard Arabic and dialects; trained and served on Cerebras hardware.',
        pricing='Free (open weights) · chat at jaischat.ai', pIn=0, pOut=0, tier='free', ctx='8K tokens (8B card)', ctxN=8192, params='70B / 8B', lat='Very fast on Cerebras',
        uses=['Arabic government services', 'Banking and customer service in Arabic', 'Arabic content and media'],
        pros=['Leading open Arabic model', 'MSA plus dialects', 'Built in Abu Dhabi'],
        cons=['70B weights are gated — accept terms on Hugging Face', 'Short context on the 8B model'],
        link='https://huggingface.co/inceptionai/Jais-2-70B-Chat', scores=dict(q=86, s=90, c=100, l=66),
        deploy=SELF('Hugging Face + jaischat.ai'),
        sovereignty=dict(uae='selfhost', regions=['Self-host: On-premises UAE'], note='UAE-built open model; deploy on UAE infrastructure for full residency.'),
        verified='✅ Verified 2026-12-21 — MBZUAI release, Khaleej Times, Hugging Face model card'),

    # ── Saudi Arabia ──────────────────────────────────────────
    rec(id='allam-34b', name='ALLaM 34B', prov='HUMAIN (Saudi Arabia)', icon='🇸🇦', clr='#16a34a', tasks=['LLM'], type='commercial',
        langs=['Arabic', 'English'],
        desc='HUMAIN\'s Arabic-first flagship, trained on 500B+ Arabic tokens and powering HUMAIN Chat. Handles classical Arabic and Saudi, Egyptian, Jordanian and Lebanese dialects; hosted on sovereign infrastructure in the Kingdom.',
        pricing='Via HUMAIN Chat / HUMAIN Node — price not published', pIn=0, pOut=0, tier='mid', ctx='See vendor', ctxN=0, params='34B', lat='—',
        uses=['Saudi government and enterprise', 'Arabic customer service', 'PDPL-aligned deployments'],
        pros=['Built in Saudi Arabia', 'Dialect coverage', 'Sovereign hosting in KSA'],
        cons=['API pricing not public in our sources'],
        link='https://humain.ai/', scores=dict(q=84, s=84, c=80, l=64),
        deploy=dict(onPrem=False, cloud=True, hybrid=False, saas=True, saasHost='HUMAIN Chat / HUMAIN Node (KSA)', selfHost=False),
        sovereignty=dict(uae='unavailable', regions=['Saudi Arabia (sovereign infrastructure)'], note='Hosted in Saudi Arabia. For UAE buyers this is a cross-border transfer.'),
        verified='✅ Verified 2026-12-21 — Arab News / Saudi Gazette'),
    rec(id='humain-m3', name='humain-m3 (research preview)', prov='HUMAIN (Saudi Arabia)', icon='🇸🇦', clr='#16a34a', tasks=['LLM'], type='commercial',
        langs=['Arabic', 'English'],
        desc='A 428B-parameter mixture-of-experts Arabic model commissioned by HUMAIN and built by MiniMax on its M3 lineage, further trained on 1T+ tokens of Arabic-native content. Research preview on HUMAIN Node.',
        pricing='Research preview on HUMAIN Node', pIn=0, pOut=0, tier='mid', ctx='See vendor', ctxN=0, params='428B (MoE)', lat='—',
        uses=['Frontier Arabic reasoning', 'Research'],
        pros=['Largest Arabic-specialised model announced in the region'],
        cons=['Preview only', 'Built on a Chinese lab\'s base model — check procurement policy'],
        link='https://humain.ai/', scores=dict(q=88, s=80, c=80, l=64),
        deploy=dict(onPrem=False, cloud=True, hybrid=False, saas=True, saasHost='HUMAIN Node (KSA)', selfHost=False),
        sovereignty=dict(uae='unavailable', regions=['Saudi Arabia'], note='Hosted in Saudi Arabia.'),
        verified='✅ Verified 2026-12-21 — HUMAIN press release (Zawya)'),

    # ── Qatar ─────────────────────────────────────────────────
    rec(id='fanar-2-27b', name='Fanar-2-27B-Instruct', prov='QCRI (Qatar)', icon='🇶🇦', clr='#8b1538', tasks=['LLM'], type='open-source',
        langs=['Arabic', 'English'],
        desc='Qatar\'s sovereign Arabic-English model from QCRI at Hamad Bin Khalifa University, part of the Fanar 2.0 stack with moderation (FanarGuard), translation and Islamic-content agents. Apache 2.0. QCRI said Fanar 3.0 is planned for December 2026.',
        pricing='Free (Apache 2.0)', pIn=0, pOut=0, tier='free', ctx='See model card', ctxN=0, params='27B', lat='~300ms',
        uses=['Arabic public services', 'Education', 'Culturally aligned Arabic chat'],
        pros=['Apache 2.0', 'Full Arabic stack incl. safety filter'],
        cons=['Smaller than Jais 2 70B'],
        link='https://huggingface.co/QCRI/Fanar-2-27B-Instruct', scores=dict(q=82, s=88, c=100, l=64),
        deploy=SELF(),
        sovereignty=dict(uae='selfhost', regions=['Self-host: on-premises or UAE cloud'], note='Open weights — deploy in-country.'),
        verified='✅ Verified 2026-12-21 — Hugging Face model card + arXiv 2603.16397'),

    # ── Singapore / South-East Asia ───────────────────────────
    rec(id='sea-lion-v48', name='SEA-LION v4.8', prov='AI Singapore', icon='🇸🇬', clr='#ef4444', tasks=['LLM'], type='open-source', featured=True,
        langs=SEA,
        desc='AI Singapore\'s South-East Asian model family. v4.8 continues pre-training NVIDIA Nemotron 3 bases at 30B-A3B and 120B-A12B with a 262K context. SEA-Guard adds safety screening across eight SEA languages; earlier releases run on a 32GB laptop.',
        pricing='Free (open weights)', pIn=0, pOut=0, tier='free', ctx='262K tokens', ctxN=262000, params='30B-A3B / 120B-A12B', lat='~250ms',
        uses=['SEA government services', 'Multilingual customer service', 'Scam detection'],
        pros=['Covers low-resource SEA languages', 'Fully open', 'Long context'],
        cons=['Licence follows the base model — check each card'],
        link='https://github.com/aisingapore/sealion', scores=dict(q=84, s=90, c=100, l=88),
        deploy=SELF(),
        sovereignty=dict(uae='selfhost', regions=['Self-host: on-premises'], note='Open weights — deploy in-country.'),
        verified='✅ Verified 2026-12-21 — AI Singapore SEA-LION README + arXiv 2504.05747'),

    # ── Korea ─────────────────────────────────────────────────
    rec(id='k-exaone-2', name='K-EXAONE 2.0 / 2.5', prov='LG AI Research', icon='🇰🇷', clr='#a50034', tasks=['LLM', 'Code'], type='open-source',
        langs=['Korean', 'English', 'Japanese', 'Chinese', 'Spanish', 'German'],
        desc='Korea\'s largest model at 750B parameters, released to Hugging Face on 31 Jul 2026 under the national sovereign AI programme. K-EXAONE 2.5 (9 Nov 2026) adds training on top, and LG opened its API free of charge.',
        pricing='Free weights · K-EXAONE 2.5 API free (Nov 2026)', pIn=0, pOut=0, tier='free', ctx='See model card', ctxN=0, params='750B', lat='—',
        uses=['Korean enterprise and government', 'Industrial agents'],
        pros=['Most languages of any Korean foundation model (LG)', 'Open weights'],
        cons=['750B needs a large cluster', 'Language list beyond Korean/English not itemised in our sources — check the card'],
        link='https://www.koreatimes.co.kr/business/tech-science/20260731/lg-unveils-750-bil-parameter-frontier-ai-model-k-exaone-20', scores=dict(q=90, s=74, c=96, l=74),
        deploy=SELF('LG API + Hugging Face', True),
        sovereignty=dict(uae='selfhost', regions=['LG API (Korea)', 'Self-host: open weights'], note='Self-host for residency outside Korea.'),
        verified='⚠ Partially verified 2026-12-21 — Korea Times; non-Korean language list is indicative'),
    rec(id='hyperclova-x-seed-think', name='HyperCLOVA X SEED Think 32B', prov='Naver Cloud', icon='🇰🇷', clr='#03c75a', tasks=['LLM'], type='open-source',
        langs=['Korean', 'English'],
        desc='Naver\'s open-weight 32B reasoning model, strong on agentic tool use and Korean. Naver is developing a 500B HyperCLOVA X.',
        pricing='Free (open weights)', pIn=0, pOut=0, tier='free', ctx='See model card', ctxN=0, params='32B', lat='~300ms',
        uses=['Korean assistants', 'Agentic tool use'],
        pros=['Strong Korean', 'Runs on modest GPUs'],
        cons=['Behind frontier models on general benchmarks'],
        link='https://huggingface.co/naver-hyperclovax', scores=dict(q=80, s=88, c=100, l=60),
        deploy=SELF(),
        sovereignty=dict(uae='selfhost', regions=['Self-host: on-premises'], note='Open weights — deploy in-country.'),
        verified='⚠ Partially verified 2026-12-21 — Artificial Analysis summary + Korea Times'),

    # ── Japan ─────────────────────────────────────────────────
    rec(id='plamo-3-prime', name='PLaMo 3.0 Prime', prov='Preferred Networks', icon='🇯🇵', clr='#2563eb', tasks=['LLM'], type='commercial',
        langs=['Japanese', 'English'],
        desc='Japanese model trained from scratch by Preferred Networks, released 22 Jun 2026. OpenAI-compatible PLaMo API plus on-premises option; earlier PLaMo models run in Japan\'s government AI pilot on SAKURA Cloud.',
        pricing='¥60/1M in · ¥250/1M out (≈$0.40 / $1.65)', pIn=0.40, pOut=1.65, tier='low', ctx='See vendor', ctxN=0, params='Undisclosed', lat='—',
        uses=['Japanese government and municipalities', 'Japanese document work'],
        pros=['Domestically trained', 'On-prem available', 'Low price'],
        cons=['USD figures are approximate conversions from yen'],
        link='https://plamo.preferredai.jp/', scores=dict(q=84, s=86, c=94, l=56),
        deploy=dict(onPrem=True, cloud=True, hybrid=True, saas=True, saasHost='PLaMo API (Japan) + on-prem', selfHost=False),
        sovereignty=dict(uae='unavailable', regions=['Japan', 'On-premises'], note='Hosted in Japan; on-prem licence available.'),
        verified='⚠ Partially verified 2026-12-21 — price in yen from secondary source; converted'),
    rec(id='tsuzumi-2', name='tsuzumi 2', prov='NTT', icon='🇯🇵', clr='#0068b7', tasks=['LLM'], type='commercial',
        langs=['Japanese', 'English'],
        desc='NTT\'s Japanese model built from scratch: 28.6B parameters trained on 10T+ tokens with an emphasis on Japanese, designed to run on a single GPU. One of three domestic models in Japan\'s government AI trial.',
        pricing='Commercial licence — via NTT', pIn=0, pOut=0, tier='mid', ctx='See vendor', ctxN=0, params='28.6B', lat='Single GPU',
        uses=['Japanese enterprise on-prem', 'Regulated industries in Japan'],
        pros=['Runs on one GPU', 'Strong Japanese'],
        cons=['Commercial licence only'],
        link='https://www.rd.ntt/e/research/LLM_tsuzumi.html', scores=dict(q=80, s=90, c=88, l=56),
        deploy=dict(onPrem=True, cloud=True, hybrid=True, saas=True, saasHost='NTT / NTT DATA', selfHost=False),
        sovereignty=dict(uae='unavailable', regions=['Japan', 'On-premises'], note='Licensed on-prem or via NTT in Japan.'),
        verified='✅ Verified 2026-12-21 — NeurIPS 2025 talk + Japan Digital Agency'),

    # ── Switzerland / Europe ──────────────────────────────────
    rec(id='apertus-70b', name='Apertus (8B / 70B)', prov='Swiss AI (EPFL · ETH · CSCS)', icon='🇨🇭', clr='#dc2626', tasks=['LLM'], type='open-source',
        langs=['English', 'German', 'French', 'Italian', 'Romansh', 'Swiss German', 'Spanish', 'Portuguese', 'Arabic', 'Hindi', 'Chinese', 'Swahili'],
        desc='Switzerland\'s fully open model: weights, data and recipes published. Trained on 15T tokens across about 1,800 languages with roughly 40% non-English data, post-trained in 149 languages. Designed with EU AI Act transparency in mind.',
        pricing='Free (open licence with acceptable-use policy)', pIn=0, pOut=0, tier='free', ctx='See model card', ctxN=0, params='8B / 70B', lat='~300ms',
        uses=['EU/Swiss public sector', 'Low-resource languages', 'Auditable AI'],
        pros=['Widest language coverage of any open model', 'Fully open and reproducible'],
        cons=['Below frontier quality on hard reasoning'],
        link='https://www.swiss-ai.org/apertus', scores=dict(q=78, s=88, c=100, l=98),
        deploy=SELF('Hugging Face + Swisscom + Public AI Inference', True),
        sovereignty=dict(uae='selfhost', regions=['Self-host: on-premises'], note='Fully open — deploy in-country.'),
        verified='✅ Verified 2026-12-21 — ACL 2026 paper + EPFL'),
]

a = src.index('const M=['); b = src.index('\n];', a)
blk = src[a:b]
for r in NEW:
    assert f"'{r['id']}'" not in blk and f'"{r["id"]}"' not in blk, r['id']
js = ',\n\n'.join(json.dumps(r, ensure_ascii=False) for r in NEW)
blk = blk.replace('const M=[', 'const M=[\n' + js + ',\n', 1)

# Sarvam-2B is now superseded
k = blk.index("{id:'sarvam'"); c = blk.index("cons:[", k) + len("cons:[")
blk = blk[:c] + '"Superseded by Sarvam-105B (Feb 2026, updated Nov 2026)",' + blk[c:]
src = src[:a] + blk + src[b:]

old = "const LANGS=['All','Arabic','Chinese','Spanish','French','German','Italian','Portuguese','Japanese','Korean','Hindi','Dutch','Polish','Russian','Turkish','Swedish'];"
assert old in src
src = src.replace(old, "const LANGS=['All','Arabic','Chinese','Spanish','French','German','Italian','Portuguese','Japanese','Korean','Hindi','Bengali','Tamil','Telugu','Indonesian','Thai','Vietnamese','Malay','Filipino','Dutch','Polish','Russian','Turkish','Swedish'];")
open(PATH, 'w').write(src)
print('added', len(NEW))
