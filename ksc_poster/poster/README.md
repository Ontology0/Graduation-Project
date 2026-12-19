# KSC 2026 포스터 — 지식–문맥 4-state 판독

A1 세로(594 × 841 mm) 포스터. 디자인은 `docs/poster/v3/Alltology_A1_draft.html`(검정 바탕·네온)을 따르고, 내용은 KSC 2026 투고 논문(`ksc_poster/[KSC 2026] …pdf`)만 사용한다.

> 심사 중인 논문의 수치가 들어 있으므로 공개 저장소에 커밋·푸시하지 않는다.

## 폴더

```
poster/
  build.py          # 버전 빌드: HTML·PPTX 생성 → Chrome으로 PDF·PNG 렌더 → src 스냅샷
  src/engine.py     # 요소(mm 좌표) → HTML / 편집 가능한 PPTX 변환기
  src/content.py    # 포스터 내용·배치 (수정은 여기서)
  v1/, v2/, …       # 버전별 결과물 + 그 버전의 src 사본
  CHANGELOG.md      # 버전별 변경 기록
```

각 버전 폴더: `KSC2026_4state_poster_vN.pptx`(PowerPoint 편집용), `.html`(원본 렌더), `.pdf`(인쇄용), `_300dpi.png`, `_preview.png`.

## PPTX 구성

- 슬라이드 1장, 594 × 841 mm. 글꼴 Apple SD Gothic Neo (Windows에서는 대체 글꼴로 줄바꿈이 달라질 수 있음).
- 모든 글자는 텍스트 상자, 칸·그래프·혼동행렬·도식은 도형이라 직접 고칠 수 있다.
- 섹션별 그룹(`00 header`, `01 analogy`, `02 method`, `03 setup`, `04 results`, `05 conclusion`) 안에 컴포넌트 그룹(`cell K+C−`, `role Memory`, `e confusion matrix` 등)이 있다. **홈 → 정렬 → 선택 창**에서 이름으로 찾을 수 있다.
- HTML과 PPTX는 같은 원본에서 만들어지므로 두 결과물의 배치가 같다(v1은 PowerPoint에서 PDF로 내보내 확인함).

## 새 버전 만들기

```bash
pip install python-pptx      # 처음 한 번
python3 ksc_poster/poster/build.py v2
```

텍스트 상자가 넘치면 빌드가 멈추고 넘친 상자를 알려 준다. 기존 버전 폴더는 덮어쓰지 않는다(`--force`로만 덮어씀). 빌드한 뒤 `CHANGELOG.md`에 한 줄 기록한다.

PowerPoint에서 직접 고친 내용은 `content.py`로 자동 반영되지 않는다. 손으로 고친 PPTX가 있으면 다음 버전을 만들기 전에 그 수정 사항을 `content.py`에 옮긴다.

## 수치 출처 (논문)

| 포스터 위치 | 논문 |
|---|---|
| 상단 핵심 수치, 04-① | 표 2, 요약 (Macro-F1 0.6123, 차원 68.8–78.1%) |
| 04-② 대응 차이 | 5.1절 (+0.0245, −0.0006, +0.0155와 95% CI) |
| 04-④ AUROC 표, 별칭 잔존 검사 | 표 3, 5.2절 |
| 04-⑤ 혼동행렬·상태별 F1 | 그림 2, 5.3절 |
| 04-⑥ 안정성 | 5.3절 (Jaccard, 평가 B) |
| 01 칸의 n | 4절 K+ 362 · K− 250질문 (질문마다 C+·C− 한 쌍) |

01의 시험장 비유와 "고래" 예시는 설명용 가상 예시이며 데이터셋 사례가 아니다. 02의 헤드 격자에서 강조한 헤드 위치는 개념도(예시)다.

## 확인할 것

- KSC 2026 포스터 규격(크기·방향)은 확인하지 못했다. 학회 공지와 다르면 `content.py`의 `PAGE_W/PAGE_H`와 배치를 바꾼다.
- 검정 바탕·네온 색은 화면용 RGB라 인쇄 시 색이 달라질 수 있다. 시험 인쇄를 권장한다.
