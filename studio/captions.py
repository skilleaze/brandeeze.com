"""Build Posteeze post JSON for dialogue reels. usage: python3 captions.py <slug> [...] [--now]"""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scripts import SCRIPTS
IG, FB, YT = 'cmxxd5ctb0009me70845zrbp0', 'cmxxd6byc000bme7002hfli0e', 'cmxxdfobg000dme70jtpdannx'
GIFT = {'PROMPTS': 'our free PDF of 50 AI prompts for business owners', 'WEBSITE': 'our free 30-point website checklist',
        'BRAND': 'our free Brand Starter Kit', 'CONTENT': 'our free 30-day content plan',
        'AUTOMATE': '15 free WhatsApp automation templates', 'FREE': 'a link to book a free 20-minute consultation'}
TAGS = {'PROMPTS': '#aiforbusiness #chatgpt #aitools #smallbusiness #productivity', 'WEBSITE': '#websitedesign #webdesign #smallbusiness #seo #googlebusinessprofile',
        'BRAND': '#branding #brandidentity #smallbusiness #brandstrategy #marketingtips', 'CONTENT': '#contentcreation #instagramtips #reelstips #socialmediamarketing #contentstrategy',
        'AUTOMATE': '#whatsappbusiness #automation #smallbusiness #customerservice #aichatbot', 'FREE': '#digitalmarketing #metaads #smallbusiness #marketingtips #businessgrowth'}
SITE = 'https://brandeeze.com/media/reels-daily'


def posts(sc, now=False):
    tips = [l[2][1] for l in sc['lines'] if len(l) > 2]
    kw = sc['kw']; ask = f'💬 Comment "{kw}" and we’ll DM you {GIFT[kw]}.'
    body = ''.join(f'<p>{i}. {t}</p>' for i, t in enumerate(tips, 1))
    base = f'<p>{sc["hook"]} 😅</p><p>Watch till the end. The fix takes 5 minutes:</p>{body}<p>{ask}</p><p>More free guides: brandeeze.com/resources</p><p>Save this and send it to a business owner who needs it.</p><p>Voices and visuals created with AI.</p>'
    att = [{'path': f'{SITE}/{sc["slug"]}.mp4', 'thumbnailTimestamp': 0}]
    date = sc['date'] + 'T10:00:00Z'
    typ = 'now' if now else 'schedule'
    if now:
        from datetime import datetime, timezone
        date = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    yt_title = (sc['hook'] + ' #shorts')[:100]
    mk = lambda iid, content, settings: {'integrationId': iid, 'isPremium': False, 'date': date, 'shortLink': False, 'type': typ,
                                          'settings': settings, 'postsAndComments': [{'content': content, 'attachments': att}]}
    return [mk(IG, base + f'<p>{TAGS[kw]} #brandeeze #reels</p>', [{'key': 'post_type', 'value': 'post'}]),
            mk(FB, base + f'<p>{TAGS[kw]} #brandeeze</p>', [{'key': 'post_type', 'value': 'post'}, {'key': 'title', 'value': sc['hook']}]),
            mk(YT, base + f'<p>{TAGS[kw]} #shorts</p>', [{'key': 'title', 'value': yt_title}, {'key': 'type', 'value': 'public'}, {'key': 'selfDeclaredMadeForKids', 'value': 'no'}])]


if __name__ == '__main__':
    now = '--now' in sys.argv
    out = []
    for sc in SCRIPTS:
        if sc['slug'] in sys.argv: out += posts(sc, now)
    print(json.dumps(out, ensure_ascii=True))
