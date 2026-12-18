# Dalali AI: WhatsApp bot (toleo la kwanza)

Bot hii inapokea ujumbe wa WhatsApp, inajibu kwa AI (Claude), na ina kikokotoo cha gharama.

## Hatua za kuiendesha

### 1. Pata funguo
- **Claude API key:** console.anthropic.com. Weka kikomo cha matumizi (spending limit) mwanzoni.
- **Meta WhatsApp Cloud API:** developers.facebook.com, tengeneza App (aina ya Business), ongeza bidhaa ya WhatsApp. Utapata `Phone number ID` na `Access token` (ya majaribio ni ya muda mfupi, tengeneza ya kudumu baadaye kupitia System User).

### 2. Weka kwenye kompyuta (kujaribu)
```
pip install -r requirements.txt
cp .env.example .env     # jaza thamani zako
export $(cat .env | xargs)
python app.py
```

### 3. Wazi kwa intaneti (kujaribu bila seva)
Tumia ngrok au cloudflared kupata anwani ya https:
```
ngrok http 5000
```

### 4. Unganisha na Meta
Kwenye Meta App, WhatsApp > Configuration > Webhook:
- Callback URL: `https://ANWANI-YAKO/webhook`
- Verify token: ile uliyoweka kwenye `VERIFY_TOKEN`
- Subscribe kwenye field ya `messages`.

### 5. Jaribu
Tuma ujumbe kwa namba ya majaribio ya Meta (ongeza namba yako kwenye orodha ya wapokeaji).
Jaribu:
- `Nataka kuagiza chaja kutoka China, nianze vipi?`
- `hesabu 500 0.9 120 25 4000`
- `Tafsiri kwa Kimandarin: Tafadhali nipe bei ya mwisho`

### 6. Weka kwenye seva (ya kudumu)
Railway au Render (gharama ndogo). Amri ya kuanza:
```
gunicorn app:app
```
Weka variables za `.env` kwenye mipangilio ya huduma, si kwenye code.

## Mambo ya kuboresha baadaye
- Hifadhi historia kwenye Supabase (sasa ni ya muda mfupi, inafutika seva ikizimwa).
- Thibitisha saini ya Meta (X-Hub-Signature-256) kwenye webhook.
- Ongeza kikomo cha ujumbe kwa kila mtumiaji ili kudhibiti gharama.
- Ongeza kuelewa picha na sauti.
- Weka viwango rasmi vya ushuru wa TRA kwa kila aina ya bidhaa.
- Ongeza malipo (M-Pesa, Selcom) baada ya kuthibitisha wateja wanalipa.

## Muhimu
- Usiweke funguo (keys) kwenye GitHub. `.env` isiwe kwenye repo.
- Ushuru na viwango vya dola kwenye kikokotoo ni vya mfano. Thibitisha na TRA.
