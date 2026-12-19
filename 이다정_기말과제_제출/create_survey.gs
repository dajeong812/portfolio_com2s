/**
 * 20대 RPG 이용 경험과 「도원암귀」 기대 조사 — 구글 설문지 자동 생성 스크립트
 *
 * 사용법
 * 1. https://script.google.com 접속 → [새 프로젝트]
 * 2. 기본 코드를 모두 지우고 이 파일 내용을 붙여넣기
 * 3. 아래 RESEARCHER(연구자 이름)를 본인 이름으로 바꾸기
 * 4. 위쪽 함수 선택에서 createSurvey 선택 → [실행] → 구글 계정 권한 허용
 * 5. 아래 [실행 로그]에 나오는 편집 링크 / 응답 링크 / 응답 시트 링크 확인
 *
 * 실행할 때마다 새 설문지가 하나씩 만들어지니, 수정이 필요하면
 * 코드를 고친 뒤 다시 실행하고 이전 설문지는 드라이브에서 지우면 됩니다.
 */

const RESEARCHER = '이다정';        // 연구자 이름
const SURVEY_DATE = '2026-12-20';   // 작성일
const COLLECT_EMAIL = true;         // 이메일 수집 여부 (더미 응답 입력이 번거로우면 false)

const IMP_COLS = ['1 전혀 중요하지 않음', '2', '3 보통', '4', '5 매우 중요함'];
const SAT_COLS = ['1 전혀 만족하지 않음', '2', '3 보통', '4', '5 매우 만족함', '판단하기 어려움'];

// 공통 16개 요소 (기획안 3-3)
const AREAS = [
  {
    title: '4. 전투',
    desc: '최근 3개월 동안 가장 많이 한 RPG의 전투를 떠올리며 답해 주세요.',
    rows: [
      'B1 턴제 전략성: 속성·스킬 순서·조합을 고민하는 재미',
      'B2 전투 연출: 스킬·필살기 연출과 타격감',
      'B3 전투 편의: 자동 전투·배속·소탕 기능',
    ],
  },
  {
    title: '5. 성장',
    desc: '캐릭터를 키우고 강해지는 과정에 대한 문항입니다.',
    rows: [
      'G1 육성 부담: 육성에 드는 재화와 시간이 적절함',
      'G2 성장 구조: 레벨·장비·스킬 등 성장 방식이 다양함',
      'G3 성장 보상 체감: 노력한 만큼 강해진다는 느낌',
    ],
  },
  {
    title: '6. 캐릭터',
    desc: '캐릭터의 매력과 수집, 파티 구성에 대한 문항입니다.',
    rows: [
      'C1 캐릭터 매력: 캐릭터 디자인·개성·성우',
      'C2 뽑기 공정성: 확률 공개, 천장, 픽업 구조',
      'C3 파티 조합: 캐릭터 간 시너지와 덱 구성',
    ],
    attentionCheck: true,
  },
  {
    title: '7. 스토리·세계관',
    desc: '스토리, 세계관, 게임 초반 경험에 대한 문항입니다.',
    rows: [
      'S1 메인 스토리 몰입: 스토리 전개와 연출에 빠져드는 정도',
      'S2 세계관 몰입: 세계관 설정과 분위기에 빠져드는 정도',
      'S3 초반 적응: 튜토리얼·초반 안내로 게임을 쉽게 익힐 수 있음',
    ],
  },
  {
    title: '8. 콘텐츠·운영·UI',
    desc: 'UI는 화면 구성과 메뉴의 사용 편의를 뜻합니다.',
    rows: [
      'O1 콘텐츠 다양성: 스토리·PvE·PvP·이벤트 등 즐길 거리',
      'O2 과금 가치: 가격 대비 만족, 무과금으로도 즐길 수 있음',
      'O3 운영 소통: 공지, 업데이트 예고, 문제 대응',
      'O4 UI 편의: 메뉴 구조, 일일 숙제 처리의 편의',
    ],
  },
];

// IP 게임 경험 문항 (기획안 3-4)
const IP_ROWS = [
  'I1 원작 캐릭터 재현: 외형·성격·성우가 원작과 같은 정도',
  'I2 원작 스토리 재현: 원작 명장면과 전개를 게임에서 다시 보는 경험',
  'I3 오리지널 요소: 원작에 없는 새 스토리·캐릭터',
  'I4 원작 비팬 배려: 원작을 몰라도 이해되는 설명과 도입부',
  'I5 원작과 게임성의 균형: 원작 느낌을 살리면서도 게임으로서 재미있음',
];

function createSurvey() {
  const form = FormApp.create('20대 RPG 이용 경험과 「도원암귀」 기대 조사');
  form.setDescription(
    '안녕하세요. 이 설문은 대학 인공지능 수업 과제로, 20대 RPG 이용자가 중요하게 여기는 게임 요소와 ' +
    '애니메이션 원작 RPG 「도원암귀」에 대한 기대를 알아보기 위한 조사입니다.\n\n' +
    '■ 대상: 만 19~29세 중 최근 3개월 안에 모바일 또는 PC로 RPG를 플레이한 분\n' +
    '■ 소요 시간: 약 10분\n' +
    '■ 응답 기준: 최근 3개월 동안 가장 많이 플레이한 RPG 1개를 떠올리며 답해 주세요.\n' +
    '■ 만족도 문항은 경험하지 않았거나 판단하기 어려우면 "판단하기 어려움"을 선택해 주세요.\n' +
    '■ 「도원암귀」 문항은 소개문을 읽은 뒤 답해 주세요.\n\n' +
    '연구자: ' + RESEARCHER + ' / 작성일: ' + SURVEY_DATE
  );
  if (COLLECT_EMAIL) form.setCollectEmail(true);
  form.setProgressBar(true);
  form.setAllowResponseEdits(false);
  form.setConfirmationMessage('응답해 주셔서 감사합니다.');

  // ── 1. 동의 ─────────────────────────────────────
  const consent = form.addMultipleChoiceItem()
    .setTitle('연구 참여 및 개인정보 수집·이용에 동의하십니까?')
    .setHelpText(
      '수집 항목: 이메일 주소, 설문 응답\n' +
      '이용 목적: 수업 과제 분석 (통계 분석과 텍스트 분석)\n' +
      '보유 기간: 과제 종료 후 즉시 파기\n' +
      '동의를 거부할 수 있으며, 거부하면 설문에 참여할 수 없습니다.'
    )
    .setRequired(true);

  // ── 2. 참여 대상 확인 ───────────────────────────
  form.addPageBreakItem().setTitle('2. 참여 대상 확인');
  const eligible = form.addMultipleChoiceItem()
    .setTitle('만 19~29세이고, 최근 3개월 안에 모바일 또는 PC로 RPG를 플레이한 적이 있습니까?')
    .setHelpText('RPG: 수집형·턴제·액션·MMORPG·방치형 등 캐릭터를 키우는 역할수행게임')
    .setRequired(true);

  // ── 3. 기본 정보와 게임 이용 ────────────────────
  form.addPageBreakItem().setTitle('3. 기본 정보와 게임 이용');

  form.addTextItem()
    .setTitle('만 나이를 숫자로 입력해 주세요.')
    .setValidation(FormApp.createTextValidation()
      .setHelpText('19~29 사이 숫자로 입력해 주세요.')
      .requireNumberBetween(19, 29).build())
    .setRequired(true);

  form.addMultipleChoiceItem()
    .setTitle('RPG를 주로 어떤 기기로 플레이하나요?')
    .setChoiceValues(['모바일', 'PC', '모바일과 PC 둘 다'])
    .setRequired(true);

  form.addMultipleChoiceItem()
    .setTitle('최근 3개월 동안 일주일 평균 RPG 플레이 시간은 어느 정도인가요?')
    .setChoiceValues(['5시간 미만', '5~10시간', '10시간 이상'])
    .setRequired(true);

  form.addTextItem()
    .setTitle('최근 3개월 동안 가장 많이 플레이한 RPG의 이름을 적어 주세요.')
    .setHelpText('이후 문항은 이 게임을 기준으로 답해 주세요.')
    .setRequired(true);

  form.addMultipleChoiceItem()
    .setTitle('그 게임의 장르는 무엇에 가장 가깝나요?')
    .setChoiceValues(['수집형 턴제 RPG', '액션 RPG', 'MMORPG', '방치형 RPG'])
    .showOtherOption(true)
    .setRequired(true);

  form.addMultipleChoiceItem()
    .setTitle('그 게임은 애니메이션·만화·소설 등 원작이 있는 게임인가요?')
    .setChoiceValues(['예', '아니오', '모르겠음'])
    .setRequired(true);

  form.addMultipleChoiceItem()
    .setTitle('그 게임에 한 달 평균 얼마를 쓰나요?')
    .setChoiceValues(['0원', '1만 원 미만', '1만~5만 원', '5만 원 이상'])
    .setRequired(true);

  form.addCheckboxItem()
    .setTitle('그 게임을 시작한 이유를 모두 골라 주세요.')
    .setChoiceValues(['게임성(전투·성장 시스템)', '캐릭터·아트', '스토리', '원작 IP', '지인 추천', '광고·이벤트', '사전예약·출시 보상'])
    .showOtherOption(true)
    .setValidation(FormApp.createCheckboxValidation().requireSelectAtLeast(1).build())
    .setRequired(true);

  form.addMultipleChoiceItem()
    .setTitle('애니메이션 「도원암귀」 또는 원작 만화를 본 적이 있나요?')
    .setChoiceValues(['본 적 있음', '이름만 들어 봄', '모름'])
    .setRequired(true);

  form.addMultipleChoiceItem()
    .setTitle('애니메이션을 얼마나 자주 보나요?')
    .setChoiceValues(['거의 보지 않음', '가끔 봄', '매주 봄'])
    .setRequired(true);

  // ── 4~8. 공통 16개 요소 중요도·만족도 ───────────
  AREAS.forEach(function (area) {
    form.addPageBreakItem().setTitle(area.title + ' 중요도·만족도').setHelpText(area.desc);
    form.addGridItem()
      .setTitle('[중요도] RPG를 고를 때 다음 요소는 얼마나 중요한가요?')
      .setRows(area.rows)
      .setColumns(IMP_COLS)
      .setRequired(true);
    form.addGridItem()
      .setTitle('[만족도] 최근 가장 많이 한 RPG에서 다음 요소에 얼마나 만족했나요?')
      .setRows(area.rows)
      .setColumns(SAT_COLS)
      .setRequired(true);
    if (area.attentionCheck) {
      form.addScaleItem()
        .setTitle('응답 확인 문항입니다. 이 문항에는 3을 선택해 주세요.')
        .setBounds(1, 5)
        .setRequired(true);
    }
  });

  // ── 9. IP 게임 경험 여부 (분기) ─────────────────
  form.addPageBreakItem().setTitle('9. 원작 게임 경험');
  const ipExp = form.addMultipleChoiceItem()
    .setTitle('최근 1년 안에 애니메이션·만화·소설 원작 게임을 해 본 적이 있나요?')
    .setHelpText('"예"를 고르면 원작 게임에 대한 문항이 이어집니다.')
    .setRequired(true);

  // ── 10. IP 게임 경험 문항 (경험자만) ────────────
  const pIP = form.addPageBreakItem()
    .setTitle('10. 원작 게임 중요도·만족도')
    .setHelpText('최근 플레이한 원작 게임 1개를 떠올리며 답해 주세요.');
  form.addGridItem()
    .setTitle('[중요도] 원작 게임을 고를 때 다음 요소는 얼마나 중요한가요?')
    .setRows(IP_ROWS)
    .setColumns(IMP_COLS)
    .setRequired(true);
  form.addGridItem()
    .setTitle('[만족도] 최근 플레이한 원작 게임에서 다음 요소에 얼마나 만족했나요?')
    .setRows(IP_ROWS)
    .setColumns(SAT_COLS)
    .setRequired(true);

  // ── 11. 종합 평가와 「도원암귀」 기대 ───────────
  const pEval = form.addPageBreakItem().setTitle('11. 종합 평가와 「도원암귀」 기대');

  form.addScaleItem()
    .setTitle('최근 가장 많이 한 RPG에 전반적으로 얼마나 만족하나요?')
    .setBounds(1, 5).setLabels('전혀 만족하지 않음', '매우 만족함')
    .setRequired(true);
  form.addScaleItem()
    .setTitle('앞으로도 그 게임을 계속할 생각이 있나요?')
    .setBounds(1, 5).setLabels('전혀 없음', '매우 있음')
    .setRequired(true);
  form.addScaleItem()
    .setTitle('그 게임을 지인에게 추천할 생각이 있나요?')
    .setBounds(1, 5).setLabels('전혀 없음', '매우 있음')
    .setRequired(true);

  form.addSectionHeaderItem()
    .setTitle('「도원암귀 Crimson Inferno」 소개')
    .setHelpText(
      '「도원암귀 Crimson Inferno」는 TV 애니메이션 「도원암귀」를 원작으로 한 턴제 RPG입니다. ' +
      '원작의 스토리와 캐릭터를 3D 그래픽과 전투 연출로 구현했으며, 모바일과 PC에서 플레이할 수 있습니다. ' +
      '2026년 12월 일본에서 먼저 출시되었고, 한국 출시가 계획되어 있습니다.\n\n' +
      '아래 문항은 위의 RPG 만족도와 따로 생각해 답해 주세요.'
    );

  form.addScaleItem()
    .setTitle('「도원암귀」가 한국에 출시되면 플레이해 볼 생각이 있나요?')
    .setBounds(1, 5).setLabels('전혀 없음', '매우 있음')
    .setRequired(true);
  form.addMultipleChoiceItem()
    .setTitle('위 문항에 그렇게 답한 가장 큰 이유는 무엇인가요?')
    .setChoiceValues(['게임 장르·시스템 때문에', '원작 IP 때문에', '둘 다', '관심 없음'])
    .setRequired(true);
  form.addCheckboxItem()
    .setTitle('「도원암귀」 한국판에서 가장 먼저 반영되었으면 하는 것을 최대 2개 골라 주세요.')
    .setChoiceValues([
      '원작 스토리 재현',
      '한국어 더빙',
      '턴제 전투의 전략성',
      '뽑기 천장·확률 공개',
      '육성 부담 완화',
      '원작을 몰라도 이해되는 도입부',
      '원작 외 신규 스토리',
    ])
    .setValidation(FormApp.createCheckboxValidation()
      .setHelpText('1~2개를 골라 주세요.')
      .requireSelectAtMost(2).build())
    .setRequired(true);

  // ── 12. 선택 문항 동의 ──────────────────────────
  const pOptConsent = form.addPageBreakItem().setTitle('12. 선택 문항 안내');
  const optConsent = form.addMultipleChoiceItem()
    .setTitle('성별과 서술형 의견을 묻는 선택 문항에 응답하시겠습니까?')
    .setHelpText('동의한 뒤에도 원하지 않는 문항은 비워 둘 수 있습니다.')
    .setRequired(true);

  // ── 13. 선택 문항 ───────────────────────────────
  const pOpt = form.addPageBreakItem().setTitle('13. 선택 문항');
  form.addMultipleChoiceItem()
    .setTitle('성별')
    .setChoiceValues(['여성', '남성', '응답하지 않음']);
  form.addParagraphTextItem()
    .setTitle('최근 RPG를 하면서 가장 불편했던 점이나 그만두고 싶었던 이유는 무엇인가요?')
    .setHelpText('어떤 상황에서 무엇이 불편했는지 구체적으로 적어 주세요.');
  form.addParagraphTextItem()
    .setTitle('애니메이션 원작 게임이라면, 원작을 모르는 사람도 계속하게 하려면 무엇이 필요할까요?');
  form.addParagraphTextItem()
    .setTitle('RPG에서 가장 재미있었던 순간은 언제였나요?')
    .setHelpText('어떤 상황이었고 왜 재미있었는지 적어 주세요.');

  // ── 분기 설정 (이동할 섹션이 모두 만들어진 뒤 지정) ──
  consent.setChoices([
    consent.createChoice('동의합니다', FormApp.PageNavigationType.CONTINUE),
    consent.createChoice('동의하지 않습니다', FormApp.PageNavigationType.SUBMIT),
  ]);
  eligible.setChoices([
    eligible.createChoice('예, 두 조건 모두 해당합니다', FormApp.PageNavigationType.CONTINUE),
    eligible.createChoice('아니오', FormApp.PageNavigationType.SUBMIT),
  ]);
  ipExp.setChoices([
    ipExp.createChoice('예', pIP),
    ipExp.createChoice('아니오', pEval),
  ]);
  optConsent.setChoices([
    optConsent.createChoice('동의하고 선택 문항에 응답합니다', pOpt),
    optConsent.createChoice('동의하지 않고 설문을 마칩니다', FormApp.PageNavigationType.SUBMIT),
  ]);

  // ── 응답 스프레드시트 연결 ──────────────────────
  const ss = SpreadsheetApp.create('도원암귀 설문 응답');
  form.setDestination(FormApp.DestinationType.SPREADSHEET, ss.getId());

  Logger.log('편집 링크: ' + form.getEditUrl());
  Logger.log('응답 링크: ' + form.getPublishedUrl());
  Logger.log('응답 시트: ' + ss.getUrl());
}
