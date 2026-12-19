"""
도원암귀 설문 더미데이터 생성 (시드 2026 고정)
- 구글 설문 응답 시트와 같은 열 이름·순서로 dummy_200.csv 를 만든다.
- 유효 응답 200명 + 전처리에서 제거될 응답 10명(동의 거부 3, 대상 아님 3, 주의 문항 오답 3, 전부 같은 점수 1)
"""
import csv, random
from datetime import datetime, timedelta
import numpy as np

SEED = 2026
rng = np.random.default_rng(SEED)
random.seed(SEED)

IMP_COLS = ['1 전혀 중요하지 않음', '2', '3 보통', '4', '5 매우 중요함']
SAT_COLS = ['1 전혀 만족하지 않음', '2', '3 보통', '4', '5 매우 만족함']
SAT_NA = '판단하기 어려움'

IMP_T = '[중요도] RPG를 고를 때 다음 요소는 얼마나 중요한가요?'
SAT_T = '[만족도] 최근 가장 많이 한 RPG에서 다음 요소에 얼마나 만족했나요?'
IP_IMP_T = '[중요도] 원작 게임을 고를 때 다음 요소는 얼마나 중요한가요?'
IP_SAT_T = '[만족도] 최근 플레이한 원작 게임에서 다음 요소에 얼마나 만족했나요?'

# 요소 코드, 행 이름, 중요도 평균, 만족도 평균  (가설: gacha·grind 고중요·저만족)
ITEMS = [
    ('strategy', 'B1 턴제 전략성: 속성·스킬 순서·조합을 고민하는 재미', 4.0, 3.4),
    ('effect',   'B2 전투 연출: 스킬·필살기 연출과 타격감', 4.1, 3.7),
    ('auto',     'B3 전투 편의: 자동 전투·배속·소탕 기능', 4.0, 3.6),
    ('grind',    'G1 육성 부담: 육성에 드는 재화와 시간이 적절함', 4.2, 2.6),
    ('growth',   'G2 성장 구조: 레벨·장비·스킬 등 성장 방식이 다양함', 3.6, 3.3),
    ('reward',   'G3 성장 보상 체감: 노력한 만큼 강해진다는 느낌', 4.0, 3.1),
    ('chara',    'C1 캐릭터 매력: 캐릭터 디자인·개성·성우', 4.2, 3.9),
    ('gacha',    'C2 뽑기 공정성: 확률 공개, 천장, 픽업 구조', 4.4, 2.5),
    ('party',    'C3 파티 조합: 캐릭터 간 시너지와 덱 구성', 3.7, 3.4),
    ('story',    'S1 메인 스토리 몰입: 스토리 전개와 연출에 빠져드는 정도', 3.6, 3.2),
    ('world',    'S2 세계관 몰입: 세계관 설정과 분위기에 빠져드는 정도', 3.4, 3.3),
    ('onboard',  'S3 초반 적응: 튜토리얼·초반 안내로 게임을 쉽게 익힐 수 있음', 3.5, 3.4),
    ('variety',  'O1 콘텐츠 다양성: 스토리·PvE·PvP·이벤트 등 즐길 거리', 3.8, 3.3),
    ('bm',       'O2 과금 가치: 가격 대비 만족, 무과금으로도 즐길 수 있음', 4.1, 2.8),
    ('ops',      'O3 운영 소통: 공지, 업데이트 예고, 문제 대응', 3.7, 3.2),
    ('ui',       'O4 UI 편의: 메뉴 구조, 일일 숙제 처리의 편의', 3.6, 3.3),
]
AREA_SPLIT = [3, 3, 3, 3, 4]  # 전투, 성장, 캐릭터, 스토리·세계관, 콘텐츠·운영·UI

IP_ITEMS = [
    ('ip_chara',    'I1 원작 캐릭터 재현: 외형·성격·성우가 원작과 같은 정도', 3.9, 3.6),
    ('ip_story',    'I2 원작 스토리 재현: 원작 명장면과 전개를 게임에서 다시 보는 경험', 3.7, 3.2),
    ('ip_original', 'I3 오리지널 요소: 원작에 없는 새 스토리·캐릭터', 3.2, 3.1),
    ('ip_newcomer', 'I4 원작 비팬 배려: 원작을 몰라도 이해되는 설명과 도입부', 4.2, 2.6),
    ('ip_balance',  'I5 원작과 게임성의 균형: 원작 느낌을 살리면서도 게임으로서 재미있음', 4.3, 3.0),
]

# 게임 이름, 장르, 원작 유무
GAMES = [
    ('붕괴: 스타레일', '수집형 턴제 RPG', '아니오', 14),
    ('에픽세븐', '수집형 턴제 RPG', '아니오', 8),
    ('블루 아카이브', '수집형 턴제 RPG', '아니오', 10),
    ('서머너즈 워', '수집형 턴제 RPG', '아니오', 6),
    ('세븐나이츠 리버스', '수집형 턴제 RPG', '아니오', 7),
    ('일곱 개의 대죄: 그랜드크로스', '수집형 턴제 RPG', '예', 6),
    ('원신', '액션 RPG', '아니오', 14),
    ('젠레스 존 제로', '액션 RPG', '아니오', 6),
    ('나 혼자만 레벨업: ARISE', '액션 RPG', '예', 8),
    ('메이플스토리', 'MMORPG', '아니오', 7),
    ('로스트아크', 'MMORPG', '아니오', 5),
    ('리니지M', 'MMORPG', '아니오', 3),
    ('메이플 키우기', '방치형 RPG', '아니오', 4),
    ('우마무스메 프리티 더비', '육성 시뮬레이션', '모르겠음', 2),
]
G_W = np.array([g[3] for g in GAMES], dtype=float); G_W /= G_W.sum()

MOTIVES = ['게임성(전투·성장 시스템)', '캐릭터·아트', '스토리', '원작 IP', '지인 추천', '광고·이벤트', '사전예약·출시 보상']
REQS = ['원작 스토리 재현', '한국어 더빙', '턴제 전투의 전략성', '뽑기 천장·확률 공개', '육성 부담 완화', '원작을 몰라도 이해되는 도입부', '원작 외 신규 스토리']

T1_POOL = {
    'gacha': ['천장이 너무 높아서 픽업 캐릭터를 못 뽑았을 때 그만두고 싶었어요.', '뽑기 확률이 너무 낮고 천장까지 돈이 많이 들어요.', '픽업 기간이 짧아서 무과금은 원하는 캐릭터를 얻기 어려워요.', '확률 공개는 하는데 체감 확률이 너무 낮아요.'],
    'grind': ['매일 해야 하는 숙제가 너무 많아서 지쳐요.', '육성 재화가 부족해서 같은 던전을 계속 반복해야 해요.', '일일 숙제에 한 시간 넘게 걸려서 부담돼요.', '반복 파밍이 지루하고 시간이 너무 많이 들어요.'],
    'bm': ['과금 상품이 비싸고 패키지 가격 대비 구성이 별로예요.', '과금 안 하면 성장 속도가 너무 느려요.'],
    'ui': ['메뉴가 복잡해서 원하는 기능을 찾기 어려워요.', '이벤트가 너무 많아서 뭘 먼저 해야 할지 모르겠어요.'],
    'ops': ['점검이 자주 연장되고 공지가 늦어요.', '밸런스 패치를 예고 없이 해서 키운 캐릭터가 약해졌어요.'],
    'story': ['스토리가 길고 지루해서 결국 스킵하게 돼요.'],
}
T2_POOL_COMMON = ['원작을 몰라도 이해할 수 있게 초반에 줄거리 요약이 있으면 좋겠어요.', '캐릭터 관계를 정리해 주는 관계도나 소개 영상이 필요해요.', '원작보다 게임 자체가 재미있어야 계속할 것 같아요.', '튜토리얼에서 세계관 용어를 쉽게 설명해 주면 좋겠어요.', '전투가 재밌으면 원작을 몰라도 계속해요.', '원작 팬만 알아듣는 대사가 너무 많으면 진입이 어려워요.']
T2_POOL_FAN = ['원작 성우가 그대로 나오면 좋겠어요.', '원작 명장면을 게임으로 다시 볼 수 있으면 좋겠어요.', '원작 캐릭터 성격이 바뀌지 않게 재현해 주세요.']
T3_POOL = ['어려운 보스를 파티 조합을 바꿔서 겨우 깼을 때가 제일 재밌었어요.', '오래 기다린 픽업 캐릭터를 뽑았을 때요.', '스토리 클라이맥스 연출이 멋있었을 때요.', '캐릭터를 키워서 전투력이 확 올라갔을 때 뿌듯했어요.', '친구랑 같이 레이드를 깼을 때요.', '필살기 연출이 화려하게 나올 때요.', '속성 상성을 이용해서 한 턴에 역전했을 때요.', 'PvP에서 상위권에 올라갔을 때요.']


def clip5(x):
    return int(np.clip(np.rint(x), 1, 5))


def headers():
    h = ['타임스탬프', '이메일 주소',
         '연구 참여 및 개인정보 수집·이용에 동의하십니까?',
         '만 19~29세이고, 최근 3개월 안에 모바일 또는 PC로 RPG를 플레이한 적이 있습니까?',
         '만 나이를 숫자로 입력해 주세요.',
         'RPG를 주로 어떤 기기로 플레이하나요?',
         '최근 3개월 동안 일주일 평균 RPG 플레이 시간은 어느 정도인가요?',
         '최근 3개월 동안 가장 많이 플레이한 RPG의 이름을 적어 주세요.',
         '그 게임의 장르는 무엇에 가장 가깝나요?',
         '그 게임은 애니메이션·만화·소설 등 원작이 있는 게임인가요?',
         '그 게임에 한 달 평균 얼마를 쓰나요?',
         '그 게임을 시작한 이유를 모두 골라 주세요.',
         '애니메이션 「도원암귀」 또는 원작 만화를 본 적이 있나요?',
         '애니메이션을 얼마나 자주 보나요?']
    i = 0
    for ai, n in enumerate(AREA_SPLIT):
        rows = [it[1] for it in ITEMS[i:i + n]]
        h += [f'{IMP_T} [{r}]' for r in rows]
        h += [f'{SAT_T} [{r}]' for r in rows]
        if ai == 2:
            h.append('응답 확인 문항입니다. 이 문항에는 3을 선택해 주세요.')
        i += n
    h.append('최근 1년 안에 애니메이션·만화·소설 원작 게임을 해 본 적이 있나요?')
    h += [f'{IP_IMP_T} [{r[1]}]' for r in IP_ITEMS]
    h += [f'{IP_SAT_T} [{r[1]}]' for r in IP_ITEMS]
    h += ['최근 가장 많이 한 RPG에 전반적으로 얼마나 만족하나요?',
          '앞으로도 그 게임을 계속할 생각이 있나요?',
          '그 게임을 지인에게 추천할 생각이 있나요?',
          '「도원암귀」가 한국에 출시되면 플레이해 볼 생각이 있나요?',
          '위 문항에 그렇게 답한 가장 큰 이유는 무엇인가요?',
          '「도원암귀」 한국판에서 가장 먼저 반영되었으면 하는 것을 최대 2개 골라 주세요.',
          '성별과 서술형 의견을 묻는 선택 문항에 응답하시겠습니까?',
          '성별',
          '최근 RPG를 하면서 가장 불편했던 점이나 그만두고 싶었던 이유는 무엇인가요?',
          '애니메이션 원작 게임이라면, 원작을 모르는 사람도 계속하게 하려면 무엇이 필요할까요?',
          'RPG에서 가장 재미있었던 순간은 언제였나요?']
    return h


H = headers()
start = datetime(2026, 12, 21, 9, 0, 0)


def ts():
    t = start + timedelta(minutes=int(rng.integers(0, 7 * 24 * 60)), seconds=int(rng.integers(0, 60)))
    ap = '오전' if t.hour < 12 else '오후'
    hh = t.hour % 12 or 12
    return f'{t.year}. {t.month}. {t.day} {ap} {hh}:{t.minute:02d}:{t.second:02d}'


def person(idx, aware, attention_fail=False, straight=False):
    r = {k: '' for k in H}
    r['타임스탬프'] = ts()
    r['이메일 주소'] = f'user{idx:03d}@example.com'
    r[H[2]] = '동의합니다'
    r[H[3]] = '예, 두 조건 모두 해당합니다'
    age = int(rng.integers(19, 30))
    r[H[4]] = age
    r[H[5]] = rng.choice(['모바일', 'PC', '모바일과 PC 둘 다'], p=[0.5, 0.2, 0.3])
    pt = rng.choice(['5시간 미만', '5~10시간', '10시간 이상'], p=[0.3, 0.42, 0.28])
    r[H[6]] = pt
    g = GAMES[rng.choice(len(GAMES), p=G_W)]
    r[H[7]] = g[0]
    r[H[8]] = '기타' if g[1] == '육성 시뮬레이션' else g[1]
    if g[1] == '육성 시뮬레이션':
        r[H[8]] = '육성 시뮬레이션'  # 기타 직접 입력
    main_ip = g[2]
    r[H[9]] = main_ip
    r[H[10]] = rng.choice(['0원', '1만 원 미만', '1만~5만 원', '5만 원 이상'], p=[0.32, 0.28, 0.28, 0.12])
    r[H[12]] = aware
    fan = {'본 적 있음': 1.0, '이름만 들어 봄': 0.4, '모름': 0.0}[aware]
    af = rng.choice(['거의 보지 않음', '가끔 봄', '매주 봄'],
                    p=[[0.05, 0.4, 0.55], [0.25, 0.55, 0.2], [0.55, 0.38, 0.07]][['본 적 있음', '이름만 들어 봄', '모름'].index(aware)])
    r[H[13]] = af
    # 시작 동기
    p_m = [0.62, 0.48, 0.25, 0.08 + 0.5 * (main_ip == '예') + 0.1 * fan, 0.28, 0.2, 0.15]
    mot = [m for m, p in zip(MOTIVES, p_m) if rng.random() < p] or ['게임성(전투·성장 시스템)']
    r[H[11]] = ', '.join(mot)

    tend = rng.normal(0, 0.45)  # 개인 만족 성향
    imp_bias = rng.normal(0, 0.3)
    sats = {}
    col = 14
    i = 0
    for ai, n in enumerate(AREA_SPLIT):
        block = ITEMS[i:i + n]
        imps, sts = [], []
        for code, row, mi, ms in block:
            mi2 = mi + imp_bias + (0.3 if code in ('story', 'world') else 0) * fan
            ms2 = ms + tend
            if code == 'auto' and pt == '5시간 미만':
                mi2 += 0.3
            iv, sv = clip5(rng.normal(mi2, 0.75)), clip5(rng.normal(ms2, 0.8))
            if straight:
                iv = sv = 3
            imps.append(iv)
            sats[code] = sv
            sts.append(sv)
        for (code, row, _, _), iv in zip(block, imps):
            r[f'{IMP_T} [{row}]'] = IMP_COLS[iv - 1]
        for (code, row, _, _), sv in zip(block, sts):
            na = (not straight) and rng.random() < 0.03
            r[f'{SAT_T} [{row}]'] = SAT_NA if na else SAT_COLS[sv - 1]
        if ai == 2:
            r['응답 확인 문항입니다. 이 문항에는 3을 선택해 주세요.'] = int(rng.choice([1, 2, 4, 5])) if attention_fail else 3
        i += n

    ip_exp = '예' if (main_ip == '예' or rng.random() < 0.25 + 0.35 * fan) else '아니오'
    r['최근 1년 안에 애니메이션·만화·소설 원작 게임을 해 본 적이 있나요?'] = ip_exp
    if ip_exp == '예':
        for code, row, mi, ms in IP_ITEMS:
            mi2 = mi + imp_bias + (0.8 * fan if code in ('ip_chara', 'ip_story') else 0) - (0.5 * fan if code == 'ip_newcomer' else 0)
            r[f'{IP_IMP_T} [{row}]'] = IMP_COLS[clip5(rng.normal(mi2, 0.75)) - 1]
            sv = clip5(rng.normal(ms + tend, 0.8))
            r[f'{IP_SAT_T} [{row}]'] = SAT_NA if rng.random() < 0.03 else SAT_COLS[sv - 1]

    # 종합 평가: 지속 의향은 전투·성장 만족도와 강하게, 원작 인지와는 약하게 연결
    core = np.mean([sats[c] for c in ('strategy', 'effect', 'growth', 'reward')])
    allm = np.mean(list(sats.values()))
    overall = clip5(0.9 * allm + 0.3 + rng.normal(0, 0.5))
    cont = clip5(0.75 * core + 0.25 * allm + 0.1 * fan + 0.2 + rng.normal(0, 0.55))
    rec = clip5(0.6 * overall + 0.3 * cont + 0.3 + rng.normal(0, 0.6))
    r['최근 가장 많이 한 RPG에 전반적으로 얼마나 만족하나요?'] = overall
    r['앞으로도 그 게임을 계속할 생각이 있나요?'] = cont
    r['그 게임을 지인에게 추천할 생각이 있나요?'] = rec

    turn = r[H[8]] == '수집형 턴제 RPG'
    tint = clip5(2.3 + 1.5 * fan + 0.5 * turn + rng.normal(0, 0.8))
    r['「도원암귀」가 한국에 출시되면 플레이해 볼 생각이 있나요?'] = tint
    if tint <= 2:
        reason = '관심 없음'
    else:
        pr = np.array([0.55, 0.15, 0.30]) if fan == 0 else (np.array([0.35, 0.25, 0.40]) if fan < 1 else np.array([0.2, 0.4, 0.4]))
        reason = rng.choice(['게임 장르·시스템 때문에', '원작 IP 때문에', '둘 다'], p=pr)
    r['위 문항에 그렇게 답한 가장 큰 이유는 무엇인가요?'] = reason
    w = np.array([0.6 + 1.6 * fan, 0.4 + 0.8 * fan, 1.0, 1.9, 1.5, 1.6 - 1.0 * fan, 0.4 + 0.4 * fan])
    k = int(rng.choice([1, 2], p=[0.25, 0.75]))
    req = list(rng.choice(REQS, size=k, replace=False, p=w / w.sum()))
    r['「도원암귀」 한국판에서 가장 먼저 반영되었으면 하는 것을 최대 2개 골라 주세요.'] = ', '.join(sorted(req, key=REQS.index))

    if rng.random() < 0.85:
        r['성별과 서술형 의견을 묻는 선택 문항에 응답하시겠습니까?'] = '동의하고 선택 문항에 응답합니다'
        r['성별'] = rng.choice(['여성', '남성', '응답하지 않음', ''], p=[0.42, 0.48, 0.06, 0.04])
        if rng.random() < 0.88:
            themes = list(T1_POOL)
            tw = np.array([3.0, 2.6, 1.2, 0.8, 0.7, 0.5])
            th = rng.choice(themes, p=tw / tw.sum())
            r['최근 RPG를 하면서 가장 불편했던 점이나 그만두고 싶었던 이유는 무엇인가요?'] = random.choice(T1_POOL[th])
        if rng.random() < 0.8:
            pool = T2_POOL_COMMON + (T2_POOL_FAN * 2 if fan == 1 else T2_POOL_FAN if fan > 0 else [])
            r['애니메이션 원작 게임이라면, 원작을 모르는 사람도 계속하게 하려면 무엇이 필요할까요?'] = random.choice(pool)
        if rng.random() < 0.82:
            r['RPG에서 가장 재미있었던 순간은 언제였나요?'] = random.choice(T3_POOL)
    else:
        r['성별과 서술형 의견을 묻는 선택 문항에 응답하시겠습니까?'] = '동의하지 않고 설문을 마칩니다'
    return r


rows = []
aware_list = ['본 적 있음'] * 70 + ['이름만 들어 봄'] * 60 + ['모름'] * 70
rng.shuffle(aware_list)
for n, a in enumerate(aware_list, start=1):
    rows.append(person(n, a))
idx = 201
for _ in range(3):  # 주의 문항 오답
    rows.append(person(idx, str(rng.choice(['본 적 있음', '이름만 들어 봄', '모름'])), attention_fail=True)); idx += 1
rows.append(person(idx, '모름', straight=True)); idx += 1  # 전부 같은 점수
for _ in range(3):  # 동의 거부
    r = {k: '' for k in H}; r['타임스탬프'] = ts(); r['이메일 주소'] = f'user{idx:03d}@example.com'
    r[H[2]] = '동의하지 않습니다'; rows.append(r); idx += 1
for _ in range(3):  # 대상 아님
    r = {k: '' for k in H}; r['타임스탬프'] = ts(); r['이메일 주소'] = f'user{idx:03d}@example.com'
    r[H[2]] = '동의합니다'; r[H[3]] = '아니오'; rows.append(r); idx += 1

order = rng.permutation(len(rows))
rows = [rows[i] for i in order]

with open('dummy_200.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=H)
    w.writeheader()
    w.writerows(rows)
print(len(rows), 'rows,', len(H), 'cols')
