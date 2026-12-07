import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

EPISODES = [
    {
        "episode_id": "ep01_dinner_account",
        "chat_id": "chat-friends",
        "chat_name": "Seoul Weekend Crew",
        "chat_type": "group",
        "day_offset": 0,
        "hour": 19,
        "messages": [
            ("minsu", "오늘 을지로 고기집 회식 진짜 맛있었다 ㅋㅋ"),
            ("jiyeon", "정산 계좌번호 알려줘 바로 보낼게"),
            ("minsu", "카카오뱅크 3333-00-9182741 예금주 김민수, 인당 42000원이야"),
            ("taeho", "오케이 지금 바로 이체했음!"),
        ],
    },
    {
        "episode_id": "ep02_parking_code",
        "chat_id": "chat-apt",
        "chat_name": "Mapo Residence Notice",
        "chat_type": "group",
        "day_offset": 1,
        "hour": 10,
        "messages": [
            ("admin_lee", "지하 2층 방문차량 등록 안내드립니다"),
            ("yuna", "현관 공동출입문 비밀번호 바뀐 건 뭔가요?"),
            ("admin_lee", "이번 달 공동현관 비번은 #4829* 이고 주차구역 B2-407은 공사 중입니다"),
            ("yuna", "감사합니다 확인했습니다"),
        ],
    },
    {
        "episode_id": "ep03_prod_err5042",
        "chat_id": "chat-backend",
        "chat_name": "Backend On-Call",
        "chat_type": "group",
        "day_offset": 2,
        "hour": 14,
        "messages": [
            ("dev_han", "결제 웹훅에서 ERR-5042 간헐적으로 뜨는데 누가 로그 봤어?"),
            ("hyunwoo", "방금 확인했는데 redis connection pool timeout 때문에 세션 락이 풀림"),
            ("dev_han", "일단 pool_max 32에서 64로 올리고 PR-418로 핫픽스 올릴게"),
            ("hyunwoo", "좋아 스테이징 통과하면 바로 배포하자"),
        ],
    },
    {
        "episode_id": "ep04_wifi_guest",
        "chat_id": "chat-backend",
        "chat_name": "Backend On-Call",
        "chat_type": "group",
        "day_offset": 3,
        "hour": 11,
        "messages": [
            ("sora", "4층 회의실 게스트 와이파이 비번 아시는 분?"),
            ("dev_han", "SSID는 LabGuest-5G, 비번은 autumn-coffee-774 입니다"),
            ("sora", "바로 연결됐어요 감사합니다!"),
        ],
    },
    {
        "episode_id": "ep05_cs410_midterm",
        "chat_id": "chat-study",
        "chat_name": "MCS Study Group",
        "chat_type": "group",
        "day_offset": 4,
        "hour": 21,
        "messages": [
            ("taeho", "CS410 시험 범위 정리했는데 BM25 length normalization이랑 Dirichlet smoothing 꼭 봐야 함"),
            ("jiyeon", "ProctorU 예약 마감일 언제였지?"),
            ("taeho", "11월 9일 밤 10시 CDT까지고, 30분 전에 신분증 미리 준비하래"),
            ("jiyeon", "ㄱㅅㄱㅅ 오늘 밤에 바로 예약해야겠다"),
        ],
    },
    {
        "episode_id": "ep06_jeju_flight",
        "chat_id": "chat-friends",
        "chat_name": "Seoul Weekend Crew",
        "chat_type": "group",
        "day_offset": 5,
        "hour": 16,
        "messages": [
            ("yuna", "제주도 비행기 예약번호 공유해둘게 KE-1209 김포 08:40 출발이야"),
            ("minsu", "렌터카는 공항 셔틀 타면 되나?"),
            ("yuna", "응 5번 게이트 앞에서 셔틀 타고 10분 가면 됨 예약코드 JJ-8831"),
            ("minsu", "완벽하다 체크인 시간 맞춰서 가자"),
        ],
    },
    {
        "episode_id": "ep07_dental_clinic",
        "chat_id": "chat-friends",
        "chat_name": "Seoul Weekend Crew",
        "chat_type": "group",
        "day_offset": 6,
        "hour": 13,
        "messages": [
            ("taeho", "강남역 근처 사랑니 잘 뽑는 치과 추천 좀"),
            ("sora", "역삼동 미소치과 원장님 진짜 안 아프게 뽑아줘 스케일링도 꼼꼼함"),
            ("taeho", "예약 전화번호나 위치 어때?"),
            ("sora", "강남역 11번 출구에서 걸어서 5분이고 네이버 예약 가능해"),
        ],
    },
    {
        "episode_id": "ep08_sqlcipher_pragma",
        "chat_id": "chat-side",
        "chat_name": "CLI Side Project",
        "chat_type": "group",
        "day_offset": 7,
        "hour": 22,
        "messages": [
            ("hyunwoo", "SQLCipher DB 열 때 PRAGMA cipher_compatibility = 4 안 넣으면 깨지네"),
            ("dev_han", "맞아 그리고 PBKDF2 iteration 256000 기본값이라 키 유도 시간 좀 걸려"),
            ("hyunwoo", "키를 메모리에서 쓰고 바로 zeroize 하도록 구조 바꿨어"),
        ],
    },
    {
        "episode_id": "ep09_gym_locker",
        "chat_id": "chat-apt",
        "chat_name": "Mapo Residence Notice",
        "chat_type": "group",
        "day_offset": 8,
        "hour": 9,
        "messages": [
            ("admin_lee", "커뮤니티 헬스장 사물함 연장 신청은 매월 25일까지 관리사무소에서 받습니다"),
            ("minsu", "월 이용료는 관리비에 합산되나요?"),
            ("admin_lee", "네 월 15000원 관리비 부과되며 미연장 시 1일에 자동 회수됩니다"),
        ],
    },
    {
        "episode_id": "ep10_docker_oom",
        "chat_id": "chat-backend",
        "chat_name": "Backend On-Call",
        "chat_type": "group",
        "day_offset": 9,
        "hour": 17,
        "messages": [
            ("dev_han", "배치 워커 컨테이너가 새벽마다 exit code 137로 죽고 있음"),
            ("sora", "OOMKilled네 메모리 limit 2Gi로는 대용량 CSV 파싱할 때 터질 듯"),
            ("dev_han", "스트리밍 파서로 고치고 메모리 limit 4Gi로 올려서 재배포할게"),
        ],
    },
    {
        "episode_id": "ep11_cat_hospital",
        "chat_id": "chat-friends",
        "chat_name": "Seoul Weekend Crew",
        "chat_type": "group",
        "day_offset": 10,
        "hour": 20,
        "messages": [
            ("yuna", "고양이 밤에 갑자기 구토하는데 24시 동물병원 어디가 괜찮아?"),
            ("jiyeon", "합정역 24시 해피펫 응급실 친절하고 야간 진료비도 과하지 않아"),
            ("yuna", "지금 택시 타고 가는 중이야 고마워 ㅠㅠ"),
        ],
    },
    {
        "episode_id": "ep12_tax_receipt",
        "chat_id": "chat-apt",
        "chat_name": "Mapo Residence Notice",
        "chat_type": "group",
        "day_offset": 11,
        "hour": 15,
        "messages": [
            ("taeho", "월세 연말정산 세액공제 받으려면 무슨 서류 챙겨야 해요?"),
            ("yuna", "임대차계약서 사본, 주민등록등본, 그리고 계좌이체 확인증 세 개 홈택스에 올리면 돼"),
            ("taeho", "집주인 동의는 따로 필요 없지?"),
            ("yuna", "응 동의 없이 그냥 증빙만 첨부하면 됨"),
        ],
    },
    {
        "episode_id": "ep13_laptop_battery",
        "chat_id": "chat-side",
        "chat_name": "CLI Side Project",
        "chat_type": "group",
        "day_offset": 12,
        "hour": 12,
        "messages": [
            ("minsu", "맥북 배터리가 하루도 못 가는데 교체 비용 얼마쯤 해?"),
            ("hyunwoo", "애플케어 없으면 공식 서비스센터에서 30만원 후반대 나오더라"),
            ("minsu", "사이클 900 넘었으니 그냥 가로수길 지니어스바 예약해야겠다"),
        ],
    },
    {
        "episode_id": "ep14_rrf_fusion",
        "chat_id": "chat-study",
        "chat_name": "MCS Study Group",
        "chat_type": "group",
        "day_offset": 13,
        "hour": 22,
        "messages": [
            ("hyunwoo", "BM25랑 dense vector 검색 결과 합칠 때 score normalization이 너무 까다롭네"),
            ("taeho", "그래서 실무에서는 점수 스케일 무시하고 순위만 쓰는 Reciprocal Rank Fusion을 많이 써"),
            ("hyunwoo", "보통 k=60으로 두면 상위 몇 개에 과도하게 쏠리지 않고 안정적이더라"),
            ("taeho", "맞아 특히 짧은 키워드 쿼리랑 서술형 쿼리가 섞일 때 효과가 큼"),
        ],
    },
    {
        "episode_id": "ep15_birthday_cake",
        "chat_id": "chat-friends",
        "chat_name": "Seoul Weekend Crew",
        "chat_type": "group",
        "day_offset": 14,
        "hour": 18,
        "messages": [
            ("jiyeon", "다음 주 토요일 소라 생일 파티 케이크 어디서 주문할까?"),
            ("yuna", "연남동 딸기 생크림 전문점 미리 예약해야 주말 픽업 가능해"),
            ("jiyeon", "내가 내일 점심에 2호 사이즈로 주문 넣어둘게 초도 챙기고"),
        ],
    },
    {
        "episode_id": "ep16_visa_renewal",
        "chat_id": "chat-study",
        "chat_name": "MCS Study Group",
        "chat_type": "group",
        "day_offset": 15,
        "hour": 10,
        "messages": [
            ("sora", "미국 출장 가기 전에 ESTA 갱신해야 하는데 승인까지 얼마나 걸려?"),
            ("dev_han", "보통 몇 시간 안에 나오긴 하는데 최소 출발 72시간 전에는 신청하라고 안내돼 있어"),
            ("sora", "여권 만료일도 6개월 이상 남아있는지 다시 확인해야겠다"),
        ],
    },
    {
        "episode_id": "ep17_db_migration_rollback",
        "chat_id": "chat-backend",
        "chat_name": "Backend On-Call",
        "chat_type": "group",
        "day_offset": 16,
        "hour": 15,
        "messages": [
            ("hyunwoo", "내일 새벽 주문 테이블 스키마 변경 배포할 때 다운타임 없지?"),
            ("dev_han", "expand-and-contract 패턴이라 무중단이고 문제 생기면 5분 안에 이전 버전으로 되돌릴 수 있어"),
            ("hyunwoo", "롤백 스크립트 리허설도 스테이징에서 한 번 돌려두자"),
        ],
    },
    {
        "episode_id": "ep18_coffee_beans",
        "chat_id": "chat-friends",
        "chat_name": "Seoul Weekend Crew",
        "chat_type": "group",
        "day_offset": 17,
        "hour": 11,
        "messages": [
            ("minsu", "홈카페용 산미 적고 고소한 원두 추천해줄 사람?"),
            ("taeho", "성수동 로스터리 브라질 세라도 다크 로스트가 라떼로 내려 먹기 딱 좋음"),
            ("minsu", "500g짜리 하나 시켜서 핸드드립으로 내려봐야지"),
        ],
    },
    {
        "episode_id": "ep19_parcel_locker",
        "chat_id": "chat-apt",
        "chat_name": "Mapo Residence Notice",
        "chat_type": "group",
        "day_offset": 18,
        "hour": 14,
        "messages": [
            ("admin_lee", "무인택배함 12번 칸에 48시간 이상 미수령 소포가 보관되어 있습니다"),
            ("sora", "제가 해외에 있어서 내일 밤에 찾을게요 보관료가 나오나요?"),
            ("admin_lee", "72시간까지는 무료이고 이후 하루 500원 부과됩니다"),
        ],
    },
    {
        "episode_id": "ep20_rust_clippy_ci",
        "chat_id": "chat-side",
        "chat_name": "CLI Side Project",
        "chat_type": "group",
        "day_offset": 19,
        "hour": 23,
        "messages": [
            ("dev_han", "GitHub Actions macOS 러너에서 macos-14 지원 종료돼서 CI 깨지네"),
            ("hyunwoo", "macos-15로 올리고 pinned rustc 버전으로 clippy -D warnings 통과하는지 확인했어"),
            ("dev_han", "좋아 로컬에서 cargo fmt랑 verify_release_config도 같이 돌리자"),
        ],
    },
    {
        "episode_id": "ep21_hiking_bukhansan",
        "chat_id": "chat-friends",
        "chat_name": "Seoul Weekend Crew",
        "chat_type": "group",
        "day_offset": 20,
        "hour": 19,
        "messages": [
            ("taeho", "이번 일요일 아침에 북한산 백운대 코스 같이 갈 사람?"),
            ("minsu", "난 우이동 쪽에서 올라가는 짧은 코스면 갈게 등산화 꺼내놔야지"),
            ("taeho", "오전 7시 30분 북한산우이역 2번 출구에서 모이자 물 1리터 필수"),
        ],
    },
    {
        "episode_id": "ep22_fts5_tokenizer",
        "chat_id": "chat-side",
        "chat_name": "CLI Side Project",
        "chat_type": "group",
        "day_offset": 21,
        "hour": 20,
        "messages": [
            ("hyunwoo", "SQLite FTS5 기본 unicode61 토크나이저가 한국어 조사 붙은 단어는 잘 못 잡네"),
            ("dev_han", "trigram 토크나이저를 같이 쓰거나 prefix 쿼리 fallback을 넣으면 부분 일치가 훨씬 나아져"),
            ("hyunwoo", "일단 BM25는 FTS5에 맡기고 의미 검색으로 동의어랑 어미 변화 보완하는 게 깔끔하다"),
        ],
    },
    {
        "episode_id": "ep23_aircon_cleaning",
        "chat_id": "chat-apt",
        "chat_name": "Mapo Residence Notice",
        "chat_type": "group",
        "day_offset": 22,
        "hour": 13,
        "messages": [
            ("yuna", "여름 오기 전에 시스템 에어컨 필터랑 곰팡이 청소 업체 부르려는데 공동구매 할 분?"),
            ("jiyeon", "저요! 2대 있는데 3가구 모이면 대당 7만원으로 할인된다고 들었어요"),
            ("yuna", "그럼 이번 주 금요일 오후에 기사님 방문으로 잡아볼게요"),
        ],
    },
    {
        "episode_id": "ep24_gpu_ssh_setup",
        "chat_id": "chat-study",
        "chat_name": "MCS Study Group",
        "chat_type": "group",
        "day_offset": 23,
        "hour": 16,
        "messages": [
            ("dev_han", "PyTorch CNN 학습 로컬 맥북 MPS로 돌려도 충분히 빠른가?"),
            ("hyunwoo", "CIFAR-10 정도는 M4 Max MPS에서 에폭당 몇 초 안 걸려, 큰 모델만 ssh gpu01 쓰면 돼"),
            ("dev_han", "uv run --with torch로 환경 깔끔하게 띄우니까 콘다 없이도 바로 되네"),
        ],
    },
    {
        "episode_id": "ep25_bookclub_schedule",
        "chat_id": "chat-friends",
        "chat_name": "Seoul Weekend Crew",
        "chat_type": "group",
        "day_offset": 24,
        "hour": 21,
        "messages": [
            ("sora", "이번 달 독서모임 책은 뭘로 정했어?"),
            ("jiyeon", "Designing Data-Intensive Applications 3장 스토리지 엔진 파트까지 읽어오기로 했어"),
            ("sora", "모임은 수요일 저녁 8시 광화문 카페 맞지?"),
            ("jiyeon", "응 노트북은 굳이 안 챙겨도 되고 메모만 가져와"),
        ],
    },
    {
        "episode_id": "ep26_vpn_split_tunnel",
        "chat_id": "chat-backend",
        "chat_name": "Backend On-Call",
        "chat_type": "group",
        "day_offset": 25,
        "hour": 10,
        "messages": [
            ("sora", "사내 WireGuard VPN 켜면 외부 패키지 다운로드 속도가 너무 느려지는데"),
            ("dev_han", "AllowedIPs를 10.20.0.0/16 대역으로만 제한해서 split tunneling 설정하면 빨라져"),
            ("sora", "설정 바꾸니까 바로 해결됐어요 감사합니다"),
        ],
    },
    {
        "episode_id": "ep27_privacy_redaction",
        "chat_id": "chat-side",
        "chat_name": "CLI Side Project",
        "chat_type": "group",
        "day_offset": 26,
        "hour": 18,
        "messages": [
            ("hyunwoo", "검색 결과에 원문 전체를 바로 뿌리면 터미널 로그나 에이전트 컨텍스트에 민감 정보가 새겠어"),
            ("dev_han", "기본 출력은 짧은 스니펫만 보여주고 원문은 chunk get --redact 옵션으로 마스킹해서 읽게 했어"),
            ("hyunwoo", "전화번호랑 계좌번호 패턴 자동 가림 처리되면 안심하고 쓸 수 있겠다"),
        ],
    },
    {
        "episode_id": "ep28_kakaotalk_cdn_expiry",
        "chat_id": "chat-side",
        "chat_name": "CLI Side Project",
        "chat_type": "group",
        "day_offset": 27,
        "hour": 11,
        "messages": [
            ("minsu", "예전에 단톡방에 올라온 PDF 파일 다시 받으려니까 기간 만료라고 뜨네"),
            ("hyunwoo", "카카오톡 CDN 첨부파일 링크가 보통 14일 지나면 만료돼서 미리 media backfill로 로컬에 받아둬야 해"),
            ("minsu", "자동 백업 돌리면 만료 전에 로컬 아카이브에 안전하게 저장되는구나"),
        ],
    },
    {
        "episode_id": "ep29_kyoto_ramen",
        "chat_id": "chat-friends",
        "chat_name": "Seoul Weekend Crew",
        "chat_type": "group",
        "day_offset": 28,
        "hour": 12,
        "messages": [
            ("taeho", "교토 여행 갔을 때 웨이팅 30분 했던 유자 시오 라멘집 이름 기억나는 사람?"),
            ("yuna", "니시키 시장 근처 멘야 이노이치! 점심 오픈런 안 하면 번호표 마감돼"),
            ("taeho", "맞아 거기 교자도 진짜 맛있었는데 메모해둬야지"),
        ],
    },
    {
        "episode_id": "ep30_ndcg_formula",
        "chat_id": "chat-study",
        "chat_name": "MCS Study Group",
        "chat_type": "group",
        "day_offset": 29,
        "hour": 20,
        "messages": [
            ("jiyeon", "다단계 관련도 평가할 때 MAP 대신 nDCG를 쓰는 이유가 뭐였지?"),
            ("taeho", "MAP은 이진 관련도만 다루는데 nDCG는 0, 1, 2 같은 등급별 gain에 로그 할인율을 적용해서 상위 순위 가중치를 반영해"),
            ("jiyeon", "그리고 IDCG로 나눠서 쿼리마다 0에서 1 사이로 정규화하니까 평균 내기 좋구나"),
        ],
    },
    {
        "episode_id": "ep31_water_leak_repair",
        "chat_id": "chat-apt",
        "chat_name": "Mapo Residence Notice",
        "chat_type": "group",
        "day_offset": 30,
        "hour": 16,
        "messages": [
            ("minsu", "싱크대 아래 배수관에서 물이 조금씩 새는데 관리실에서 봐주시나요?"),
            ("admin_lee", "세대 내부 배관은 입주민 부담이고, 공용 입상관 누수만 관리사무소에서 무상 수리합니다"),
            ("minsu", "일단 내일 오전에 설비 기사님 불러서 패킹 교체해야겠네요"),
        ],
    },
    {
        "episode_id": "ep32_ssl_cert_renewal",
        "chat_id": "chat-backend",
        "chat_name": "Backend On-Call",
        "chat_type": "group",
        "day_offset": 31,
        "hour": 9,
        "messages": [
            ("dev_han", "api.example-internal.io TLS 인증서 7일 뒤에 만료된다고 알람 떴어"),
            ("sora", "cert-manager Let's Encrypt HTTP-01 챌린지가 방화벽에 막혔었네"),
            ("dev_han", "DNS-01 챌린지로 전환해서 자동 갱신 확인 완료했어"),
        ],
    },
    {
        "episode_id": "ep33_embedding_model_swap",
        "chat_id": "chat-side",
        "chat_name": "CLI Side Project",
        "chat_type": "group",
        "day_offset": 32,
        "hour": 19,
        "messages": [
            ("hyunwoo", "로컬 EmbeddingGemma 말고 Qwen3-Embedding-0.6B 같은 다른 모델로 바꿔서 비교해볼 수 있어?"),
            ("dev_han", "KATOK_EMBED_URL이랑 KATOK_EMBED_DIM만 지정하면 OpenAI 호환 서버 붙여서 바로 재인덱싱돼"),
            ("hyunwoo", "벡터 메타데이터에 모델 ID가 분리 기록돼서 기존 로컬 벡터랑 안 섞이는 게 좋네"),
        ],
    },
    {
        "episode_id": "ep34_team_lunch_seolleongtang",
        "chat_id": "chat-backend",
        "chat_name": "Backend On-Call",
        "chat_type": "group",
        "day_offset": 33,
        "hour": 11,
        "messages": [
            ("sora", "오늘 비도 오는데 점심에 뜨거운 국물 먹으러 갈까요?"),
            ("hyunwoo", "회사 뒤편 종로 설렁탕집 어때요 11시 40분에 나가면 안 기다려요"),
            ("dev_han", "콜! 저도 5분 뒤에 1층 로비로 내려갈게요"),
        ],
    },
    {
        "episode_id": "ep35_incremental_sync_tail",
        "chat_id": "chat-side",
        "chat_name": "CLI Side Project",
        "chat_type": "group",
        "day_offset": 34,
        "hour": 21,
        "messages": [
            ("dev_han", "새 메시지 3개 들어올 때마다 전체 채팅방 청크를 다 다시 만드는 건 너무 느려"),
            ("hyunwoo", "변경된 방만 골라서 마지막 안정 parent window 경계 이후 꼬리 부분만 다시 잘라내면 전체 재빌드랑 결과가 똑같아"),
            ("dev_han", "실제로 측정해보니 증분 동기화 시간이 수십 배 줄었네"),
        ],
    },
    {
        "episode_id": "ep36_car_insurance",
        "chat_id": "chat-friends",
        "chat_name": "Seoul Weekend Crew",
        "chat_type": "group",
        "day_offset": 35,
        "hour": 15,
        "messages": [
            ("minsu", "자동차 보험 만기 다가오는데 주행거리 특약 환급 받으려면 계기판 사진 찍어야 하지?"),
            ("taeho", "응 만기 전후 30일 안에 번호판이랑 주행거리 사진 앱으로 올리면 1만 킬로 미만일 때 꽤 돌려줘"),
            ("minsu", "까먹기 전에 오늘 저녁에 지하주차장에서 찍어둬야지"),
        ],
    },
    {
        "episode_id": "ep37_transcript_markdown",
        "chat_id": "chat-side",
        "chat_name": "CLI Side Project",
        "chat_type": "group",
        "day_offset": 36,
        "hour": 14,
        "messages": [
            ("sora", "특정 기간 동안 나눈 프로젝트 회의 대화만 마크다운 문서로 뽑아낼 수 있어?"),
            ("dev_han", "transcript 서브커맨드에 --chat이랑 --from --to 날짜 넣으면 날짜별 정리된 .md 파일로 내보내줘"),
            ("sora", "회의록 정리할 때 진짜 편하겠다"),
        ],
    },
    {
        "episode_id": "ep38_recycle_day",
        "chat_id": "chat-apt",
        "chat_name": "Mapo Residence Notice",
        "chat_type": "group",
        "day_offset": 37,
        "hour": 18,
        "messages": [
            ("admin_lee", "재활용 분리수거는 매주 화요일과 금요일 저녁 7시부터 다음날 오전 9시까지입니다"),
            ("taeho", "폐건전지랑 형광등은 어디에 버리나요?"),
            ("admin_lee", "101동 경비실 옆 전용 수거함에 넣어주시면 됩니다"),
        ],
    },
    {
        "episode_id": "ep39_rocchio_feedback",
        "chat_id": "chat-study",
        "chat_name": "MCS Study Group",
        "chat_type": "group",
        "day_offset": 38,
        "hour": 19,
        "messages": [
            ("jiyeon", "Rocchio relevance feedback에서 gamma 값을 보통 beta보다 작게 주는 이유 기억나?"),
            ("hyunwoo", "비관련 문서들은 주제가 제각각이라 평균을 빼면 오히려 쿼리 벡터가 엉뚱한 방향으로 튈 수 있어서 그래"),
            ("jiyeon", "그래서 실전에서는 positive feedback 비중을 훨씬 크게 두는구나"),
        ],
    },
    {
        "episode_id": "ep40_keyboard_switch",
        "chat_id": "chat-friends",
        "chat_name": "Seoul Weekend Crew",
        "chat_type": "group",
        "day_offset": 39,
        "hour": 22,
        "messages": [
            ("hyunwoo", "사무실에서 쓸 조용한 기계식 키보드 스위치 뭐가 좋아?"),
            ("minsu", "저소음 적축이나 바나나축이 타건감도 괜찮고 옆 사람 눈치 안 보여"),
            ("hyunwoo", "텐키리스 배열로 하나 알아봐야겠다"),
        ],
    },
]

QUERIES = [
    {
        "query_id": "q01",
        "category": "exact-term",
        "query": "3333-00-9182741",
        "relevant": {"ep01_dinner_account": 2},
    },
    {
        "query_id": "q02",
        "category": "exact-term",
        "query": "ERR-5042",
        "relevant": {"ep03_prod_err5042": 2},
    },
    {
        "query_id": "q03",
        "category": "exact-term",
        "query": "B2-407",
        "relevant": {"ep02_parking_code": 2},
    },
    {
        "query_id": "q04",
        "category": "exact-term",
        "query": "LabGuest-5G",
        "relevant": {"ep04_wifi_guest": 2},
    },
    {
        "query_id": "q05",
        "category": "exact-term",
        "query": "KE-1209",
        "relevant": {"ep06_jeju_flight": 2},
    },
    {
        "query_id": "q06",
        "category": "exact-term",
        "query": "cipher_compatibility",
        "relevant": {"ep08_sqlcipher_pragma": 2},
    },
    {
        "query_id": "q07",
        "category": "exact-term",
        "query": "exit code 137",
        "relevant": {"ep10_docker_oom": 2},
    },
    {
        "query_id": "q08",
        "category": "exact-term",
        "query": "10.20.0.0/16",
        "relevant": {"ep26_vpn_split_tunnel": 2},
    },
    {
        "query_id": "q09",
        "category": "exact-term",
        "query": "KATOK_EMBED_URL",
        "relevant": {"ep33_embedding_model_swap": 2},
    },
    {
        "query_id": "q10",
        "category": "exact-term",
        "query": "PR-418",
        "relevant": {"ep03_prod_err5042": 2},
    },
    {
        "query_id": "q11",
        "category": "paraphrase",
        "query": "회식비 입금할 은행 계좌 어디로 보내야 해",
        "relevant": {"ep01_dinner_account": 2},
    },
    {
        "query_id": "q12",
        "category": "paraphrase",
        "query": "아파트 현관문 들어가는 숫자 코드 뭐였지",
        "relevant": {"ep02_parking_code": 2},
    },
    {
        "query_id": "q13",
        "category": "paraphrase",
        "query": "반려묘가 밤에 아플 때 갈 수 있는 야간 병원",
        "relevant": {"ep11_cat_hospital": 2},
    },
    {
        "query_id": "q14",
        "category": "paraphrase",
        "query": "임대료 세금 환급 신청할 때 필요한 증빙 자료",
        "relevant": {"ep12_tax_receipt": 2},
    },
    {
        "query_id": "q15",
        "category": "paraphrase",
        "query": "노트북 충전이 너무 빨리 닳아서 수리 맡기는 비용",
        "relevant": {"ep13_laptop_battery": 2},
    },
    {
        "query_id": "q16",
        "category": "paraphrase",
        "query": "두 가지 검색 순위 리스트를 점수 정규화 없이 합치는 방법",
        "relevant": {"ep14_rrf_fusion": 2},
    },
    {
        "query_id": "q17",
        "category": "paraphrase",
        "query": "해외 출장 전 전자여행허가 신청 시기",
        "relevant": {"ep16_visa_renewal": 2},
    },
    {
        "query_id": "q18",
        "category": "paraphrase",
        "query": "오래된 채팅 첨부 문서가 사라지기 전에 미리 백업하는 이유",
        "relevant": {"ep28_kakaotalk_cdn_expiry": 2},
    },
    {
        "query_id": "q19",
        "category": "paraphrase",
        "query": "검색 출력에서 개인정보가 노출되지 않게 가리는 기능",
        "relevant": {"ep27_privacy_redaction": 2},
    },
    {
        "query_id": "q20",
        "category": "paraphrase",
        "query": "주방 배관 물 새는 문제 수리 책임",
        "relevant": {"ep31_water_leak_repair": 2},
    },
    {
        "query_id": "q21",
        "category": "mixed",
        "query": "ProctorU 시험 마감 시간과 준비물",
        "relevant": {"ep05_cs410_midterm": 2},
    },
    {
        "query_id": "q22",
        "category": "mixed",
        "query": "SQLCipher 암호화 키 유도 속도 문제",
        "relevant": {"ep08_sqlcipher_pragma": 2},
    },
    {
        "query_id": "q23",
        "category": "mixed",
        "query": "FTS5 한국어 검색 한계와 보완 방법",
        "relevant": {"ep22_fts5_tokenizer": 2},
    },
    {
        "query_id": "q24",
        "category": "mixed",
        "query": "macos-15 CI 러너 변경과 clippy 검사",
        "relevant": {"ep20_rust_clippy_ci": 2},
    },
    {
        "query_id": "q25",
        "category": "mixed",
        "query": "WireGuard 속도 저하 해결하는 라우팅 설정",
        "relevant": {"ep26_vpn_split_tunnel": 2},
    },
    {
        "query_id": "q26",
        "category": "mixed",
        "query": "nDCG가 MAP과 다른 점과 등급별 가중치",
        "relevant": {"ep30_ndcg_formula": 2},
    },
    {
        "query_id": "q27",
        "category": "mixed",
        "query": "Let's Encrypt 인증서 만료 알람과 DNS 갱신",
        "relevant": {"ep32_ssl_cert_renewal": 2},
    },
    {
        "query_id": "q28",
        "category": "mixed",
        "query": "parent window 증분 인덱싱 성능 개선",
        "relevant": {"ep35_incremental_sync_tail": 2},
    },
    {
        "query_id": "q29",
        "category": "mixed",
        "query": "Rocchio 피드백에서 비관련 문서 가중치를 줄이는 이유",
        "relevant": {"ep39_rocchio_feedback": 2},
    },
    {
        "query_id": "q30",
        "category": "mixed",
        "query": "교토 멘야 이노이치 라멘 웨이팅 팁",
        "relevant": {"ep29_kyoto_ramen": 2},
    },
]


def main() -> None:
    base_time = datetime(2026, 9, 1, 0, 0, 0, tzinfo=timezone.utc)
    sender_ids = {}
    records = []
    episode_messages = {}
    msg_counter = 1

    for ep in EPISODES:
        ep_start = base_time + timedelta(days=ep["day_offset"], hours=ep["hour"])
        ep_msg_ids = []
        for idx, (sender, text) in enumerate(ep["messages"]):
            if sender not in sender_ids:
                sender_ids[sender] = f"u{len(sender_ids) + 1:02d}"
            msg_id = f"m{msg_counter:04d}"
            msg_counter += 1
            ep_msg_ids.append(msg_id)
            ts = (ep_start + timedelta(seconds=idx * 45)).strftime("%Y-%m-%dT%H:%M:%SZ")
            records.append(
                {
                    "account_hash": "acct-cs410-benchmark",
                    "chat_id": ep["chat_id"],
                    "chat_name": ep["chat_name"],
                    "chat_type": ep["chat_type"],
                    "message_id": msg_id,
                    "sender_id": sender_ids[sender],
                    "sender_nickname": sender,
                    "timestamp": ts,
                    "text": text,
                    "message_type": "text",
                    "reply_to_message_id": None,
                }
            )
        episode_messages[ep["episode_id"]] = {
            "chat_id": ep["chat_id"],
            "message_ids": ep_msg_ids,
            "started_at": (ep_start).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "ended_at": (ep_start + timedelta(seconds=(len(ep["messages"]) - 1) * 45)).strftime(
                "%Y-%m-%dT%H:%M:%SZ"
            ),
            "sample_text": ep["messages"][0][1],
        }

    corpus_path = BASE_DIR / "corpus.jsonl"
    with corpus_path.open("w", encoding="utf-8") as f:
        for rec in records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    queries_payload = {
        "episodes": episode_messages,
        "queries": QUERIES,
    }
    queries_path = BASE_DIR / "queries.json"
    with queries_path.open("w", encoding="utf-8") as f:
        json.dump(queries_payload, f, ensure_ascii=False, indent=2)

    print(
        f"Wrote {len(records)} synthetic messages across {len(EPISODES)} episodes to {corpus_path}"
    )
    print(f"Wrote {len(QUERIES)} evaluation queries to {queries_path}")


if __name__ == "__main__":
    main()
