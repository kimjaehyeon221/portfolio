# 문구 규칙 — 이 사이트가 연락을 거는 방식

사이트의 모든 문장은 **낯선 사람이 배경지식 없이 한 번 읽고 이해하는 것**을 기준으로 쓴다.
이 문서는 그중에서도 연락(CTA)·첫 문단·섹션 라벨에 대한 규칙과, 실제로 참고한 사이트를 남긴다.
전체 조사 원본은 `projects/portfolio-redesign/COPY_REFERENCES.md`(작업 저장소)에 있다.

## 1. 지금 쓰는 문장 (2026-12-05)

| 자리 | 문장 |
| --- | --- |
| 태그 | `온라인 건축가 · App Store 앱 2종` (`projects.json`의 출시 개수에서 생성) |
| h1 | `앱을 기획하고,` / `만들어 팝니다.` |
| 리드 | `밤에 앱을 잠그는 유령 과수원, 카메라가 푸시업을 세는 푸시업 드워프. 둘 다 App Store에 있고, 기획부터 정산까지 혼자 했어요. 지금은 두 개를 더 만들고 있어요.` |
| 작업 CTA | `만든 앱 보기 ↓` |
| 연락 | `만드는 이야기가 궁금하거나, 앱을 만들 사람을 찾고 있다면 메일 주세요.` / `메일은 제가 직접 읽고 답장합니다.` / `upendjh@gmail.com` |

## 2. 규칙 다섯 개

1. **무엇을 하는 사람인지 먼저.** 수식어보다 앱 이름과 동작. (`앱을 기획하고 만들고, 고치는 일을 혼자 해요` → `밤에 앱을 잠그는 유령 과수원, …`)
2. **처음 보는 이름을 먼저 꺼내지 않는다.** Tailbite·Wilty는 목록에서 처음 만난다.
3. **연락 문장은 보낼 것을 지정한다.** `같이 할 일` 같은 빈 말 대신 두 갈래로 좁힌다 — 궁금해서 오는 사람, 사람을 찾는 사람.
4. **돌아오는 것을 약속하되, 지킬 수 있는 것만.** `메일은 제가 직접 읽고 답장합니다`는 사실이다. `빠르게 답장`은 약속하지 않는다.
5. **본문은 해요체, 헤드라인만 합니다체.** (`만들어 팝니다`는 브랜드 문장, 나머지 문장은 해요체)

## 3. 쓰지 않는 문구

`관련 문의` · `문의 사항이 있으시면` · `같이 할 일이 있으면` · 업무 키워드 나열(`앱 기획, 공간 브랜딩, 채용, 창업기숙사`) ·
`언제든 환영합니다` · `빠르게 답장드리겠습니다`

- `창업기숙사`는 사이트 주인이 **지원하는** 대상이다. 문의를 받는 대상처럼 쓰지 않는다.
- 금지 문구 일부는 `assets/data/projects.json`의 `forbiddenPhrases`에 있어 `tools/verify.py`가 배포 전에 검사한다.

## 4. 참고한 실제 사이트 (2026-12-05 조사)

| 사이트 | 문장 | 가져온 것 |
| --- | --- | --- |
| blanky.kr (김건우, 앱 6개) | `혼자 만들고 혼자 굴립니다` · `메일 보내기 ↗ (contact@blanky.kr)` | 포지션 한 줄, 주소가 곧 CTA |
| gbrlrg.com.br (Gabriel Rigon) | `I'm the one who replies, and I'm the one who builds it.` | `메일은 제가 직접 읽고 답장합니다`의 근거 |
| faithdev.co (Hunter Alexander) | `Tell me the app, your device, and what happened.` | 보낼 것 지정 |
| lucasjohnson.app (Lucas Johnson) | `Small, focused apps for iPhone, built by one person.` | 히어로에서 "한 사람"을 먼저 말하기 |
| storyqbe.com (강프로) | `메일 주시면 답장드립니다.` | 돌아오는 것 약속 |
| robertvh.me (Robert van Hoesel) | `Very occasionally available for freelance engagements.` | 범위를 좁히는 방식 |
| olliemicek.com (Ollie Míček) | `Tell me what you're building … I'll reply within a day with a straight answer.` | 답의 형태까지 약속(우리는 속도 약속은 뺐다) |
| dounselor.com (이상호) | `프로젝트나 인프라 이야기, 함께 일할 제안 모두 환영합니다.` | 반례 — 흔하고 약한 형태 |

## 5. 문구를 고칠 때

1. `index.html`의 손으로 쓴 문장은 그대로 고친다. 상태·개수·링크가 들어간 자리는 `assets/data/projects.json`을 고치고 `tools/sync_meta.py`를 돌린다.
2. `python3 tools/verify.py`로 금지 문구·마커 동기화를 확인한다.
3. 문장을 바꾸면 이 문서의 1장 표도 같이 고친다.
